# Changelog

All notable changes to this repository are recorded here. The site is not versioned: every merge to
`main` publishes it.

## Unreleased

### Added

- The platform site (`PLAT-DEC-001`): home, products, architecture, library, roadmap and decisions,
  built by CoreForge's docs-site generator with the DesignForge theme. `scripts/build_pages.py`
  fills the product and library lists from CoreForge's repository registry and draws the
  architecture diagram with DiagramForge.
- `PLAT-DEC-001` to `PLAT-DEC-005` and the extraction clean-up table, moved from CoreForge.
- The Versions page: the registry's shared stack and what each active repository uses, read with
  CoreForge's stack check (`scripts/collect_stack.py`, CoreForge v0.10.0).
- The CoreForge SDLC baseline: `hygiene` and `content` workflows, Dependabot, security policy.
