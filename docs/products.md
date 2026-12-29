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

Each forge publishes its own releases and keeps its own decision register; see
[Decisions](decisions.md#where-each-repository-keeps-its-decisions). The books and case sites built
with them are on the [Library](library.md) page.

## Study products from the books

Every book edition built with HandbookForge can be studied as well as read. The material is taken
word for word from the book when the edition is built, with no AI, so it always matches the
edition it comes with.

### In the book's own site

| What | What the reader gets |
| --- | --- |
| Study page per chapter | Flashcards, a quiz, a mind map linked to the chapter's sections (full screen, with a bar to walk its branches, zoom, search and download it), a guided tour or infographic of the chapter, and "More to study" in the same book and in the other books. Each chapter links to it ("Study this chapter"). |
| "Study" section of the book | In books with the learning section: an overview, practice by chapter, paths by role (a step list per profile of the introduction, with its own quiz), a final exam and downloads. |
| Final exam and certificates | The exam draws 40 questions at random from the whole book; a path quiz draws 20. Both pass at 70 %. A reader who has read every step of a path and passed its quiz can print a certificate or save it as a PDF. |
| Progress | Quiz answers, read sections and exam results stay in the reader's browser; nothing is sent anywhere. |
| Downloads | Flashcards for Anki and as CSV, the quiz as CSV, the mind map as SVG and the answers to the review questions. |

### In the printed editions

The PDF, Word and EPUB editions carry a practice box per chapter with a QR code to its study page,
and an appendix with the answers to the review questions.

### Built by

| Part | Forge |
| --- | --- |
| Study data of an edition (`handbookforge study --edition <version> -o study.json`) and the study pages | HandbookForge |
| Mind map and infographic | DiagramForge |
| The viewer for cards, quizzes and maps | DesignForge |
| Printable and shareable material from the same study data: flashcards, quiz, study guide, briefing, executive summary, one-page infographic poster ([`learning` pack](https://cesarcastrocuba.github.io/docforge/packs/learning/)) | DocForge |

Each book gets its study pages and EPUB at its next edition built with HandbookForge `0.39.0` or
later; the "Study" section comes with HandbookForge `0.47.0` or later.
