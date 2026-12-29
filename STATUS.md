# Status

Where the platform stands: the health of every repository's workflows, what is done and what
is open.

**Updated:** 2026-12-22

## Health

The last run of every workflow on each repository's `main`, read from GitHub when the site is built.
<!-- health -->

## Current state

- The site is published at <https://cesarcastrocuba.github.io/forge-platform/> by the `pages`
  workflow, which calls CoreForge's `reusable-pages.yml`, on every merge and every six hours. Since
  2026-12-22 it is on the common template of the forge sites (`PLAT-DEC-013`), built with Quarto by
  `python -m docsite`: Get started (Overview, Which forge do I need?, Before you start, FAQ,
  Glossary), Products (an overview, one page per forge, study products), Library (books, worked
  cases), Engineering (Architecture, Delivery, Testing, Documentation, Stack and versions, the
  repository registry) and Project (Status, Roadmap, Releases, Changelog, Decisions `PLAT-DEC-001`
  to `PLAT-DEC-013`, Contributing, How this site is built, Security, Licences). Every address of
  the earlier site sends the reader to its new page.
- Every figure is generated at build: products, layers, tiers and books from CoreForge's repository
  registry (this repository has the `platform` kind), series order and editions from the hub's
  catalog, the Versions page from CoreForge's stack check of every active repository, the Releases
  page, the releases feed and the health lights from GitHub's API (read with the workflow's
  read-only token); the roadmap's state from the conditions of each row of `roadmap.toml`
  (`PLAT-DEC-011`). The bar, sidebar, page header, "On this page", search, page tools, phone menu
  and `404.html` are the template's (CoreForge `CF-DEC-017` and `CF-DEC-018`, DesignForge
  `DF-DEC-014`); `assets/platform.css` keeps only the platform's own pictures.
- Pins: CoreForge `v0.25.2`, DesignForge `v0.16.2` (look) and DiagramForge `v0.7.0` (architecture
  diagram), as in the generated stack block of `CONTRIBUTING.md`.
- CoreForge's extraction clean-up table lives on the [Roadmap](docs/roadmap.md); it records the
  three extraction waves of 2026-12-12.

## Next actions

- The testing strategy (`PLAT-DEC-007`) is in force since CoreForge 0.19.0: the Owner re-runs
  `repo-settings.sh` so "code / Architecture" and "code / Coverage" become required checks; then
  test markers by type (see the [Testing](docs/testing.md) page). Roll out the documentation checks (`PLAT-DEC-008`) in the phases of the
  [Documentation](docs/documentation.md) page; other work is on the [Roadmap](docs/roadmap.md), whose
  state the site computes from `roadmap.toml`.
