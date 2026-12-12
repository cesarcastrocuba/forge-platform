# Roadmap

What the platform is building next, across repositories. Each forge's own plans are in its
`STATUS.md`; this page keeps only work that spans more than one repository.

## Next

| Work | Repositories | State |
| --- | --- | --- |
| A link back to this site in the header of every site (`PLAT-DEC-006`) | CoreForge PR 33 and DesignForge PR 14, then each forge, the hub and DocForge; books and case sites at their next edition | In progress |
| One shared diagram renderer for the books, replacing their three copies of `scripts/render_diagrams.py` (DiagramForge phase D3) | DiagramForge, HandbookForge, the books | Done (2026-12-12): DiagramForge `0.2.0` `diagramforge.graphviz` (transparent style for new books), HandbookForge `0.30.0` `handbookforge diagrams` and the `diagrams` check step |
| The security trilogy: Security Architecture, Secure Software Delivery, Detection and Incident Response | Three new book repositories, on the next book template | Repositories created; indexes under review |
| MediaForge: chapter videos built from the books | MediaForge, on CoreForge and DesignForge | Planned in its own project |
| Spanish editions of the handbooks | HandbookForge, the hub, the books | Proposed |

## Extraction clean-up

Every extraction ends by deleting the original in the forge it left (`PLAT-DEC-002`). A row is
closed only when the copy is gone from `main` and the forge pins the released package instead.

| Original copy | Moved to | Deleted by | State |
| --- | --- | --- | --- |
| DocForge `src/docforge/diagrams/` and its engine tests | DiagramForge `0.1.0` | DocForge PR 53 | Done (2026-12-11) |
| HandbookForge theme: tokens, token schema, fonts, HTML and portal stylesheets, DOCX and Typst references, favicon | DesignForge `0.2.0` | HandbookForge PR 24 | Done (2026-12-11) |
| HandbookForge's generators of DesignForge assets (`generate_reference_docx.py`, `subset_web_fonts.py`) | DesignForge | DesignForge and HandbookForge PRs | Pending |
| HandbookForge web utilities: `llms.txt`, sitemap and head metadata, `site_check.py`, contrast | CoreForge `0.7.0` | HandbookForge PR 25; a forwarder stays until the template and the hub call `coreforge site-check` | Done (2026-12-11; the forwarder goes with that switch) |
| DocForge look and web duplicates: copied fonts, `llms_txt`, `contrast_ratio`, the web look taken from HandbookForge | DesignForge `0.2.0` and CoreForge `0.7.0` | DocForge PR 54 | Done (2026-12-11) |
| DesignForge's own `contrast_ratio` | CoreForge `0.7.0` | DesignForge PR 5 | Done (2026-12-11) |
| Handbook site chrome that DocForge borrowed from HandbookForge | DesignForge `0.3.0` `sitechrome` | HandbookForge PR 26; DocForge PR 55 | Done (2026-12-11) |
| The books' three `scripts/render_diagrams.py` copies | DiagramForge `0.2.0` through HandbookForge `0.30.0` | SA PR 73, SW PR 72, EA PR 56 | Done (2026-12-12) |

This table moved here from CoreForge's `STATUS.md` on 2026-12-11; it is kept here from now on.
