# Copyright 2016 ACSONE SA/NV (<http://acsone.eu>)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

import odoo.tests.common as common
from odoo import Command
from odoo.tests.common import tagged
from odoo.tools import test_reports

from ..models.accounting_none import AccountingNone
from ..models.mis_report import SubKPITupleLengthError, SubKPIUnknownTypeError
from .common_mis_report_instance import MisReportInstanceCase


@tagged("post_install", "-at_install")
class TestMisReportInstance(MisReportInstanceCase):
    """Basic integration test to exercise mis.report.instance.

    We don't check the actual results here too much as computation correctness
    should be covered by lower level unit tests.
    """

    def test_compute(self):
        matrix = self.report_instance._compute_matrix()
        for row in matrix.iter_rows():
            vals = [c.val for c in row.iter_cells()]
            if row.kpi.name == "k3":
                # k3 is constant
                self.assertEqual(vals, [AccountingNone, AccountingNone, 1.0])
            elif row.kpi.name == "k6":
                # k6 is a string kpi
                self.assertEqual(vals, ["bla", "bla", "blabla"])
            elif row.kpi.name == "k7":
                # k7 references k3 via subkpi names
                self.assertEqual(vals, [AccountingNone, AccountingNone, 1.0])

    def _create_report_ledger(self, name):
        company = self.env["res.company"].create(
            {
                "name": name,
                "currency_id": self.env.company.currency_id.id,
            }
        )
        scoped = self.env(
            context=dict(self.env.context, allowed_company_ids=company.ids)
        )
        accounts = scoped["account.account"].create(
            [
                {
                    "name": "MIS fixture balance",
                    "code": "200MIS",
                    "account_type": "liability_current",
                    "company_ids": [Command.set(company.ids)],
                },
                {
                    "name": "MIS fixture counterpart",
                    "code": "999MIS",
                    "account_type": "equity",
                    "company_ids": [Command.set(company.ids)],
                },
            ]
        )
        journal = scoped["account.journal"].create(
            {
                "name": "MIS fixture",
                "code": "MISQA",
                "type": "general",
                "company_id": company.id,
            }
        )
        move = scoped["account.move"].create(
            {
                "company_id": company.id,
                "journal_id": journal.id,
                "date": "2014-06-15",
                "line_ids": [
                    Command.create(
                        {"name": name, "account_id": accounts[0].id, "debit": 100}
                    ),
                    Command.create(
                        {"name": name, "account_id": accounts[1].id, "credit": 100}
                    ),
                ],
            }
        )
        move.action_post()
        return company, accounts[0]

    def test_multi_company_compute(self):
        company1, account1 = self._create_report_ledger("MIS label company one")
        company2, account2 = self._create_report_ledger("MIS label company two")
        companies = company1 | company2
        self.report_instance = self.report_instance.with_context(
            allowed_company_ids=companies.ids,
        )
        self.report_instance.write(
            {
                "company_id": company1.id,
                "multi_company": True,
                "company_ids": [Command.set(companies.ids)],
            }
        )
        self.assertEqual(self.report_instance.query_company_ids, companies)
        self.assertEqual(account1.company_ids, company1)
        self.assertEqual(account2.company_ids, company2)
        self.report_instance.report_id.kpi_ids.write({"auto_expand_accounts": True})
        matrix = self.report_instance._compute_matrix()
        details = [row for row in matrix.iter_rows() if row.account_id]
        self.assertEqual(
            {row.account_id for row in details}, {account1.id, account2.id}
        )
        expected = {
            account1.id: f"200MIS MIS fixture balance [{company1.name}]",
            account2.id: f"200MIS MIS fixture balance [{company2.name}]",
        }
        for row in details:
            self.assertEqual(row.label, expected[row.account_id])
        # One selected company has no suffix, even when the toggle stays enabled.
        for multi_company in (True, False):
            self.report_instance.write(
                {
                    "multi_company": multi_company,
                    "company_ids": [Command.set(company1.ids)],
                }
            )
            self.assertEqual(self.report_instance.query_company_ids, company1)
            matrix = self.report_instance._compute_matrix()
            details = [row for row in matrix.iter_rows() if row.account_id]
            self.assertEqual({row.account_id for row in details}, {account1.id})
            for row in details:
                self.assertEqual(row.label, "200MIS MIS fixture balance")

    def test_evaluate(self):
        company = self.env.ref("base.main_company")
        aep = self.report._prepare_aep(company)
        r = self.report.evaluate(aep, date_from="2014-01-01", date_to="2014-12-31")
        self.assertEqual(r["k3"], (AccountingNone, 1.0))
        self.assertEqual(r["k6"], ("bla", "blabla"))
        self.assertEqual(r["k7"], (AccountingNone, 1.0))

    def test_json(self):
        self.report_instance.compute()

    def test_drilldown(self):
        action = self.report_instance.drilldown(
            dict(expr="balp[200%]", period_id=self.report_instance.period_ids[0].id)
        )
        account_ids = (
            self.env["account.account"]
            .search(
                [
                    ("code", "=like", "200%"),
                    ("company_ids", "in", [self.env.ref("base.main_company").id]),
                ]
            )
            .ids
        )
        # AEP builds these IDs from a set; an IN domain has no ordering contract.
        account_clauses = [
            set(term[2])
            for term in action["domain"]
            if isinstance(term, (tuple, list)) and len(term) == 3
            and term[0] == "account_id" and term[1] == "in"
        ]
        self.assertEqual(account_clauses, [set(account_ids)])
        self.assertEqual(action["res_model"], "account.move.line")

    def test_drilldown_action_name_with_account(self):
        period = self.report_instance.period_ids[0]
        account = self.env["account.account"].search([], limit=1)
        args = {
            "period_id": period.id,
            "kpi_id": self.kpi1.id,
            "account_id": account.id,
        }
        action_name = self.report_instance._get_drilldown_action_name(args)
        expected_name = f"{self.kpi1.description} - {period.name}"
        if account:
            expected_name = (
                f"{self.kpi1.description} - {account.display_name} - {period.name}"
            )
        assert action_name == expected_name, (action_name, expected_name)

    def test_drilldown_action_name_without_account(self):
        period = self.report_instance.period_ids[0]
        args = {
            "period_id": period.id,
            "kpi_id": self.kpi1.id,
        }
        action_name = self.report_instance._get_drilldown_action_name(args)
        expected_name = f"{self.kpi1.description} - {period.name}"
        assert action_name == expected_name

    def test_drilldown_views(self):
        IrUiView = self.env["ir.ui.view"]
        model_name = "account.move.line"
        IrUiView.search([("model", "=", model_name)]).unlink()
        IrUiView.create(
            [
                {
                    "name": "mis_report_test_drilldown_views_chart",
                    "model": model_name,
                    "arch": "<graph><field name='name'/></graph>",
                },
                {
                    "name": "mis_report_test_drilldown_views_list",
                    "model": model_name,
                    "arch": "<pivot><field name='name'/></pivot>",
                },
            ]
        )
        action = self.report_instance.drilldown(
            dict(expr="balp[200%]", period_id=self.report_instance.period_ids[0].id)
        )
        self.assertEqual(action["view_mode"], "pivot,graph")
        self.assertEqual(action["views"], [[False, "pivot"], [False, "graph"]])
        IrUiView.create(
            [
                {
                    "name": "mis_report_test_drilldown_views_form",
                    "model": model_name,
                    "arch": "<form><field name='name'/></form>",
                },
                {
                    "name": "mis_report_test_drilldown_views_list",
                    "model": model_name,
                    "arch": "<list><field name='name'/></list>",
                },
            ]
        )
        action = self.report_instance.drilldown(
            dict(expr="balp[200%]", period_id=self.report_instance.period_ids[0].id)
        )
        self.assertEqual(action["view_mode"], "list,form,pivot,graph")
        self.assertEqual(
            action["views"],
            [[False, "list"], [False, "form"], [False, "pivot"], [False, "graph"]],
        )

    def test_qweb(self):
        self.report_instance.print_pdf()  # get action
        test_reports.try_report(
            self.env.cr,
            self.env.uid,
            "mis_builder.report_mis_report_instance",
            [self.report_instance.id],
            report_type="qweb-pdf",
        )

    def test_xlsx(self):
        self.report_instance.export_xls()  # get action
        with self.assertLogs("odoo.tools.test_reports", level="WARNING") as log_catcher:
            test_reports.try_report(
                self.env.cr,
                self.env.uid,
                "mis_builder.mis_report_instance_xlsx",
                [self.report_instance.id],
                report_type="xlsx",
            )
        self.assertIn(
            'Report mis_builder.mis_report_instance_xlsx produced a "xlsx" chunk, '
            "cannot examine it",
            log_catcher.output[0],
        )

    def test_get_kpis_by_account_id(self):
        account_ids = (
            self.env["account.account"]
            .search(
                [
                    ("code", "=like", "200%"),
                    ("company_ids", "in", [self.env.ref("base.main_company").id]),
                ]
            )
            .ids
        )
        kpi200 = {self.kpi1, self.kpi2}
        res = self.report.get_kpis_by_account_id(self.env.ref("base.main_company"))
        for account_id in account_ids:
            self.assertTrue(account_id in res)
            self.assertEqual(res[account_id], kpi200)

    def test_kpi_name_get_name_search(self):
        r = self.env["mis.report.kpi"].name_search("k1")
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0][0], self.kpi1.id)
        self.assertEqual(r[0][1], "kpi 1 (k1)")
        r = self.env["mis.report.kpi"].name_search("kpi 1")
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0][0], self.kpi1.id)
        self.assertEqual(r[0][1], "kpi 1 (k1)")

    def test_kpi_expr_name_get_name_search(self):
        r = self.env["mis.report.kpi.expression"].name_search("k1")
        self.assertEqual(
            [i[1] for i in r],
            ["kpi 1 / subkpi 1 (k1.sk1)", "kpi 1 / subkpi 2 (k1.sk2)"],
        )
        r = self.env["mis.report.kpi.expression"].name_search("k1.sk1")
        self.assertEqual([i[1] for i in r], ["kpi 1 / subkpi 1 (k1.sk1)"])
        r = self.env["mis.report.kpi.expression"].name_search("k4")
        self.assertEqual([i[1] for i in r], ["kpi 4 (k4)"])

    def test_query_company_ids(self):
        # sanity check single company mode
        assert not self.report_instance.multi_company
        assert self.report_instance.company_id
        assert self.report_instance.query_company_ids == self.report_instance.company_id
        # create a second company
        c1 = self.report_instance.company_id
        c2 = self.env["res.company"].create(
            dict(
                name="company 2",
            )
        )
        self.report_instance.write(dict(multi_company=True, company_id=False))
        self.report_instance.company_ids |= c1
        self.report_instance.company_ids |= c2
        assert len(self.report_instance.company_ids) == 2
        self.assertFalse(self.report_instance.query_company_ids - self.env.companies)
        # In a user context where there is only one company, ensure
        # query_company_ids only has one company too.
        assert (
            self.report_instance.with_context(
                allowed_company_ids=(c1.id,)
            ).query_company_ids
            == c1
        )

    def test_multi_company_onchange(self):
        # not multi company
        self.assertTrue(self.report_instance.company_id)
        self.assertFalse(self.report_instance.multi_company)
        self.assertFalse(self.report_instance.company_ids)
        self.assertEqual(
            self.report_instance.query_company_ids[0], self.report_instance.company_id
        )
        # create a child company
        self.env["res.company"].create(
            dict(name="company 2", parent_id=self.report_instance.company_id.id)
        )
        self.report_instance.multi_company = True
        # multi company, company_ids not set
        self.assertEqual(self.report_instance.query_company_ids, self.env.companies)
        # set company_ids
        previous_company = self.report_instance.company_id
        self.report_instance._onchange_company()
        self.assertFalse(self.report_instance.company_id)
        self.assertTrue(self.report_instance.multi_company)
        self.assertEqual(self.report_instance.company_ids, previous_company)
        self.assertEqual(self.report_instance.query_company_ids, previous_company)
        # reset single company mode
        self.report_instance.multi_company = False
        self.report_instance._onchange_company()
        self.assertEqual(
            self.report_instance.query_company_ids[0], self.report_instance.company_id
        )
        self.assertFalse(self.report_instance.company_ids)

    def test_mis_report_analytic_filters(self):
        company, _account = self._create_report_ledger("MIS analytic filter company")
        self.report_instance = self.report_instance.with_context(
            allowed_company_ids=company.ids,
        )
        self.report_instance.company_id = company
        unfiltered = self.report_instance._compute_matrix()
        values = [
            cell.val
            for row in unfiltered.iter_rows()
            if row.kpi.name == "k1"
            for cell in row.iter_cells()
        ]
        self.assertTrue(
            any(isinstance(value, (int, float)) and value for value in values)
        )
        # The supported widget context must exclude actual accounting entries.
        matrix = self.report_instance.with_context(
            mis_analytic_domain=[("partner_id", "=", -1)]
        )._compute_matrix()
        for row in matrix.iter_rows():
            vals = [c.val for c in row.iter_cells()]
            if row.kpi.name == "k1":
                self.assertEqual(vals, [AccountingNone, AccountingNone, AccountingNone])
            elif row.kpi.name == "k2":
                self.assertEqual(vals, [AccountingNone, AccountingNone, None])
            elif row.kpi.name == "k4":
                self.assertEqual(vals, [AccountingNone, AccountingNone, 1.0])

    def test_raise_when_unknown_kpi_value_type(self):
        with self.assertRaises(SubKPIUnknownTypeError):
            self.report_instance_2.compute()

    def test_raise_when_wrong_tuple_length_with_subkpis(self):
        with self.assertRaises(SubKPITupleLengthError):
            self.report_instance_3.compute()

    def test_unprivileged(self):
        test_user = common.new_test_user(
            self.env, "mis_you", groups="base.group_user,account.group_account_readonly"
        )
        self.report_instance.with_user(test_user).compute()

    def test_query_company(self):
        c1 = self.report_instance.company_id

        query = self.report.query_ids
        self.assertEqual(len(query), 1)

        period = self.report_instance.period_ids[0]
        domain = period.with_company(c1)._get_additional_query_filter(query)

        self.assertEqual(domain, [])

        query.company_field_id = self.env["ir.model.fields"].search(
            [("name", "=", "company_id"), ("model", "=", "res.partner")]
        )

        domain = period.with_company(c1)._get_additional_query_filter(query)

        self.assertEqual(domain, [("company_id", "in", c1.ids)])

    def test_copy_mis_report_instance(self):
        new_instance = self.report_instance.copy()
        self.assertEqual(new_instance.name, f"{self.report_instance.name} (copy)")
