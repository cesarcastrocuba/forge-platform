# Architecture

The platform is built in layers. Each layer is one or more repositories with their own releases;
a repository depends only on the layers below it, and always on a released commit.

```diagram
type: module-dependencies
title: "How the forges depend on each other"
layers: [Library and examples, Products, Look and diagrams, Base]
modules:
  - {id: hub, label: Handbook Hub, layer: Library and examples}
  - {id: books, label: Handbooks, layer: Library and examples}
  - {id: cases, label: Case sites, layer: Library and examples}
  - {id: handbookforge, label: HandbookForge, layer: Products}
  - {id: docforge, label: DocForge, layer: Products}
  - {id: mediaforge, label: MediaForge (planned), layer: Products}
  - {id: designforge, label: DesignForge, layer: Look and diagrams}
  - {id: diagramforge, label: DiagramForge, layer: Look and diagrams}
  - {id: coreforge, label: CoreForge, layer: Base}
dependencies:
  - {from: hub, to: handbookforge}
  - {from: books, to: handbookforge}
  - {from: cases, to: docforge}
  - {from: handbookforge, to: designforge}
  - {from: handbookforge, to: diagramforge}
  - {from: docforge, to: designforge}
  - {from: docforge, to: diagramforge}
  - {from: mediaforge, to: designforge}
  - {from: designforge, to: coreforge}
```

Every repository also runs CoreForge's SDLC baseline, and HandbookForge, DocForge and DesignForge
use the `coreforge` package directly (DiagramForge does not); those lines are left out of the drawing to keep
it readable.

## The layers

| Layer | Repositories | Owns |
| --- | --- | --- |
| Base | CoreForge | The SDLC baseline (reusable workflows, including the Pages workflow, repository settings, rulesets), the repository registry, the forge contract and the `coreforge` package: results and exit codes, `doctor`, build info, checksums and reproducible archives, CI reports, release, pin and stack checks, static-site helpers and the deployed-site check, documentation currency, the docs-site generator and, as the optional `evidence` extra, page screenshots and pixel comparison. |
| Look and diagrams | DesignForge, DiagramForge | DesignForge: themes, tokens, fonts, stylesheets, the Quarto theme staging (`designforge.quarto`), the common header and footer, social cards, Word font embedding and the DOCX and Typst references. DiagramForge: the YAML diagram model, its layout, every output format, the document key palette, the books' Graphviz renderer and its own `diagramforge` command. |
| Products | HandbookForge, DocForge, MediaForge | The product logic: book profiles, cross-references and editions; document types and their checks; video pipelines. |
| Library and examples | Handbook Hub, the handbooks, the case sites, the book template | The content: each book owns its manuscript, each case site its documents, and the hub the catalog of approved releases. |

## Rules that keep the layers apart

- **Pins, not checkouts.** A repository installs another one at a released commit and never imports
  a sibling checkout. Released tags are never moved or deleted (`PLAT-DEC-003`).
- **Product logic stays in its forge.** CoreForge holds only what every forge shares; DesignForge
  holds only the look; a forge's pages, templates and checks stay in the forge.
- **DiagramForge imports no forge.** What it needs from its caller (the look, mainly) comes through
  its host interface, so books, DocForge and MediaForge can all use it.
- **One copy.** When code moves to a shared layer, the original is deleted in the same piece of
  work (`PLAT-DEC-002`); the open moves are on the [Roadmap](roadmap.md).
- **Content is not copied.** Books own their manuscript; the hub lists releases but never copies a
  chapter; this site links to the hub and copies nothing from its catalog.
- **Generated files are not source.** Sites, PDF, Word and PowerPoint files are built from an
  approved commit, checked and published; they are never edited or committed by hand.
- **One look.** Every site draws the same header and footer from DesignForge (`PLAT-DEC-004`).

## One registry

CoreForge's [`sdlc/repos.json`](https://github.com/cesarcastrocuba/coreforge/blob/main/sdlc/repos.json)
lists every repository once: its kind, title, site, required checks and state. The repository
settings script reads it, and this site reads it to build the [Products](products.md) and
[Library](library.md) pages. Adding a repository to the platform means adding one entry there
(`PLAT-DEC-001`).
