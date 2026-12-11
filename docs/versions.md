# Versions

The technical stack every repository shares, and what each one uses. CoreForge's registry sets the
exact versions (its `stack` section): Python, Quarto, uv, the runner, each forge release (CoreForge,
DesignForge, DiagramForge, DocForge, HandbookForge) and each GitHub action, by version and commit.
This page is built by reading each active repository's `pyproject.toml`, requirements files and
GitHub workflows with CoreForge's stack check in exact mode, against the registry on CoreForge's
`main`, every time the site is published. A
repository with differences is listed below the table with each one.

<!-- versions -->

The same check runs in each repository's `hygiene` workflow, so a pull request cannot move a version
backwards, and CoreForge's daily `stack-audit` runs the exact check against every `main`. Each
repository's `CONTRIBUTING.md` carries a generated block with its versions (`coreforge stack-docs
--write`), which the hygiene check keeps current.
