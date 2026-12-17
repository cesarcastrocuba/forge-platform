# Frequently asked questions

Short answers about the platform, with the page that has the long one.

## Using the platform

### Where do I read the handbooks?

In the [Handbook Hub](https://cesarcastrocuba.github.io/handbooks-hub/), which lists every published
edition with its downloads. The [Library](library.md) here shows the series in reading order and
each book's case site.

### Which forge do I need?

To write a book, HandbookForge (through the template); to write documents, decks or CVs, DocForge;
to draw diagrams on their own, DiagramForge. CoreForge and DesignForge come with them. See
[Get started](get-started.md).

### Can I use DocForge without the books?

Yes. DocForge stands on its own: it needs CoreForge, DesignForge and DiagramForge, which it installs
at pinned releases, and nothing from HandbookForge.

### Does it work with plain Markdown?

Everything starts as Markdown: book chapters (Quarto), DocForge drafts and the documentation of every
repository. DocForge also converts PDF, Word and PowerPoint files into Markdown, with OCR for scanned
pages.

### How do I study a book?

Each edition's reading site has a study page per chapter: a mind map linked to the sections, an
infographic, flashcards and a quiz, all taken from the book's own words when the edition is built,
with no AI. DocForge's `learning` pack turns the same study data into printable cards, quizzes,
study guides and a one-page infographic poster.

### Is the content free to reuse?

Content is CC BY-SA 4.0 and code is MIT, unless a repository says otherwise. Keep the attribution.

## How it is built

### How current is this site?

It is rebuilt on every change and every six hours, and every figure, version, release and light is
read at that moment from the registry, the catalog and GitHub. See [Status](../STATUS.md).

### Why does every repository pin commits instead of branches?

So a build is the same tomorrow as today: a pin names one released commit, released tags are never
moved, and a new release reaches a repository only through a reviewed repin. See
[Delivery](delivery.md).

### How is quality checked?

Every repository runs the same check tiers from CoreForge: hygiene, content and code, with tests by
type, an architecture check and a coverage floor. See [Delivery](delivery.md) and
[Testing](testing.md).

### How do the docs stay current?

Versions, links and tables are generated blocks, commands and cross-repository links are checked in
CI, and a daily audit opens an issue for any repository that drifts. See
[Documentation](documentation.md).

### What does a red light on Status mean?

The last run of one of that repository's workflows on `main` failed. The tile links to its Actions
page; the light turns green when the next run passes.

## Taking part

### How do I report a problem?

Open an issue in the repository concerned; for a vulnerability use its **Security** tab, never a
public issue. See [Security](../SECURITY.md).

### How do I contribute?

Read [Contributing](../CONTRIBUTING.md): a short-lived branch, a Conventional Commit title,
`make check`, and the Owner merges.

### How is a decision made?

The Owner approves each decision; one that concerns several repositories is recorded as a `PLAT-DEC`
on [Decisions](decisions.md), the rest in each repository's own register.
