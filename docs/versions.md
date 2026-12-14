# Versions

The technical stack every repository shares, and what each one uses. CoreForge's registry sets the
exact versions; this page reads every active repository each time the site is published and shows
where one differs.

<!-- stack-tiles -->

## Tools

The linters, test runners and security tools of the SDLC baseline, at the versions CoreForge's
registry sets (its `stack.tools` section). The hygiene check flags a repository that uses another.

<!-- tools -->

## Releases and repositories

The registry's `stack` section also pins each forge release (CoreForge, DesignForge, DiagramForge,
DocForge, HandbookForge) and each GitHub action, by version and commit. The table below is built by
reading each active repository's `pyproject.toml`, requirements files and GitHub workflows with
CoreForge's stack check in exact mode, against the registry on CoreForge's `main`. A repository with
differences is listed below the table with each one.

<!-- versions -->

The same check runs in each repository's `hygiene` workflow, so a pull request cannot move a version
backwards, and CoreForge's daily `stack-audit` runs the exact check against every `main`. Each
repository's `CONTRIBUTING.md` carries a generated block with its versions (`coreforge stack-docs
--write`), which the hygiene check keeps current.
