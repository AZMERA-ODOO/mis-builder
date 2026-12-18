# Lessons learned

## 2026-12-18 — Accounting notation belongs in the native formatter

MIS matrix/PDF labels come from `mis.report.style.render_num`, while Excel keeps
raw numeric values and uses `to_xlsx_style`. Changing KPI expressions to `abs()`
would corrupt presentation inputs, totals and variances. Change rendered labels
and the Excel negative format section together, retaining raw negative values.
Keep the convention opt-in per database so other deployments preserve their
existing output. Test rounded zero, prefixes/suffixes, comparisons and raw XLSX
cell values as well as a negative label.

## 2026-11-30 — MIS tests must contain accounting data

`mis_builder/tests/test_mis_report_instance.py` used an obsolete `analytic_domain`
context while `MisReportInstance._get_filter_domain` consumes `mis_analytic_domain`.
An empty fresh database let the exclusion assertion pass without testing a filter.
Create a balanced posted ledger in an isolated company and assert a nonzero
unfiltered result before asserting exclusion. Use the company currency; the
report's optional currency override may be empty.

The multi-company test also used removed `account.account.company_id` and selected
only one company. `KpiMatrix._get_account_name` uses `company_ids`, and
`MisReportInstance._compute_matrix` enables suffixes only with multiple selected
companies. Create two companies with actual entries, assert both account rows and
explicit company labels, then assert the one-company and disabled-toggle results.
Never let an empty row loop stand in for label coverage.
