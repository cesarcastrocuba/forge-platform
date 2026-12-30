# Glossary

The words this site and the forges use, in alphabetical order, each with the page that explains it
best.

**Architecture check**: `coreforge arch-check`: a repository may pin only repositories in its own
layer or the layers below, never one above, and pins may not form a cycle. See
[Testing](testing.md).

**Case site**: A site of worked examples for a handbook, written as DocForge documents (for example
a solution architecture document and its decision records) and published on its own. See
[Library](library.md).

**Catalog**: The hub's list of approved book releases (`catalog/catalog.json`). The library and this
site read the series order and editions from it.

**Check tier**: A group of CI jobs every repository of a kind runs: hygiene, content and code. The
tiers come from CoreForge's registry. See [Delivery](delivery.md).

**Coverage floor**: The lowest line and branch coverage a forge's tests may reach; set from the
measured coverage rounded down to five and never lowered. See [Testing](testing.md).

**DEC register**: Each repository's numbered decisions (`CF-DEC`, `HF-DEC`, `DF-DEC`, `HUB-DEC`...).
A decision that spans repositories is a `PLAT-DEC` on [Decisions](decisions.md).

**Edition**: A published, immutable release of a book: HTML reading site, PDF, DOCX and source
bundle, built once from one commit and verified.

**Forge**: A product of the platform with its own repository, releases and site: CoreForge,
DesignForge, DiagramForge, HandbookForge, DocForge and MediaForge. See [Products](products.md).

**Generated block**: A part of a Markdown file between `coreforge:<name>:begin` and `:end` markers
that `coreforge docs-blocks --write` rewrites from the registry; never edited by hand. See
[Documentation](documentation.md).

**Hub**: The Handbook Hub: the library's portal and catalog. It installs one pinned HandbookForge
release.

**Layer**: Where a repository sits in the stack: base (CoreForge), look and diagrams (DesignForge,
DiagramForge), products (HandbookForge, DocForge, MediaForge) and library (hub, template, books,
case sites). See [Architecture](architecture.md).

**Pack**: A named group of a product's types for one field. DocForge has document packs and
DiagramForge diagram packs with the same names (`generic`, `architecture`, `security`;
`PLAT-DEC-009`); DiagramForge also has `infrastructure`, `data` and `infographic` (`PLAT-DEC-014`). DiagramForge's icon packs are vendor icons, not types.

**Pin**: A dependency on another repository at the full commit of one of its releases, never a
branch.

**Registry**: CoreForge's `sdlc/repos.json`: every repository, its kind, layer, site, pins, coverage
floor and the shared stack. Every list on this site is generated from it.

**Repin cascade**: After a forge release, one pull request per repository that moves its pin to the
new commit; the registry is updated last.

**Reusable workflow**: A CoreForge GitHub Actions workflow (hygiene, content, code, pages, release)
that repositories call at a pinned commit instead of copying it.

**Series**: Books read in order, such as the architecture trilogy (enterprise, solutions, software).
The position comes from the hub's catalog.

**Stack check**: `coreforge stack-check`: compares the versions a repository uses (Python, uv,
actions, forges, tools) with the registry's. See [Stack and versions](versions.md).

**Template**: `handbooks-template`, the starting point of a new book, mirrored from HandbookForge.
See [Get started](get-started.md).
