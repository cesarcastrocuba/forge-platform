# Get started

Three ways in, five minutes each: write a book with HandbookForge, write a document with DocForge,
or draw a diagram with DiagramForge. Each path links to the product's own guide for the next step.

<!-- paths -->

## Before you start

You need Git and Python 3.14, the version every repository of the platform uses. DocForge runs through
[uv](https://docs.astral.sh/uv/); a book's builds need Quarto, which `make doctor` checks. Nothing
else is shared: each forge installs the others it needs at released commits.

## Write a handbook

A book is its own repository, created from the template; HandbookForge does the checks, the builds
and the releases.

1. On GitHub, open
   [handbooks-template](https://github.com/cesarcastrocuba/handbooks-template) and choose
   **Use this template**. Keep the new repository public.
2. In its **Actions** tab, run **initialize-book** with the title, identifier, author, summary and
   category. It pushes a branch `init/<id>`: open a pull request from it and merge it.
3. Clone it, write chapters under `manuscript/chapters/` and check them:

```bash
git clone https://github.com/<you>/<your-book>.git
cd <your-book>
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
make check    # descriptor, reading order, cross-references; no Quarto needed
```

When it is ready, the **release** workflow builds and publishes the editions, and the hub's
[listing request](https://github.com/cesarcastrocuba/handbooks-hub/issues/new?template=request-listing.yml)
puts it in the library. The whole path is in the template's
[author quickstart](https://github.com/cesarcastrocuba/handbooks-template/blob/main/docs/AUTHOR_QUICKSTART.md).

## Write a document

DocForge turns one Markdown draft into Word and PDF (and decks into PowerPoint), checks it and
publishes an immutable version.

```bash
git clone https://github.com/cesarcastrocuba/docforge.git
cd docforge
uv run docforge doctor                               # what this machine can build
uv run docforge new checkout --type sad              # a solution architecture draft
uv run docforge build workspace/sad/checkout/        # Word and PDF
uv run docforge validate workspace/sad/checkout/     # fails on placeholders and gaps
uv run docforge publish workspace/sad/checkout/      # an immutable v1
```

Already have a PDF, a Word file or slides? `uv run docforge convert notes.pdf -o notes.md` turns it
into Markdown first (`--ocr` reads scanned pages with Tesseract). Every package and document type is
on [DocForge's site](https://cesarcastrocuba.github.io/docforge/).

## Draw a diagram

DiagramForge reads a diagram written as YAML and draws it as SVG, PNG, PDF, draw.io, Mermaid or
native Word and PowerPoint shapes. Install the release the registry pins:

<!-- install:diagramforge[pdf] -->

```bash
diagramforge render payments.yaml --to svg     # or png, pdf, drawio, mermaid
diagramforge check payments.yaml               # exit 1 on an error
diagramforge import flow.mmd                   # Mermaid, D2 or draw.io back to YAML
```

The diagram types come in packs named like DocForge's document packs (`generic`, `architecture`,
`security`); `diagramforge types` lists them, and each pack, with its YAML, is on
[DiagramForge's site](https://cesarcastrocuba.github.io/diagramforge/types.html).

## Build on the platform

- A new forge or site takes its checks from CoreForge's reusable workflows and its look from
  DesignForge; see [Delivery](delivery.md) and [Contributing](../CONTRIBUTING.md).
- Words you meet on this site are in the [Glossary](glossary.md); common questions in the
  [FAQ](faq.md).
