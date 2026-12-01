# Odoo 19 report-instance fixtures

The bounded release-validation correction changes tests only. Runtime MIS code,
addon manifest versions, dependencies, permissions and reporting contracts remain
unchanged. The same two test methods now create posted accounting data in private
transactional companies, making their assertions independent of client data.

Analytic coverage proves a nonzero unfiltered result and retains the existing
excluded-value assertions using the supported `mis_analytic_domain` context.
Multi-company coverage requires both fixture accounts, verifies labels for two
companies, and checks one-company labels with the toggle both enabled and disabled.
The helper uses account.company_ids and the company currency verified in Odoo shell.
All records are transaction-bound test fixtures. No production ledger is changed.

Validation results and exact commands are recorded in the release-alignment receipt.
The initial focused attempt exposed an empty optional report-currency override in
the new helper; it was corrected to env.company.currency_id before subsequent runs.
