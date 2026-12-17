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
