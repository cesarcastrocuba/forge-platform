# Write technical knowledge once, publish it everywhere

The Forge Platform is a set of open, independent tools for writing technical knowledge in Markdown
and YAML and publishing it everywhere: handbooks with a reading site, PDF, Word, EPUB and Markdown
editions; documents of every kind, from architecture documents to CVs, slide decks and proposals;
and narrated videos and podcasts. Each tool is a forge with
its own repository, releases and site, and they all share one base, one look and one diagram engine.

<!-- site:skip -->
This repository is the platform's home and builds its site,
<https://cesarcastrocuba.github.io/forge-platform/>. It holds no product code (`PLAT-DEC-001`).

## Start here

| I want to… | Go to |
| --- | --- |
| Read a handbook | The [Handbook Hub](https://cesarcastrocuba.github.io/handbooks-hub/), the library of every published book, or the [Library](docs/library.md) page |
| Write a handbook | [HandbookForge](https://cesarcastrocuba.github.io/handbookforge/): the toolkit, the profile and the book template |
| Write an architecture document, a CV or a slide deck | [DocForge](https://cesarcastrocuba.github.io/docforge/) and its worked [case sites](docs/library.md) |
| Draw an architecture diagram | [DiagramForge](https://cesarcastrocuba.github.io/diagramforge/) |
| Reuse the look of these sites | [DesignForge](https://cesarcastrocuba.github.io/designforge/) |
| Set up a repository the way all of these are run | [CoreForge](https://cesarcastrocuba.github.io/coreforge/) and its SDLC baseline |

The site's pages are this repository's Markdown files, filled with live data when the site is
built (`scripts/build_pages.py`): [Products](docs/products.md), [Architecture](docs/architecture.md),
[Testing](docs/testing.md), [Documentation](docs/documentation.md), [Library](docs/library.md),
[Roadmap](docs/roadmap.md), [Delivery](docs/delivery.md), [Versions](docs/versions.md), [Releases](docs/releases.md) and [Decisions](docs/decisions.md).
<!-- /site:skip -->

<!-- doors -->

<!-- figures -->

<!-- health-strip -->

<p class="site-eyebrow">How it works</p>

## Markdown in, every format out

An author writes chapters and documents in Markdown and diagrams in YAML. A forge builds them with
the DesignForge look and DiagramForge figures, checks the result and publishes the reading site, the
PDF, Word and PowerPoint files and a Markdown edition. DocForge also works the other way: it turns
existing PDF, Word and PowerPoint files into Markdown, with OCR for scanned pages.

```diagram
type: dataflow
title: "Write once, publish everywhere"
elements:
  - {id: author, kind: external, label: Author, at: [1, 0]}
  - {id: md, kind: store, label: "D1 Markdown and YAML sources", at: [1, 1]}
  - {id: build, kind: process, label: "1. Build with a forge", at: [1, 2]}
  - {id: check, kind: process, label: "2. Check and validate", at: [1, 3]}
  - {id: reader, kind: external, label: Reader, at: [1, 4]}
  - {id: look, kind: store, label: "D2 DesignForge look", at: [0, 2]}
  - {id: figs, kind: store, label: "D3 DiagramForge figures", at: [2, 2]}
boundaries:
  - {id: repo, label: "One repository per book or case site", contains: [md, build, check, look, figs]}
relations:
  - {from: author, to: md, label: writes}
  - {from: md, to: build, label: chapters}
  - {from: look, to: build, label: tokens and fonts}
  - {from: figs, to: build, label: SVG figures}
  - {from: build, to: check, label: "site, PDF, Word, PPTX, Markdown"}
  - {from: check, to: reader, label: release}
```

<p class="site-eyebrow">How we build</p>

## One way of working, checked everywhere

Every repository runs the same delivery pipeline, testing strategy, documentation checks and stack,
all from CoreForge's SDLC baseline. The figures below are read from its registry when the site is
built.

<!-- engineering -->

<p class="site-eyebrow">The library</p>

## Read the trilogies in order

The books come in series, and the [Library](docs/library.md) shows each series in its reading
order, with the case site that goes with each book. The order and the current edition come from the
Handbook Hub's catalog; downloads and chapter summaries stay on the hub.

<!-- shelf -->

<p class="site-eyebrow">What changed</p>

## Releases and decisions

<!-- latest -->

## Licensing

The pages of this site are licensed under
[CC BY-SA 4.0](https://github.com/cesarcastrocuba/forge-platform/blob/main/LICENSE); the scripts
that build it under the
[MIT License](https://github.com/cesarcastrocuba/forge-platform/blob/main/LICENSE-CODE). Each forge,
book and site carries its own licence.
