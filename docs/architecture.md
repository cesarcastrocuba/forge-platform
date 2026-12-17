# Architecture

The platform is built in layers. Each layer is one or more repositories with their own releases;
a repository depends only on the layers below it, and always on a released commit.

```diagram
type: c4-component
title: "Forge Platform"
alt: "Readers find books in the hub; HandbookForge builds the handbooks and DocForge the case sites; both take their look from DesignForge and their figures from DiagramForge; CoreForge and its registry sit underneath."
boundaries:
  - {id: library, label: "Library and examples", contains: [hub, books, cases]}
  - {id: products, label: "Products", contains: [hf, df, mf]}
  - {id: shared, label: "Look and diagrams", contains: [design, diagram]}
  - {id: base, label: "Base", contains: [core, registry]}
elements:
  - {id: reader, kind: person, label: "Reader", description: "Reads books and cases", at: [0, 0]}
  - {id: hub, kind: system, label: "Handbook Hub", description: "Catalog and portal", at: [1, 0]}
  - {id: books, kind: system, label: "Handbooks", description: "Site, PDF and Word", at: [1, 1]}
  - {id: cases, kind: system, label: "Case sites", description: "Worked architecture cases", at: [1, 2]}
  - {id: hf, kind: container, label: "HandbookForge", technology: "Python, Quarto", description: "Toolkit, profile, template", at: [2, 1]}
  - {id: df, kind: container, label: "DocForge", technology: "Python", description: "ADR, SAD, CV, decks", at: [2, 2]}
  - {id: mf, kind: container, label: "MediaForge", technology: "Python", description: "Narrated videos", at: [2, 0]}
  - {id: design, kind: component, label: "DesignForge", technology: "tokens, CSS, fonts", description: "One look everywhere", at: [3, 1]}
  - {id: diagram, kind: component, label: "DiagramForge", technology: "YAML to SVG", description: "Every figure", at: [3, 2]}
  - {id: core, kind: container, label: "CoreForge", technology: "Python stdlib", description: "SDLC, sites, releases", at: [4, 1]}
  - {id: registry, kind: database, label: "Registry", technology: "repos.json", description: "Every repository once", at: [4, 2]}
relations:
  - {from: reader, to: hub, label: "Finds a book"}
  - {from: hub, to: books, label: "Lists releases"}
  - {from: books, to: cases, label: "Links"}
  - {from: hf, to: books, label: "Builds"}
  - {from: df, to: cases, label: "Builds"}
  - {from: mf, to: design, label: "Look", technology: "pin"}
  - {from: hf, to: design, label: "Look", technology: "pin"}
  - {from: df, to: diagram, label: "Figures", technology: "pin"}
  - {from: design, to: core, label: "Site helpers", technology: "pin"}
  - {from: core, to: registry, label: "Reads"}
```

<p class="site-eyebrow">The layers</p>

## Four layers, one direction

<!-- layers -->

The layer of each repository comes from CoreForge's registry. Every repository also runs
CoreForge's SDLC baseline; the drawing above leaves those lines out to keep it readable.

<p class="site-eyebrow">Who pins whom</p>

## Dependencies as a matrix

Each row pins the columns marked in it, always at a released commit. Every mark sits on one side of
the diagonal: nothing lower in the stack depends on anything above it, and there are no cycles.

```diagram
type: module-dependencies
view: dsm
title: "Who pins whom"
modules:
  - {id: hub, label: Handbook Hub}
  - {id: books, label: Handbooks}
  - {id: cases, label: Case sites}
  - {id: hf, label: HandbookForge}
  - {id: df, label: DocForge}
  - {id: mf, label: MediaForge}
  - {id: design, label: DesignForge}
  - {id: diagram, label: DiagramForge}
  - {id: core, label: CoreForge}
dependencies:
  - {from: hub, to: hf}
  - {from: books, to: hf}
  - {from: cases, to: df}
  - {from: hf, to: design}
  - {from: hf, to: diagram}
  - {from: hf, to: core}
  - {from: df, to: design}
  - {from: df, to: diagram}
  - {from: df, to: core}
  - {from: mf, to: design}
  - {from: design, to: core}
```

<p class="site-eyebrow">Rules</p>

## Rules that keep the layers apart

<div class="fp-rules" markdown="1">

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

</div>

## One registry

CoreForge's [`sdlc/repos.json`](https://github.com/cesarcastrocuba/coreforge/blob/main/sdlc/repos.json)
lists every repository once: its kind, title, site, required checks and state. The repository
settings script reads it, and this site reads it to build the [Products](products.md) and
[Library](library.md) pages. Adding a repository to the platform means adding one entry there
(`PLAT-DEC-001`).
