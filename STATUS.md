# Status

**Updated:** 2026-12-17

## Health

The last run of every workflow on each repository's `main`, read from GitHub when the site is built.
<!-- health -->

## Current state

- The site is published at <https://cesarcastrocuba.github.io/forge-platform/> by the `pages`
  workflow, which calls CoreForge's `reusable-pages.yml`, on every merge and every six hours.
  Pages: Home; the Start menu (Get started, FAQ, Glossary); Products, Library and Architecture; the Engineering menu (Delivery, Testing,
  Documentation, Stack and versions); the Project menu (Roadmap, Releases, Decisions
  `PLAT-DEC-001` to `PLAT-DEC-011`, Status, Site changelog, Contributing, Security), in the portal
  layout of `assets/platform.css`.
- Every figure is generated at build: products, layers, tiers and books from CoreForge's repository
  registry (this repository has the `platform` kind), series order and editions from the hub's
  catalog, the Versions page from CoreForge's stack check of every active repository, the Releases
  page, the releases feed and the health lights from GitHub's API (read with the workflow's
  read-only token); the roadmap's state from the conditions of each row of `roadmap.toml`
  (`PLAT-DEC-011`). The hero, breadcrumbs, "On this page", search, Copy buttons, dark toggle,
  phone menu and `404.html` are DesignForge's and CoreForge's shared site parts (`DF-DEC-005`,
  `CF-DEC-014`); `assets/platform.css` keeps only the platform's own pictures.
- Pins: CoreForge `v0.21.0`, DesignForge `v0.11.0` (theme) and DiagramForge `v0.6.0` (architecture
  diagram), as in the generated stack block of `CONTRIBUTING.md`.
- CoreForge's extraction clean-up table lives on the [Roadmap](docs/roadmap.md); it records the
  three extraction waves of 2026-12-12.

## Next actions

- The testing strategy (`PLAT-DEC-007`) is in force since CoreForge 0.19.0: the Owner re-runs
  `repo-settings.sh` so "code / Architecture" and "code / Coverage" become required checks; then
  test markers by type (see the [Testing](docs/testing.md) page). Roll out the documentation checks (`PLAT-DEC-008`) in the phases of the
  [Documentation](docs/documentation.md) page; other work is on the [Roadmap](docs/roadmap.md), whose
  state the site computes from `roadmap.toml`.
