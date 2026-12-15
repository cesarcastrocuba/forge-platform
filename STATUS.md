# Status

**Updated:** 2026-12-15

## Current state

- The site is published at <https://cesarcastrocuba.github.io/forge-platform/> by the `pages`
  workflow, which calls CoreForge's `reusable-pages.yml`, on every merge and every six hours.
  Pages: Home, Products, Library and Architecture; the Engineering menu (Delivery, Testing,
  Documentation, Stack and versions); the Project menu (Roadmap, Releases, Decisions
  `PLAT-DEC-001` to `PLAT-DEC-008`, Status, Site changelog, Contributing, Security), in the portal
  layout of `assets/platform.css`.
- Every figure is generated at build: products, layers, tiers and books from CoreForge's repository
  registry (this repository has the `platform` kind), series order and editions from the hub's
  catalog, the Versions page from CoreForge's stack check of every active repository, the Releases
  page from GitHub's API (read with the workflow's read-only token).
- Pins: CoreForge `v0.19.0`, DesignForge `v0.8.0` (theme) and DiagramForge `v0.3.0` (architecture
  diagram), as in the generated stack block of `CONTRIBUTING.md`.
- CoreForge's extraction clean-up table lives on the [Roadmap](docs/roadmap.md); it records the
  three extraction waves of 2026-12-12.

## Next actions

- The testing strategy (`PLAT-DEC-007`) is in force since CoreForge 0.19.0: the Owner re-runs
  `repo-settings.sh` so "code / Architecture" and "code / Coverage" become required checks; then
  test markers by type (see the [Testing](docs/testing.md) page). Roll out the documentation checks (`PLAT-DEC-008`) in the phases of the
  [Documentation](docs/documentation.md) page; other work is in the [Roadmap](docs/roadmap.md)'s
  Next table.
