# App icon branding — 2026-12-07

## Purpose and scope

Normalize the Apps cards and existing launcher/install icon paths for the selected Odoo 19 release addons. General/custom modules use the Azmera ring with Odoo; OCA-derived addons use the same ring with OCA. Doppler uses its existing provider logo inside the ring. Commerce7 and InnoVint provider logos are unchanged.

## Assets and implementation

`static/description/icon.png` is the explicit manifest icon in each changed addon. Existing `install_icon.png` aliases receive the same pixels so callers keep working. Each self-contained `icon.svg` uses the same established Azmera Odoo ring image, clipped to a round frame with transparent outer corners. Odoo keeps its existing center; OCA replaces only the center with OCA lettering; Doppler replaces only the center with the unchanged `doppler.png` provider mark. All PNGs are rendered to 256×256 with Inkscape, so the ring pixels and frame geometry match across all three variants. No external image URLs, fonts or runtime dependencies are introduced.

Only icon assets and manifest `icon`/`version` metadata change. Module versions advance above both inspected release/development versions; other manifest fields, application behavior, permissions, dependencies and XML/menu records are preserved.

| Addon | Center | New version |
|---|---|---|
| mis_builder | oca | 19.0.1.0.4 |
| mis_builder_budget | oca | 19.0.2.1.5 |

## Validation and deployment boundary

Validate manifests with AST parsing and compare all non-icon/version fields with the base commit. Check icon paths, PNG dimensions/RGBA transparency, identical brand hashes, SVG parsing and reproduction, existing menu/settings/install references, allowed diff paths and Git whitespace. Visually inspect the three branded icons and their small-size rendering. Senior/QA review checks inherited/provider identity, metadata compatibility, correct OCA classification and preservation of application behavior.

No business-logic test is added for static icon replacements. Local static validation does not establish an upgraded browser Apps/launcher view. Refresh the Apps list/module metadata on an authorized test instance and inspect installed and uninstalled cards plus any existing root menus. No Odoo database, cron or production runtime is changed by this source task.

The client Lasseter parent and the accepted release tags remain pinned to their existing commits. These PRs target the owning component branches only. Do not update client gitlinks as part of icon publication.
