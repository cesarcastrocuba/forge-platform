# Roadmap

What the platform is building next, across repositories. Each forge's own plans are in its
`STATUS.md`; this page keeps only work that spans more than one repository.

## Next

<!-- roadmap-board -->

<!-- site:skip -->
| Work | Repositories | State |
| --- | --- | --- |
| A link back to this site in the header of every site (`PLAT-DEC-006`) | DesignForge `0.5.0` and CoreForge's docs-site generator, then every forge, the hub and DocForge; books and case sites at their next edition | Done (2026-12-12): forges, hub and DocForge; the books from SA 6.1.3, SW 1.0.3 and EA 1.0.4; the case sites from SA cases v1.3.5, SW cases v1.0.5 and EA cases v1.0.5 |
| One shared diagram renderer for the books, replacing their three copies of `scripts/render_diagrams.py` (DiagramForge phase D3) | DiagramForge, HandbookForge, the books | Done (2026-12-12): DiagramForge `0.2.0` `diagramforge.graphviz` (transparent style for new books), HandbookForge `0.30.0` `handbookforge diagrams` and the `diagrams` check step |
| One testing strategy for every repository (`PLAT-DEC-007`, [Testing](testing.md)) | CoreForge first (registry, `coreforge arch-check`, coverage), then every forge and the hub; security tests; blocking checks | Done 2026-12-15 (CoreForge 0.19.0); next: test markers by type |
| Documentation verified in CI (`PLAT-DEC-008`, [Documentation](documentation.md)) | CoreForge first (`docs-check`, Documentation job, daily `docs-audit`), then every repository | Done (2026-12-14): CoreForge pull request 51 (`docs-check`, `docs-touched`, daily `docs-audit`); every repository runs the Documentation job |
| The security trilogy: Security Architecture, Secure Software Delivery, Detection and Incident Response | Three book repositories, the hub catalog | Done (2026-12-16): the three books at 1.0.0 in the catalog's Security trilogy series |
| One pack name per field in every product (`PLAT-DEC-009`): DocForge and DiagramForge packs `generic`, `architecture`, `security` | DiagramForge `0.4.0` (diagram packs, three security diagrams), DocForge `0.9.0` (security pack of eight document types), this site | Done (2026-12-16): DiagramForge `0.4.0` and DocForge `0.9.0` |
| Security case sites, then links from the books to the cases and back | Three new case repositories, CoreForge registry, the security books' 1.1.0 editions, back-link editions of the architecture books | Done: case sites published 2026-12-16 (Security Architecture cases `1.0.3`, Secure Software Delivery cases `1.0.0`, Detection and Response cases `1.0.1`); security books `1.1.0` and architecture books SA `6.1.5`, SW `1.0.5`, EA `1.0.6` published 2026-12-17 |
| One look for every site (DesignForge `DF-DEC-005`, `DF-DEC-006`): shared hero, doors, cards, search, motion; book web homes with a hero | DesignForge, CoreForge docs-site generator, every forge, the hub, the books and case sites | Done (2026-12-16): DesignForge `0.9.3`, HandbookForge `0.36.0`, DocForge `0.9.2`; each book and case site at its next edition |
| The hub catalog as the one source of what is published, books and case sites (`HUB-DEC-068`) | The hub, HandbookForge, DocForge, this site | Done (2026-12-16): catalog schema `1.4`, HandbookForge `0.37.0` |
| Study products from the books, built without AI: study data per edition, a study page per chapter (mind map, interactive infographic, flashcards, quiz, "More to study"), the learning document pack (flashcards, quiz, study guide, briefing, executive summary, one-page infographic poster), EPUB, and one web viewer for a book's inner parts (deck slides, flashcards, quiz); books and documents are read on their own web pages | DesignForge (viewer), DiagramForge (mind map, `infographic` pack), HandbookForge (study data, study pages, EPUB), DocForge (`learning` pack, `viewer` format), then the hub and the books at their next edition | Released 2026-12-17: DesignForge `0.10.0`, DiagramForge `0.6.0`, HandbookForge `0.38.0` and DocForge `0.10.0`; the viewer kept for inner parts in DesignForge `0.11.0`, HandbookForge `0.39.0` and DocForge `0.11.0` (no page pictures of PDFs); installed by the hub; each book gets its study pages and EPUB at its next edition |
| MediaForge: chapter videos built from the books | MediaForge, on CoreForge and DesignForge | Planned in its own project |
| Spanish editions of the handbooks | HandbookForge, the hub, the books | Proposed |
| Pull requests build each site as its deployment does (`PLAT-DEC-010`, [Delivery](delivery.md#a-pull-request-builds-what-the-deployment-builds)) | CoreForge `0.21.0` (`site-check --dir`, registry `site_check`), then every forge, MediaForge, this site, the hub, the case sites and the books; the Owner re-runs `repo-settings.sh` | In progress (2026-12-17): pull requests open in every repository |
<!-- /site:skip -->

## Extraction clean-up

Every extraction ends by deleting the original in the forge it left (`PLAT-DEC-002`). A row is
closed only when the copy is gone from `main` and the forge pins the released package instead.

<!-- cleanup-progress -->

| Original copy | Moved to | Deleted by | State |
| --- | --- | --- | --- |
| DocForge `src/docforge/diagrams/` and its engine tests | DiagramForge `0.1.0` | DocForge PR 53 | Done (2026-12-11) |
| HandbookForge theme: tokens, token schema, fonts, HTML and portal stylesheets, DOCX and Typst references, favicon | DesignForge `0.2.0` | HandbookForge PR 24 | Done (2026-12-11) |
| HandbookForge's generators of DesignForge assets (`generate_reference_docx.py`, `subset_web_fonts.py`) | DesignForge `0.6.0` (`designforge.reference_docx`, `scripts/subset_web_fonts.py`) | HandbookForge `0.32.0` | Done (2026-12-12) |
| HandbookForge web utilities: `llms.txt`, sitemap and head metadata, `site_check.py`, contrast | CoreForge `0.7.0` | HandbookForge PR 25; a forwarder stays until the template and the hub call `coreforge site-check` | Done (2026-12-11; the forwarder goes with that switch) |
| DocForge look and web duplicates: copied fonts, `llms_txt`, `contrast_ratio`, the web look taken from HandbookForge | DesignForge `0.2.0` and CoreForge `0.7.0` | DocForge PR 54 | Done (2026-12-11) |
| DesignForge's own `contrast_ratio` | CoreForge `0.7.0` | DesignForge PR 5 | Done (2026-12-11) |
| Handbook site chrome that DocForge borrowed from HandbookForge | DesignForge `0.3.0` `sitechrome` | HandbookForge PR 26; DocForge PR 55 | Done (2026-12-11) |
| The books' three `scripts/render_diagrams.py` copies | DiagramForge `0.2.0` through HandbookForge `0.30.0` | SA PR 73, SW PR 72, EA PR 56 | Done (2026-12-12) |
| HandbookForge and DocForge Word font embedding (two `docx_fonts` modules) | DesignForge `0.6.0` `designforge.docx` | HandbookForge `0.32.0`, DocForge `0.8.0` | Done (2026-12-12) |
| HandbookForge `site_check` forwarder | CoreForge `coreforge site-check` | HandbookForge `0.32.0`, template `1.25.0` | Done (2026-12-12) |
| The case sites' copied `read_edition.py` and three release workflows | DocForge `0.7.0` `reusable-cases-release.yml` and `docforge site read-edition` | The three case sites | Done (2026-12-12) |
| Each forge's own documentation-site workflow | CoreForge `0.14.0` `reusable-pages.yml` | CoreForge, DesignForge, DiagramForge, forge-platform, HandbookForge `0.32.0`, DocForge `0.8.0` | Done (2026-12-12) |
| HandbookForge `archive_tree` and DocForge checksum code | CoreForge `0.14.0` `coreforge.reproducible.zip_tree`, build info and checksums | HandbookForge `0.32.0`, DocForge `0.8.0` | Done (2026-12-12) |
| Three Quarto theme stagings (books, portal, DocForge site and case sites) | DesignForge `0.7.0` `designforge.quarto` | HandbookForge `0.33.0`, DocForge `0.8.0` | Done (2026-12-12) |
| DocForge `design/sites.yaml` and the hub's list of case sites | CoreForge `0.15.0` registry (`pack`, `read_branch`, `companion_of`, packaged registry) | DocForge `0.8.0`, HandbookForge `0.33.0` | Done (2026-12-12) |
| DocForge `design/tokens.json` (second copy of the document key palette) | DiagramForge `tokens/builtin.json`, with DesignForge's handbook look layered over every document | DocForge `0.8.0` | Done (2026-12-12) |
| DiagramForge commands inside DocForge (render, check, import, compare, icons) | DiagramForge `0.3.0` `diagramforge` command (`DG-DEC-003`) | DocForge `0.8.0` (its `docforge diagram` stays as a thin wrapper) | Done (2026-12-12) |
| Solutions Architecture `generate_catalogs.py` (generated appendices) | HandbookForge `0.34.0` `handbookforge catalogs` (`HF-DEC-008`, opt-in `catalogs.yaml`) | SA book (`DEC-047`); other books opt in at their next edition | Done for SA (2026-12-12) |
| HandbookForge `doc_currency`, book SEO head and sitemap code, three social-card drawings | CoreForge `0.16.0` `coreforge.currency`, `coreforge.site.set_head_tags`; DesignForge `0.8.0` `designforge.social.typst_card` | HandbookForge `0.34.0` | Done (2026-12-12) |
| Screenshot and pixel-compare scripts (HandbookForge previews, DocForge brand parity) | CoreForge `0.16.0` `coreforge.evidence` (extra `evidence`) | HandbookForge `0.34.0`; DocForge PR 70 (unreleased); DiagramForge keeps its own `compare` (CoreForge `CF-DEC-010`) | Done (2026-12-12) |

This table moved here from CoreForge's `STATUS.md` on 2026-12-11; it is kept here from now on. The
rows dated 2026-12-12 are the three waves of the second extraction plan.
