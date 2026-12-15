# Documentation

Every repository's documentation is checked like its code (`PLAT-DEC-008`). The rule is simple:
**every version, command or link that a document repeats has an owner, and CI compares the
document with it.** Nobody has to remember to "update the docs of the platform, the products and
the sites" after a change: the pull request that makes a document stale says so, and a daily
audit catches what goes stale because of a release somewhere else.

The checks live in CoreForge (`CF-DEC-012`) and run in every repository through the common tier
of the SDLC baseline. They are being rolled out in phases (see [Rollout](#rollout)).

<p class="site-eyebrow">How it works</p>

## Every fact has an owner

```diagram
type: dataflow
title: "Documentation checked against its owners"
elements:
  - {id: author, kind: external, label: Author, at: [1, 0]}
  - {id: docs, kind: store, label: "D1 README, STATUS, guides", at: [1, 1]}
  - {id: check, kind: process, label: "1. Documentation job", at: [1, 2]}
  - {id: audit, kind: process, label: "2. Daily audit", at: [2, 2]}
  - {id: issue, kind: external, label: "Issue per repository", at: [2, 3]}
  - {id: pr, kind: external, label: "Pull request", at: [1, 3]}
  - {id: registry, kind: store, label: "D2 CoreForge registry", at: [0, 1]}
  - {id: cli, kind: store, label: "D3 CLIs and other repositories", at: [0, 2]}
relations:
  - {from: author, to: docs, label: writes}
  - {from: docs, to: check, label: "blocks, versions, commands, links"}
  - {from: registry, to: check, label: versions and links}
  - {from: cli, to: check, label: "--help and paths"}
  - {from: check, to: pr, label: findings}
  - {from: docs, to: audit, label: "every morning"}
  - {from: audit, to: issue, label: "open, update, close"}
```

<p class="site-eyebrow">The checks</p>

## What is checked

| Check | What it compares | Owner of the fact | Command |
| --- | --- | --- | --- |
| Generated blocks | Tables and lists between `<!-- coreforge:NAME:begin -->` and `<!-- coreforge:NAME:end -->` markers: versions, links, test types, technical stack | CoreForge's registry and the repository's pins | `coreforge docs-blocks` |
| Versions in prose | A version or phrase written in a sentence, as each repository's `doc-currency.toml` declares | The file that declares the version | `coreforge doc-currency` |
| Commands | Each command of a platform CLI in a shell code block: its subcommands and options | The installed CLI's `--help` | `coreforge doc-commands` |
| Links between repositories | Links to a file or folder of another repository of the platform on `main` | The linked repository | `coreforge doc-links` |
| Code without documentation | A pull request that changes code and no document must say why | The author of the pull request | `coreforge docs-touched` |

`coreforge docs-check` runs the first four together; the common tier's **Documentation** job runs
it on every push and pull request, and `docs-touched` on every pull request. History files (the
change log and the decision register) are never checked: they record what was true then.

## Generated blocks

A block is written by `coreforge docs-blocks --write` and must not be edited by hand. Any Markdown
file may carry one; the markers must start a line.

| Block | Holds | Typical place |
| --- | --- | --- |
| `versions` | This product's version and every forge release it pins | `README.md`, `STATUS.md` |
| `links` | Site, repository, this platform, the products it depends on, its decisions | `README.md` |
| `testing` | Layer, coverage floor and the test types its kind requires ([Testing](testing.md)) | `CONTRIBUTING.md` |
| `stack` | Python, Quarto, uv, runner and forge releases ([Versions](versions.md)) | `CONTRIBUTING.md` (written by `coreforge stack-docs`) |

When the registry changes (a new release, a new site, a new test type), the next pull request of
each repository fails on its stale blocks, and the daily audit lists them until it is fixed.

## Pull requests

Every repository's pull request template has a **Documentation** section with one line:

```text
Docs: updated (README.md, docs/guide.md)
Docs: not needed because the change only renames a private helper
```

When a pull request changes code (sources, scripts, workflows, `pyproject.toml`, lock or
requirements files) and no documentation, the Documentation job asks for the second form. Tests,
documents and Dependabot pull requests are exempt.

<p class="site-eyebrow">Every morning</p>

## Daily audit

Every morning CoreForge's `docs-audit` workflow clones every active repository and runs the
blocks, versions and link checks against CoreForge's `main`. Each repository with findings gets
one open issue in CoreForge, titled `docs-audit: <repository>` and labelled `docs-audit`, with the
file, line and fix of each finding. The issue is updated every day and closed when the
repository is clean. Commands are checked in each repository's own pull requests, where its CLIs
are installed.

## Fixing a finding

| Finding | Fix |
| --- | --- |
| `docs-block-stale` | Run `coreforge docs-blocks --write --repo <name>` and commit the result |
| `doc-currency-version` | Change the sentence to the version its source declares, or make it a generated block |
| `doc-command-unknown`, `doc-command-option` | Correct the command; an example meant to fail carries `coreforge: no-check` |
| `doc-link-missing` | Point the link at the file's new path |
| `docs-not-touched` | Update the documentation, or write `Docs: not needed because <reason>` in the description |
| `docs-currency-missing` | Copy CoreForge's `sdlc/templates/doc-currency.toml` and name the repository's facts |

## Rollout

| Phase | What | State |
| --- | --- | --- |
| 1 | `PLAT-DEC-008` and this page | Done |
| 2 | CoreForge: the commands, the Documentation job (report-only), the pull request template and the daily audit | In review (CoreForge pull request 51) |
| 3 | CoreForge release, then one pull request per repository: `doc-currency.toml`, generated blocks, pull request template | Next, with the testing strategy's repin |
| 4 | One week later: `docs-enforce: true` and the Documentation job required in every `main` ruleset | After phase 3 |
