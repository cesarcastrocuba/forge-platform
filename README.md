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

An author writes chapters, documents and video scripts in Markdown and diagrams in YAML.
HandbookForge builds books, DocForge documents and MediaForge videos, all with the DesignForge look
and DiagramForge figures; CoreForge checks every repository the same way and releases the result:
the reading site, PDF, Word, EPUB and PowerPoint files, a Markdown edition, videos and podcasts.
AssistForge, the AI engine in preparation, will help draft and review the sources. DocForge also
works the other way: it turns existing PDF, Word and PowerPoint files into Markdown, with OCR for
scanned pages.

```diagram
type: dataflow
title: "Write once, publish everywhere, with every forge"
elements:
  - {id: author, kind: external, label: Author, at: [2, 0]}
  - {id: assist, kind: store, label: "D4 AssistForge, AI engine (planned)", at: [0, 1]}
  - {id: md, kind: store, label: "D1 Markdown and YAML sources", at: [2, 1]}
  - {id: look, kind: store, label: "D2 DesignForge look", at: [0, 2]}
  - {id: books, kind: process, label: "1a. HandbookForge", at: [1, 2]}
  - {id: docs, kind: process, label: "1b. DocForge", at: [2, 2]}
  - {id: media, kind: process, label: "1c. MediaForge", at: [3, 2]}
  - {id: figs, kind: store, label: "D3 DiagramForge figures", at: [4, 2]}
  - {id: check, kind: process, label: "2. CoreForge checks", at: [2, 3]}
  - {id: reader, kind: external, label: Reader, at: [2, 4]}
boundaries:
  - {id: repo, label: "One repository per book, case site or video set", contains: [assist, md, look, books, docs, media, figs, check]}
relations:
  - {from: author, to: md, label: writes}
  - {from: assist, to: md, label: "drafts and reviews"}
  - {from: md, to: books, label: chapters}
  - {from: md, to: docs, label: documents}
  - {from: md, to: media, label: scripts}
  - {from: look, to: books, label: "look of every forge"}
  - {from: figs, to: media, label: "figures for every forge"}
  - {from: books, to: check, label: "site, PDF, Word, EPUB"}
  - {from: docs, to: check, label: "Word, PDF, PPTX"}
  - {from: media, to: check, label: "MP4, MP3"}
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
