# How this site is built

Every figure, card and table on this site is read from the repositories it describes when the site
is built (`PLAT-DEC-001`); only the explanations are written by hand. The site is rebuilt on every
merge to `main` and every six hours, so a release, a new book or a failing workflow shows here
without a commit in this repository.

## What it reads

| Source | What the site takes from it |
| --- | --- |
| CoreForge's registry (`sdlc/repos.json`) on its `main` (the commit `requirements-site.txt` pins when `main` cannot be read) | The repositories, their kind, layer, site, pins and coverage floor; the products and the library |
| [`platform.toml`](https://github.com/cesarcastrocuba/forge-platform/blob/main/platform.toml) | Each product's one-line role, its chips and layer, the home page's doors |
| The Handbook Hub's catalog (`catalog/catalog.json` on its `main`) | Which books and case sites are published, each book's series, position and edition |
| GitHub's releases and workflow runs | The latest releases, the releases feed and the health light of every repository |
| A shallow clone of every active repository (`scripts/collect_stack.py`) | What each one pins and uses, against the registry's stack |
| [`roadmap.toml`](https://github.com/cesarcastrocuba/forge-platform/blob/main/roadmap.toml) | The roadmap's rows and the conditions that mark each one done (`PLAT-DEC-011`) |

## How the pages are made

1. `make pages` gathers those facts into `build/data.json` (`scripts/build_pages.py`), with the
   roadmap data `roadmap.json` and the releases feed `releases.xml`.
2. `python -m docsite build` writes the Quarto website into `_docsite/`: each Markdown page of this
   repository with its markers filled, the pages generated from the facts (one per forge, the
   worked cases, the repository registry, the licences), and a page at each address the site had
   before, which sends the reader on.
3. `python -m docsite check` fails on a link that names no page, and `quarto render _docsite`
   draws the site with the common template of the forge sites: CoreForge's site helpers and
   DesignForge's look (`PLAT-DEC-013`). DiagramForge draws the diagrams from YAML.

A pull request builds the whole site the same way without publishing it (`PLAT-DEC-010`); after a
merge, the deployed site is checked page by page.

## What it publishes for other sites

- `roadmap.json` (schema `forge-platform.roadmap/1`): the roadmap rows and their state (an open row
  also counts its conditions, `met` of `total`), which the forge sites show on their own Roadmap
  pages with the same board as this site (CoreForge `projectsite.roadmap_board`).
- `releases.xml`: an Atom feed of the latest releases of every repository.
- `llms.txt`: the index of these pages for assistants.
