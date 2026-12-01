# Release fixture follow-up — local validation passed

This receipt records validation before publication; lifecycle statements below
describe that snapshot. Later publication is recorded in the deployment receipt.

## Candidate and changes

E-commerce stable 4d390d4bcf4bee377dda4c014c4b985ec50c798e plus the focused
19.0.1.0.246 cron-preservation patch and the published b351418 fee-fixture
correction. Winemaking reuses draft PR #12 source
b5fa2e040c6baafd3d834ec305f1f67c608dde3b (19.0.1.1.183). MIS stable
84448c6b24686ebc4be95bef77046ff91b236075 plus test-only corrections. Other
sources/profile/dependencies/helper are unchanged. Source hashes and intentional
dirty scope for all ten repositories are retained in the private QA manifest.

The fee test uses unique external identities and retains account/category/SKU
and repeat-provisioning assertions. MIS uses posted entries in isolated company
fixtures: it proves a nonzero unfiltered result before testing the supported
mis_analytic_domain filter, and asserts actual account rows and exact labels for
two companies and one company with the toggle both enabled and disabled. It uses
account.company_ids. No production MIS, fee provisioning, auth or dependency
behavior is changed by this test follow-up. MIS manifest versions remain unchanged.

## Exact commands and results

Runner directory: /tmp/azmera-sh-release-alignment-20261130/.

- `python3 qa-rehearsal.py upgrade`: explicit and repeated 29-addon upgrades
  passed with business, cron, attachment, installed-module, helper and stored
  manifest-version preservation checks.
- `python3 qa-rehearsal.py targeted 2`: 15 native tests, zero failures/errors,
  zero skips. The first attempt caught an empty optional report-currency value
  in the new helper; it was corrected to the verified company currency. The
  earlier failed evidence is preserved; no failure was waived.
- `python3 qa-rehearsal.py fresh`: 3,973 reported tests, zero failures/errors,
  30 existing native skips.
- `python3 qa-rehearsal.py full`: 3,973 reported tests, zero failures/errors,
  six existing native skips. Post-suite preservation checks passed.
- Separate fresh shell check verified all 29 installed module versions, the
  imported helper digest and zero missing attachment files.
- AST parsing, XML syntax/scope, file-size/line-length checks and git diff
  whitespace checks passed. All ten exports remained unchanged during testing;
  current worktree code/data matches the tested exports. Ruff is unavailable
  locally and was not run. No uninstall gate was run in this approved scope.

Native skips remain unverified coverage. Fresh budget cases lack accounting
prerequisites; restored skips involve module timing, optional/unavailable fields,
a second-company security fixture, and excluded Blended provider work. Exact
skip records and command arguments are retained with native summaries and log
hashes privately under local/validation/sh-release-20261130/results. These local
mocked/in-process checks do not prove external provider or Odoo.sh acceptance.

## Review, lifecycle and next gate

Senior review: the runtime change remains a narrowly scoped ORM cron flag
migration and protected XML, safe on repeat upgrade. The fixture changes leave
production contracts intact. QA review: positive accounting data and explicit
nonempty row assertions remove the previous fresh-database false positives;
all three restored-data failures are resolved in the tested export. No new
critical/high code finding remains in this bounded change.

The original local reference runtime and VPS remain untouched. Recovery copies
and source evidence are private. E-commerce/MIS edits are intentional uncommitted
WIP on matching feature/19.0/cron-upgrade-preservation branches; Winemaking's
existing publication feature branch is clean. Parent sh_test source edits remain
uncommitted with the original selected stable pins, pending publication of fixes.
No commit, push, merge, tag or live deployment was performed.

Preliminary status: local gates passed; final release readiness is blocked by
unpublished fixes/exact parent pins and missing Odoo.sh acceptance. Next finite
step: approve committing/publishing the reviewed fixes and promoting the three
scoped components to 19.0, then refresh sh_test to those exact release heads and
validate target build/upgrade/workflows. Actual SSH/build identity is still
needed. Tags require passing target evidence and a reviewed name/source manifest.
