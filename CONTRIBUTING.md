# Contributing

1. Read [`AGENTS.md`](https://github.com/cesarcastrocuba/forge-platform/blob/main/AGENTS.md).
2. Branch from `main` as `<type>/<topic>` (for example `docs/roadmap-mediaforge`); the pull request
   title is a Conventional Commit.
3. Set up and check:

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r requirements-site.txt ruff
   .venv/bin/pip install --no-deps -r requirements-theme.txt
   make check PYTHON=.venv/bin/python
   make full PYTHON=.venv/bin/python   # builds the site into _site (needs the network)
   ```

4. Update `CHANGELOG.md` and `STATUS.md` when the change is worth recording.

## Where things go

| To change | Edit |
| --- | --- |
| A page | `README.md` or `docs/*.md`; a new page also needs a row in `site.toml` |
| The list of products, books or case sites | CoreForge's `sdlc/repos.json`, then repin `requirements-site.txt` |
| What a product does, in one line | `platform.toml` |
| A decision that spans repositories | `docs/decisions.md` (`PLAT-DEC`) |

## Repository checks

Pull requests run `ci` (`make check`), `pages` (builds the site without deploying it) and the
CoreForge SDLC baseline: `hygiene` (actionlint, zizmor, gitleaks, typos, editorconfig, conventions)
and `content` (Markdown lint, links, and a preview build whose links are checked), both pinned to a
CoreForge release.
