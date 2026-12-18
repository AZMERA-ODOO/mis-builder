To configure this module, you need to:

- Go to Accounting \> Configuration \> MIS Reporting \> MIS Report
  Templates where you can create report templates by defining KPI's.
  KPI's constitute the rows of your reports. Such report templates are
  time independent.

![](https://raw.githubusercontent.com/OCA/mis-builder/10.0/mis_builder/static/description/ex_report_template.png)

- Then in Accounting \> Reports \> MIS Reporting \> MIS Reports you can
  create report instance by binding the templates to time periods, hence
  defining the columns of your reports.

![](https://raw.githubusercontent.com/OCA/mis-builder/10.0/mis_builder/static/description/ex_report_settings.png)

- From the MIS Reports view, you can preview the report, add it to and
  Odoo dashboard, and export it to PDF or Excel.

![](https://raw.githubusercontent.com/OCA/mis-builder/10.0/mis_builder/static/description/ex_report_preview.png)

- On the MIS Reports view, you can add annotations on each cells (except cells coming from the option "details by account"). Added notes will be pinted when exporting to PDF and Excel. Only users having either the group to read or the group to update annotations can see those annotations.

## Accounting-style negative numbers

By default, MIS continues to display negative numbers with a minus sign. To use
parentheses in this database, an administrator can set the system parameter
`mis_builder.negative_number_format` to `parentheses`. The allowed values are
`minus` (default) and `parentheses`; an unsupported value raises an actionable
configuration error when that format is needed.

For example, `-2,832,798` displays as `(2,832,798)`. This applies to the on-screen
matrix and native PDF rendering. Excel uses a native numeric format with a
parenthesized negative section; cell values remain numeric and negative.
Prefixes, suffixes, divisors and language-specific grouping still use the native
renderer. Positive values, blanks, underlying calculations and drilldowns are
unchanged. Screen/PDF amounts rounded to zero retain the existing zero rendering.

The option is database-wide for MIS numeric rendering, not a row-label or
account-name matching rule. Enable it only in the intended environment. No
accounting postings, schema fields, access rights or source amounts change.
Internal report users need no new permissions: the formatter reads only this
nonsecret presentation parameter through the native cached configuration API.
Set the parameter back to `minus` to restore the previous display convention.
