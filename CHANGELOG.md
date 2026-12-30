# Changelog

All notable changes to this repository are recorded here. The site is not versioned: every merge to
`main` publishes it.

## Unreleased

### Changed

- The Decisions table, the Roadmap board and the diagrams come from the shared parts instead of this
  site's own copy: CoreForge `projectsite.decision_rows` (grouped by topic) and
  `projectsite.roadmap_board`, release lines from `projectsite.release_summary`, and DesignForge's
  figure, so each diagram also shows its YAML (tabs *Diagram*, *YAML*, *Side by side*, *Copy* and
  full screen). The copied CSS and script are gone; `roadmap.json` rows of open work carry `met` and
  `total`, so every forge's Roadmap draws the same progress bars. Pins CoreForge `v0.27.0` and
  DesignForge `v0.22.0`.

### Added

- DiagramForge 0.12.0: its card and page name six diagram packs (`infrastructure` and `data` are new) and
  45 types; `PLAT-DEC-014` records that a DocForge architecture document draws the architecture,
  infrastructure and data diagram packs.

- Each worked-case document lists its cases, read from the `cases-index.json` of the site's latest
  release; the links use the site address of the hub's catalog.

- The home's "Markdown in, every format out" diagram shows every forge: HandbookForge, DocForge and
  MediaForge build, DesignForge and DiagramForge feed them, CoreForge checks and releases, and
  AssistForge (planned) helps draft. The covers of the series carry each book's short name
  (`[book_initials]` in `platform.toml`), and the latest decisions are a small table.
- Worked cases are shown as documents, one row per series, each beside the handbook it practises.
  Library covers stand upright. Every Engineering and Project page opens with a Description
  heading, and the study products sit under HandbookForge in the Products menu.

- The home's hero draws the platform itself: CoreForge in the middle, every other forge around it
  with what it makes, read from the registry (a forge without a release is drawn dashed, as
  planned). Below it, each series of handbooks takes one line; the latest releases show their time
  and what changed, and the three latest decisions sit beside them.
- Decisions are a table with a filter by topic (`[decision_topics]` in `platform.toml`); each row
  opens to the decision and its rationale.
- The roadmap shows the open work as cards with a progress bar and its conditions folded, and what
  is done as a table, newest first.
- Each product page opens with Description, Features (`[features]` in `platform.toml`) and the
  facts at a glance, before How it fits, Install and Recent releases.
- Before you start says what to install for each path (read, write documents, write a handbook,
  draw diagrams or make videos, contribute) and the command that checks the machine.

- Every diagram gets a full-screen button at its bottom right (Escape closes it).
- Each product page's "Recent releases" table says what changed, from the first item of each
  release's notes; "How it fits" counts the handbooks and case sites that pin the product.
- AssistForge, the common AI engine in preparation, has its role and layer (base) in
  `platform.toml`, so the site builds with CoreForge's current registry.
- The roadmap's `catalog` condition takes `asset`: every published book of the hub's catalog has
  that edition. The EPUB row uses it, so a new book joins it without an edit and the sample
  handbook (not in the catalog) no longer holds it open.

- The site moves to the common template of the forge sites (`PLAT-DEC-013`): Quarto, built by
  `python -m docsite`, with the sidebar, "On this page", search, page tools and the left phone menu
  of every forge site. New pages: Which forge do I need?, Before you start, one page per forge,
  Worked cases, the repository registry, How this site is built and Licences. Every address of the
  earlier site sends the reader to its new page; `roadmap.json` and `releases.xml` keep theirs.
  CoreForge `v0.25.2`. `site.toml`, `scripts/finish_site.py` and `scripts/theme_extras.py` are
  gone (the template does their work).

- The site publishes `roadmap.json`, each roadmap row with its computed column and state, so a
  product's site can show its own rows without copying them.

- The roadmap updates itself (`PLAT-DEC-011`): its rows live in `roadmap.toml`, each with the
  conditions that mark it done (a release, the hub catalog, a pinned version, a file on `main` or
  a merged pull request), and the site computes Done (with date), In progress or Planned at each
  build and every six hours. A row without a condition fails the build and `make check`. New rows:
  the viewer for inner parts only, books with study pages and EPUB, the first videos, the diagram
  leftovers leaving DocForge and the sites' audit fixes; MediaForge's pipeline is Done (0.2.0).
- `PLAT-DEC-010`: every site builds on its pull requests exactly as its deployment does, and that
  check is required. Delivery gains "A pull request builds what the deployment builds" (the check
  of each kind of repository), Testing a rule for it, and the roadmap a row.
- The library, the home figures and the stack read the published case sites from the hub's catalog
  (`case_sites`, schema 1.4, hub `HUB-DEC-068`), so the security architecture cases appear next to
  their book; CoreForge's registry is the fallback for an earlier catalog.
- `PLAT-DEC-009`: one pack name per field in every product (DocForge and DiagramForge packs
  `generic`, `architecture`, `security`), the Pack glossary entry, the security pack on the home
  page's DocForge door and product chips, and the security rows of the roadmap.
- Search from the header: a magnifier button (or `/`, Ctrl+K) opens a search dialog over the page,
  closed with Escape or a click outside; code blocks get a dark panel and a copy button.
- Get started opens with three path cards and numbered steps; the FAQ folds each answer; the
  Glossary shows every term as a card with an index.
- Icons for Get started, FAQ, Glossary, Site changelog and Security (Bootstrap Icons, MIT, added to
  the theme by `scripts/theme_extras.py`; see `NOTICE.md`).

- A clearer site map (owner decision 2026-12-15): Engineering and Project menus, the menu in each
  page's breadcrumb, "How we build" cards on the home page and an "On this page" row on long pages.
- A light per repository: the last run of every workflow on `main`, read from GitHub at build, as
  tiles on Status, a strip on the home page and a dot on each product card.
- The Start menu: Get started (a book, a document or a diagram in five minutes, with the install
  line the registry pins), FAQ and Glossary.
- Site search in every hero (`assets/search.js`, `search.json` written by `scripts/finish_site.py`)
  and a styled 404 page.
- An Atom feed of the releases (`releases.xml`), linked from every page's head and from Releases.
- The Releases page: the latest release of every repository by group and a timeline of the last
  ones, read from GitHub at build; the home page's latest releases show one per repository.
- The Roadmap's Next table as a board (done, in progress, planned), the decisions as cards, a
  matrix of test types by repository with tiles on Testing, and each product's pins, dependants
  and coverage floor on Products.

- The redesigned site, a portal: a hero band on every page, the home's stack of four layers, three
  doors, live figures, the "Markdown in, every format out" flow, the first series on the shelf and
  the latest releases and decision; product cards with versions and chips; the Library by series in
  reading order from the hub's catalog, each book with its case site; layer bands, a component map
  and a dependency matrix on Architecture; clean-up progress on the Roadmap; stack tiles and a Tools
  table on Versions. Its layout is `assets/platform.css`, appended to the DesignForge theme; the
  diagrams are drawn by DiagramForge in the DesignForge colours (`assets/diagram-tokens.json`).
- The Delivery page: the pull-request-to-site pipeline as a DiagramForge swimlane, the three check
  tiers from CoreForge's registry and the guardrails on `main` and the releases.
- The `pages` workflow also runs every six hours, so the generated figures follow the repositories
  without a commit.
- The Documentation page (`PLAT-DEC-008`): how every repository's documentation is checked in
  CI (generated blocks, versions in prose, commands, links between repositories, code changes
  without documentation), the daily audit, how to fix each finding and the rollout.
- The Testing page (`PLAT-DEC-007`): the platform's testing strategy, with the test types
  required by kind of repository, the rules for every repository, coverage per type and the floors,
  the architecture rules, the static analysis, the security tests and the rollout.
- The platform site (`PLAT-DEC-001`): home, products, architecture, library, roadmap and decisions,
  built by CoreForge's docs-site generator with the DesignForge theme. `scripts/build_pages.py`
  fills the product and library lists from CoreForge's repository registry and draws the
  architecture diagram with DiagramForge.
- `PLAT-DEC-001` to `PLAT-DEC-005` and the extraction clean-up table, moved from CoreForge.
- The Versions page: the registry's shared stack and what each active repository uses, read with
  CoreForge's stack check (`scripts/collect_stack.py`, CoreForge v0.10.0).
- The CoreForge SDLC baseline: `hygiene` and `content` workflows, Dependabot, security policy.

### Changed

- DesignForge `v0.15.0` (`838bbfb`: phone menu from the left, the forges in family order, no
  sideways scroll on pages with a hero).
- The Products page and the Current releases list follow the Forges menu's order (DesignForge
  `FAMILY`, `DF-DEC-013`): platform, base, look, products, library.
- DesignForge `v0.14.0` (`84a4e68`: poster component and the viewer's section preview), the version the CoreForge registry sets next (`coreforge repin`).
- CoreForge `v0.23.0`, DesignForge `v0.13.2` and DiagramForge `v0.7.0`, the versions the CoreForge
  registry sets (`coreforge repin`, CoreForge `CF-DEC-016`); on a phone the Quarto sites now open
  their menu on the right, like this one.

- The common top bar (`PLAT-DEC-012`, DesignForge `DF-DEC-009`): the home leaves the navbar (the
  brand opens it), a Forges menu lists every site of the family, the footer ends with the family
  line, and "Site changelog" is "Changelog" in the Project menu, as on every site. Pins CoreForge
  `v0.22.0` and DesignForge `v0.12.1`.

- DesignForge `v0.9.3` (`896a8ec`, `DF-DEC-006`): the site moves like the Quarto sites (theme change revealed in a circle from the toggle, page transition, scroll reveals, link underline, button lift, CSS reading progress) and a `site-diagram` figure turns to light lines in dark mode: the home page's diagrams are now readable in dark mode.
- Pins CoreForge `v0.20.0` (`9f5438c`, the shared docs-site chrome) and DesignForge `v0.9.1`
  (`fcd258c`, the shared site components).
- One look with every product site (owner request 2026-12-15): the hero, breadcrumbs, "On this
  page", cards, doors, buttons, questions, search (the same dialog as the Quarto sites, Ctrl+K or
  /), Copy buttons, dark toggle, phone menu, reading progress and the 404 page now come from
  DesignForge (`DF-DEC-005`) and CoreForge's docs-site generator (`CF-DEC-014`). Removed the
  platform's own copies: `assets/site.js`, `assets/icons.json`, the search and 404 code of
  `scripts/finish_site.py`, the hero, crumb and contents code of `scripts/build_pages.py` and about
  90 lines of `assets/platform.css`.

- The home page presents DocForge for documents of every kind (architecture, CVs and cover letters,
  slide decks, proposals, any Markdown), with examples on its door.
- Page text and hero introductions use the full width of every page; the Security page has a hero.
- Testing page: the strategy is in force (CoreForge 0.19.0, `CF-DEC-013`): coverage and floors of every forge and the hub, the security tests that run now (Ruff `S`, OpenSSF Scorecard, SBOM and attestations, input safety, mixed content) and the rollout state. CoreForge pinned at v0.19.0.
- Pins CoreForge v0.17.0 (`5e2e9eb`); the Testing page lists each repository's test types and coverage floor from the registry (`PLAT-DEC-007` phase 5).
- Pins CoreForge v0.15.0 (`7151176`), DesignForge v0.7.0 (`f375aff`) and DiagramForge v0.3.0 (`541d133`) where used; the CONTRIBUTING stack table is regenerated.
- The `pages` workflow calls CoreForge's `reusable-pages.yml` v0.14.0 (build, deploy from main, then `site-check` of the deployed pages).
- Pins CoreForge v0.14.0 (`52c4c12`) and DesignForge v0.6.0 (`47f8503`) where used; the CONTRIBUTING stack table is regenerated.
- Shared stack (CoreForge `CF-DEC-008`, `CF-DEC-009`): Python 3.14, CoreForge v0.12.1 in every pin,
  DesignForge v0.4.3; `CONTRIBUTING.md` carries the generated stack block that the hygiene check
  verifies; Dependabot leaves forge pins to the alignment pull requests.
- The Versions page reads CoreForge 0.12's registry (`{version, sha}` pins), adds uv and the forge
  releases, and checks each repository exactly against the registry on CoreForge's `main`, as the
  daily `stack-audit` does; fixtures refreshed from the live repositories.

### Fixed

- A cut-off answer from GitHub (`IncompleteRead`) is a warning, like any other failed read, and
  the releases feed is always written, empty when the releases could not be read (a preview build
  without a token over the rate limit).
- The library, the home figures and the worked-cases page list every handbook of the hub's catalog
  (15 books in five trilogies), not only the books CoreForge's registry had at the pinned commit
  (7); each case site sits beside its book again. The series come in the order the library grew
  (architecture, security, AI, data, cloud); the home shelf names the other series. The registry
  is read from CoreForge's `main` (the pinned commit is the fallback), as the stack check already
  did.
- The titles on the book covers are readable (light on every cover), and the shelf holds three
  books to a row on a wide screen, one trilogy per row.
- "All decisions" on the home's dark decision card is readable.
- The outputs above the home stack include EPUB and MP3; the doors, HandbookForge's and
  MediaForge's roles and chips name EPUB, Markdown, study pages and podcast MP3.

- Two roadmap rows stayed In progress although their work was done: the diagram leftovers row
  asked for `tests/fixtures/diagrams` to disappear from DocForge, but DocForge's own tests still use
  24 of those files (now: DocForge pull request 95, which moved the rest); the sites' audit row
  named DiagramForge pull request 28, closed without merging (now: 30, which shipped the fix).
- A row whose pull request was closed without merging now shows in a Blocked column, so a wrong
  condition no longer reads as work in progress.
- MediaForge shows as released: its registry entry in CoreForge's stack (`v0.2.0`) makes the home
  and Products drop "planned" and "no release yet"; its description, the home outputs (MP4 is no
  longer "soon"), the README and the Architecture diagram say what it does now.
- The home's library band counts the hub catalog's handbooks, as the hub does (6, not the 7 book
  repositories of the registry, which include the sample).
- The library and the counts read a book's published state from the hub's catalog: a book the catalog lists as published (the security trilogy since 2026-12-16) shows its edition and reading link even while CoreForge's registry still calls it pending.
- The health light of the Forge Platform no longer shows amber because of the very run that
  builds the site: that run is skipped and the one before it counts.
