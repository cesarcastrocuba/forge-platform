# Status

**Updated:** 2026-12-13

## Current state

- The site is published at <https://cesarcastrocuba.github.io/forge-platform/> by the `pages`
  workflow, which calls CoreForge's `reusable-pages.yml`. Pages: home, products, architecture,
  library, testing, versions, roadmap and decisions (`PLAT-DEC-001` to `PLAT-DEC-007`).
- The Products and Library pages come from CoreForge's repository registry, where this repository
  is registered with the `platform` kind; the Versions page comes from CoreForge's stack check of
  every active repository.
- Pins: CoreForge `v0.16.0`, DesignForge `v0.8.0` (theme) and DiagramForge `v0.3.0` (architecture
  diagram), as in the generated stack block of `CONTRIBUTING.md`.
- CoreForge's extraction clean-up table lives on the [Roadmap](docs/roadmap.md); it records the
  three extraction waves of 2026-12-12.

## Next actions

- Roll out the testing strategy (`PLAT-DEC-007`) in the phases of the [Testing](docs/testing.md)
  page; other work is in the [Roadmap](docs/roadmap.md)'s Next table.
