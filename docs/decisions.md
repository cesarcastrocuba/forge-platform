# Decisions

Owner decisions that span more than one repository, numbered `PLAT-DEC-NNN`. A decision that
concerns one repository stays in that repository's own register; this page links to them and
copies none. Rows 002 to 005 record rules the Owner had already approved in the project before this
repository existed, with the date and the register where each was first written.

<!-- decisions -->

<!-- site:skip -->
| ID | Status | Decision | Rationale |
| --- | --- | --- | --- |
| PLAT-DEC-001 | Approved | Owner decision 2026-12-11: the platform has its own public repository, `forge-platform`, and site at <https://cesarcastrocuba.github.io/forge-platform/>. It holds the platform's home page, the products, the architecture, the library, the roadmap and this register, and no product code. The site is built like the forges' sites (CoreForge's docs-site generator with the DesignForge theme). The repository registry stays in CoreForge (`sdlc/repos.json`, `CF-DEC-006`): the site reads it at the CoreForge commit it pins. The hub stays the library of record; this site links to it and copies nothing from its catalog. | No page presented the platform as a whole: CoreForge's README introduced the family of forges and cross-repository rules lived only in each repository's register or in notes. Keeping the registry in CoreForge keeps the base free of a dependency on this repository, since the repository settings read it. |
| PLAT-DEC-002 | Approved | Owner decision 2026-12-11, first recorded with CoreForge `CF-DEC-005` and DiagramForge `DG-DEC-001`: every extraction to a shared repository deletes the original in the forge it left; no copy is kept. The [extraction clean-up table](roadmap.md#extraction-clean-up) tracks each move until the copy is gone from `main`. | Two copies drift; one copy is the only way to know which one the products use. |
| PLAT-DEC-003 | Approved | Rule of every repository's `AGENTS.md`: a repository installs another at a released commit and never imports a sibling checkout; released tags are never moved or deleted, and the hub's history and `toolkit-v*` tags are never rewritten because earlier pins install from them. | A pin to a commit gives reproducible builds; a moved tag would change what an old edition was built with. |
| PLAT-DEC-004 | Approved | Owner decision 2026-12-11, first recorded as DesignForge `DF-DEC-003`: every site of the platform draws the same header and footer from DesignForge; a site's own pages, menus and footer lead are its only differences. | The forges' sites had drifted apart in their header and footer; one source keeps them the same. |
| PLAT-DEC-005 | Approved | Owner decision 2026-12-10, first recorded in the SDLC baseline (CoreForge `CF-DEC-001`): every repository uses `<type>/<topic>` branches, Conventional Commit pull-request titles and squash merges, and runs CoreForge's SDLC baseline pinned to a release. | One way of working across every repository, checked by the same reusable workflows. |
| PLAT-DEC-006 | Approved | Owner decision 2026-12-11: every site of the platform links this site from its header, as "Forge Platform" with the signpost icon. The forges' documentation sites list it with CoreForge's `[[links]]` in `site.toml`; the HandbookForge portal, the hub and the DocForge site take the link from DesignForge (`sitechrome.PLATFORM_LINK`); books and case sites get it at their next edition, since published editions are never rebuilt. | Any reader of any product can find the rest of the platform in one click; one source for the link keeps its text and address the same everywhere. |
| PLAT-DEC-007 | Approved | Owner decision 2026-12-13 ("Sí, con suelo = cobertura actual"): every repository tests itself against one strategy, published on the [Testing](testing.md) page. Twelve test types (unit, contract, architecture, CLI and integration, golden, input safety, end-to-end build, browser, accessibility, content, minimum Python, security), each required, recommended or not applicable by kind of repository in CoreForge's registry. Architecture rules are checked from the registry's layers and `uses` by a CoreForge command, not copied into each repository. Code coverage has a floor per forge, set at its coverage when introduced (rounded down to a multiple of five), that never goes down. One set of Ruff rules for every forge, mypy on every package, and security tests added to what runs today: Ruff `S` rules, OpenSSF Scorecard, a CycloneDX SBOM and build provenance attestation on every release, input safety and property-based tests, and security rules in `coreforge site-check`. New checks run report-only until each repository is clean, then become required. | No repository wrote down which tests it runs or why; only DiagramForge and DocForge checked their boundaries, and CoreForge's baseline promised a coverage floor that no workflow measured. One strategy keyed to the registry gives every new repository its obligations when it is registered. |
| PLAT-DEC-008 | Approved | Owner decision 2026-12-13 ("los seis, aviso y luego bloqueo", D1-D3 as recommended): documentation is verified like code, as the [Documentation](documentation.md) page describes. Every version, command or link a document repeats has an owner, and CI compares the document with it: generated blocks from CoreForge's registry, a `doc-currency.toml` in every repository, commands against the installed CLIs' `--help`, links between repositories against their `main`, and on every pull request a reason when code changes without documentation. The checks live in CoreForge (`CF-DEC-012`) and run in the common tier's Documentation job, report-only for one week after each repository adopts them, then blocking; a daily audit keeps one issue per repository with findings in CoreForge. | After every change the Owner had to ask by hand for the documentation of the platform, products and sites to be updated; the 2026-12-12 audit found stale version tables, old commands, moved paths, dead links between repositories and duplicated guides that no check caught. |
<!-- /site:skip -->

## Where each repository keeps its decisions

| Repository | Register |
| --- | --- |
| CoreForge | [`CF-DEC`](https://github.com/cesarcastrocuba/coreforge/blob/main/docs/decisions.md) |
| DesignForge | [`DF-DEC`](https://github.com/cesarcastrocuba/designforge/blob/main/docs/decisions.md) |
| DiagramForge | [`DG-DEC`](https://github.com/cesarcastrocuba/diagramforge/blob/main/docs/decisions.md) |
| HandbookForge | [`HF-DEC`](https://github.com/cesarcastrocuba/handbookforge/blob/main/docs/decisions.md) |
| Handbook Hub | [`HUB-DEC`](https://github.com/cesarcastrocuba/handbooks-hub/blob/main/docs/decisions.md) |
| DocForge | No register yet; its specifications under [`docs/specs/`](https://github.com/cesarcastrocuba/docforge/tree/main/docs/specs) |
| Each handbook | Its own `DECISIONS.md` |

## Recording a decision

1. Add the proposal in a pull request with context, alternatives and consequences.
2. Keep the status **Proposed** until the Owner confirms it.
3. Do not rewrite an approved decision; supersede it with a new row that references the old ID.
