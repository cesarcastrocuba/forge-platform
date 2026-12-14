# Testing

Every repository of the platform tests itself against one shared strategy (`PLAT-DEC-007`): the
same test types, the same rules for when each type is required, the same static analysis and the
same security tests. What a repository must run depends on its kind in CoreForge's registry
(forge, hub, platform, template, book, cases), so a new repository inherits its obligations when it
is registered.

The strategy is being rolled out in phases (see [Rollout](#rollout)). Rows marked *planned* name
checks that do not run yet.

## Test types by kind of repository

**R** = required, **r** = recommended, **–** = not applicable.

| Type | What it checks | forge | hub | platform | template | book | cases |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Unit | Functions and modules alone, without the network and without files outside `tmp_path` | R | R | r | – | – | – |
| Contract | JSON that another repository reads matches its schema (`coreforge.result/v1`, `coreforge.repos/v1`, build information, design tokens, the catalog) | R | R | r | – | – | – |
| Architecture | Imports follow the layers and the `uses` of the registry (`coreforge arch-check`, *planned*) | R | R | R | – | – | – |
| CLI and integration | Every public command on a fixture, with its exit codes 0, 1 and 2 | R | R | r | – | – | – |
| Golden | A rendered output (SVG, HTML, DOCX) equals its reviewed reference | R if it draws | – | r | – | – | – |
| Input safety | Hostile input: paths that leave the working directory (also when unpacking archives), YAML read with `safe_load`, subprocesses without `shell=True`, huge or malformed files; property-based tests on parsers | R | R | r | – | – | – |
| End-to-end build | The book, site or portal builds from a clean checkout | R | R | R | R | R | R |
| Browser | Playwright at phone and desktop widths, for pages with JavaScript | R if it publishes a site | R | r | – | – | – |
| Accessibility | WCAG 2.2 AA contrast and `coreforge site-check` on the built HTML | R if it publishes a site | R | R | R | R | R |
| Content | Book validators, Markdown lint, links and spelling (content tier) | r | r | R | R | R | R |
| Minimum Python | The test suite passes on the stack's minimum Python (`code / Minimum Python`) | R | R | r | – | – | – |
| Security | Static security analysis, dependency audit and secret scan (see [Security tests](#security-tests)) | R | R | R | R | R | R |

## Rules for every repository

- A bug fix adds the test that would have caught it.
- Unit tests never use the network. Tests that need it carry the `network` marker and tests longer
  than a minute carry `slow`; neither runs in the fast suite.
- Tests are deterministic: dates come from `SOURCE_DATE_EPOCH`, and no test depends on the order of
  the suite or the time of day.
- `make check` is the fast suite (target: under five minutes in CI); `make full` adds builds and
  browser tests. Long runs go to the pull request's checks, not to a local machine.
- A change to a golden reference is stated in the pull request and in `CHANGELOG.md`.
- Tests are marked by type (`unit`, `contract`, `cli`, `golden`, `e2e`, `browser`) so that coverage
  can be reported per type.
- Each repository's `CONTRIBUTING.md` says which types it has and where they live.

## Coverage

Code coverage measures two types well, unit and CLI tests. The other types are measured by what
they exercise, not by lines.

| Type | Measure | Target |
| --- | --- | --- |
| Unit and contract | Line and branch coverage of the package (`pytest-cov`) | A floor per repository that never goes down |
| CLI and integration | Share of public commands with a test of each exit code | 100 % of commands |
| Architecture | Active forges and registry rules checked | 100 % |
| Golden | Diagram types and output formats with a reference | 100 % of types |
| End-to-end build | Kinds of product built on every pull request (book, site, portal, document types) | 100 % of kinds |
| Browser | Page templates tested at phone and desktop widths | Every page template |
| Accessibility | Published HTML pages checked; contrast failures | Every page, no failure |
| Content | Markdown files and links checked | 100 % |

The floor of each forge is its coverage when the floor is introduced, rounded down to a multiple of
five. A pull request that lowers coverage below the floor fails; raising the floor is a deliberate
change in the registry. The floor stops regressions; the test types above give the quality.

Measured on 2026-12-12 and 2026-12-13 (Python 3.14, full suite, lines and branches together;
CoreForge in its own CI, the others locally):

| Repository | Coverage | Floor |
| --- | --- | --- |
| CoreForge | 89.8 % | 85 % |
| DesignForge | 92 % | 90 % |
| DiagramForge | 65 % | 65 % |
| HandbookForge, DocForge, hub | Not measured yet | Set when measured in CI |

## Architecture rules

The [architecture](architecture.md) layers are checked, not only drawn. CoreForge's registry gives
every repository a layer (Base, Look and diagrams, Products, Library and examples) and lists what it
`uses`; `coreforge arch-check` (*planned*) reads both:

1. A repository uses only repositories of its own layer or a lower one, without cycles.
2. A package imports another forge only if its repository `uses` it.
3. No package imports a forge of a higher layer.
4. CoreForge's package imports only the standard library at module level; an optional extra
   (`site`, `evidence`) imports its dependency inside the function that needs it.
5. Rules of one repository stay as its own tests, such as DiagramForge's `host` boundary and
   DocForge's pack boundary, and the command lists them.

Rules that imports cannot show, such as "DesignForge holds no product logic", stay in review.

## Static analysis

The static analysis runs in CoreForge's three baseline tiers and blocks the merge.

| Tool | What it checks | Where |
| --- | --- | --- |
| Ruff | Python lint, with explicit rules | Code tier (forges, hub); helper scripts in the content tier |
| Ruff format | Python formatting | CoreForge; every forge once clean |
| mypy | Types, adopted gradually | CoreForge, DocForge and part of DesignForge; every package once clean |
| CodeQL | Security analysis of the code (GitHub default setup) | Forges and hub |
| actionlint | Syntax, expressions and shell of the workflows | Hygiene tier, every repository |
| zizmor | Security of the GitHub Actions workflows | Hygiene tier, every repository |
| `coreforge stack-check` | Python, Quarto, uv, runner, actions and forge pins equal to the registry's stack | Hygiene tier, every repository |
| typos, editorconfig-checker | Spelling and file format | Hygiene tier, every repository |
| markdownlint, lychee | Documentation and links | Content tier |

One set of Ruff rules for every forge, kept in the registry: `E4,E7,E9,F,B,I,UP` and then `S` (the
Bandit security rules). Until a forge is clean, a new rule runs in report-only mode.

## Security tests

| Type | Running now | Being added |
| --- | --- | --- |
| Static analysis (SAST) | CodeQL on forges and hub | Ruff `S` rules in every forge's code tier |
| Dependencies (SCA) | pip-audit; Dependabot alerts and updates | pip-audit on `uv.lock` where there is one |
| Licenses | `coreforge licenses` | – |
| Secrets | gitleaks on the whole history; GitHub secret scanning and push protection | – |
| CI/CD | zizmor, actionlint, actions pinned by commit, `main` rulesets | OpenSSF Scorecard weekly on every repository |
| Published artifacts | Checksums and `build-info.json` | CycloneDX SBOM and GitHub build provenance attestation on every release |
| Hostile input | Not systematic | The input safety tests above, with Hypothesis on the parsers (diagram YAML, front matter, registry, catalog) |
| Published sites | Contrast and `coreforge site-check` | Security rules in `site-check`: no mixed content, subresource integrity on external scripts, `rel="noopener"` on external links |

Penetration tests do not apply: every site is static, on GitHub Pages, without a server or forms.

## By repository

What each active repository must run, read from CoreForge's registry when the site is built: the
test types of its kind (`testing.kinds`), its layer and its coverage floor, if it has one yet.

<!-- testing -->

## Rollout

| Phase | Work | State |
| --- | --- | --- |
| 1 | This strategy (`PLAT-DEC-007`) | Approved 2026-12-13 |
| 2 | CoreForge: layers, coverage floors and test types in the registry; `coreforge arch-check`; architecture and coverage jobs in the code tier, report-only | In progress |
| 3 | Forges and hub: new CoreForge pin, floors, test markers, missing tests by type, common Ruff rules, mypy, security additions | Planned |
| 4 | Blocking: the new jobs become required checks of the code tier | Planned |
| 5 | This page lists each repository's types, floor and rules from the registry | Done (2026-12-14): types and floor per repository; the local rules follow with `[tool.coreforge.arch]` |
