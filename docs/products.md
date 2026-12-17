# Products

Every product of the platform, in the order of CoreForge's repository registry. The cards are built
from that registry and the stack check each time the site is published, so a new forge appears here
as soon as it is registered and a release shows its version the day it is pinned.

<!-- products -->

Each card's one-line role and its chips come from
[`platform.toml`](https://github.com/cesarcastrocuba/forge-platform/blob/main/platform.toml); the
version is the release CoreForge's registry pins today.

## What each product publishes

Markdown is both the way in and one of the ways out: authors write Markdown and YAML, and every
book and document can also be published as Markdown, so it reads well on GitHub and in assistants.

| Product | Writes from | Publishes |
| --- | --- | --- |
| HandbookForge | Quarto Markdown chapters | Reading site, PDF, Word (DOCX), EPUB, Markdown edition for GitHub, `llms.txt`, study data and a study page per chapter |
| DocForge | Markdown drafts with YAML data; PDF, Word and PowerPoint files through `docforge convert` (with `--ocr` for scans) | Word, PDF, PowerPoint, Markdown, a web viewer for decks, flashcards and quizzes, study material (flashcards, quiz, reports, infographic poster), case sites |
| DiagramForge | YAML diagrams | SVG, PDF, PNG, draw.io, Mermaid, PlantUML, native Word and PowerPoint shapes; mind maps and infographics |
| DesignForge | Design tokens | Site themes, the Quarto theme, DOCX and Typst references, social cards, the document viewer |
| CoreForge | The repository registry | Reusable workflows, the docs-site generator, release and stack reports |

## Study products from the books

New in December 2026: every book edition can be studied as well as read, with material taken word
for word from the book itself when the edition is built, with no AI.

| Study product | Where it appears | Built by |
| --- | --- | --- |
| Study page per chapter: mind map linked to the sections, interactive infographic, flashcards, quiz, "More to study" | The book's own site, `study/<chapter>.html`, linked from each chapter ("Study this chapter") | HandbookForge (study data), DiagramForge (mind map, infographic), DesignForge (viewer) |
| EPUB edition | The book's release downloads and the [Library](library.md) | HandbookForge |
| Printable and shareable study material: flashcards, quiz, study guide, briefing, executive summary, one-page infographic poster | Any DocForge project ([`learning` pack](https://cesarcastrocuba.github.io/docforge/packs/learning/)) | DocForge |
| Deck slides, flashcards and quizzes in the browser | A web viewer for those inner parts; books and documents are read on their own web pages | DesignForge (viewer), DocForge |

Each book gets its study pages and EPUB at its next edition built with HandbookForge `0.39.0` or later.

Each forge publishes its own releases and keeps its own decision register; see
[Decisions](decisions.md#where-each-repository-keeps-its-decisions). The books and case sites built
with them are on the [Library](library.md) page.
