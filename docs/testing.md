# Testing

Every repository of the platform tests itself against one shared strategy (`PLAT-DEC-007`): the
same test types, the same rules for when each type is required, the same static analysis and the
same security tests. What a repository must run depends on its kind in CoreForge's registry
(forge, hub, platform, template, book, cases), so a new repository inherits its obligations when it
is registered.

The strategy is in force since CoreForge 0.19.0 (2026-12-15, `CF-DEC-013`): the architecture and
coverage checks block a pull request, and the security tests below run (see [Rollout](#rollout)).

<!-- testing-tiles -->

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
- A repository with a site builds it on every pull request exactly as its deployment does, audits
  included, and that check is required (`PLAT-DEC-010`, see
  [Delivery](delivery.md#a-pull-request-builds-what-the-deployment-builds)).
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

Measured from 2026-12-12 to 2026-12-15 (Python 3.14, lines and branches together):

| Repository | Coverage | Floor | Measured |
| --- | --- | --- | --- |
| CoreForge | 89.8 % | 85 % | Its CI |
| DesignForge | 92 % | 90 % | Locally |
| DiagramForge | 65 % | 65 % | Its CI |
| DocForge | 88 % | 85 % | Its CI, full suite with LibreOffice, Poppler and Tesseract (`tests` job) |
| HandbookForge | 79 % | 75 % | Locally, without Quarto (the rendering tests are skipped, as in the code tier) |
| Hub | 99 % | 95 % | Locally (`scripts/`) |
| MediaForge | 92 % | 90 % | Locally |

The code tier's "Coverage" job measures each repository on every pull request and fails below the
floor; DocForge measures in its own `tests` job, where the document tools are installed.

## Architecture rules

The [architecture](architecture.md) layers are checked, not only drawn. CoreForge's registry gives
every repository a layer (Base, Look and diagrams, Products, Library and examples) and lists what it
`uses`; `coreforge arch-check` (the code tier's "Architecture" job) reads both:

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
Bandit security rules). Until a forge is clean, a new rule runs in report-only mode: the `S` rules
run on `src` and `scripts` of every forge and the hub since CoreForge 0.19.0, blocking in CoreForge
and reported elsewhere.

## Security tests

| Type | What runs | Blocks |
| --- | --- | --- |
| Static analysis (SAST) | CodeQL on forges and hub; Ruff `S` rules in every code tier | CodeQL and CoreForge's `S`: yes; `S` elsewhere: reported until clean |
| Dependencies (SCA) | pip-audit; Dependabot alerts and updates | Yes |
| Licenses | `coreforge licenses` | Yes |
| Secrets | gitleaks on the whole history; GitHub secret scanning and push protection | Yes |
| CI/CD | zizmor, actionlint, actions pinned by commit, `main` rulesets; OpenSSF Scorecard weekly on every active repository (CoreForge `scorecard-audit`) | Scorecard reports only |
| Published artifacts | Checksums and `build-info.json`; a CycloneDX SBOM and GitHub build-provenance and SBOM attestations on every forge release (`gh attestation verify FILE --repo OWNER/REPO`) | The release fails without them |
| Hostile input | Input-safety tests with Hypothesis on the parsers (CoreForge first: checksums that leave their folder, non-HTTPS API URLs, release notes, conventions) | Yes |
| Published sites | Contrast and `coreforge site-check`, which also reports mixed content (an HTTPS page loading HTTP resources) | Yes |

Penetration tests do not apply: every site is static, on GitHub Pages, without a server or forms.

## By repository

What each active repository must run, read from CoreForge's registry when the site is built: the
test types of its kind (`testing.kinds`), its layer and its coverage floor, if it has one yet.

<!-- testing -->

## Rollout

| Phase | Work | State |
| --- | --- | --- |
| 1 | This strategy (`PLAT-DEC-007`) | Approved 2026-12-13 |
| 2 | CoreForge: layers, coverage floors and test types in the registry; `coreforge arch-check`; architecture and coverage jobs in the code tier | Done (CoreForge 0.17.0) |
| 3 | Security: Ruff `S`, OpenSSF Scorecard, SBOM and attestations, mixed content, input-safety tests | Done (CoreForge 0.19.0); each forge clears its `S` findings and adds input-safety tests over time |
| 4 | Coverage measured in every forge and the hub, with a floor each | Done (2026-12-15) |
| 5 | Blocking: the architecture and coverage jobs fail a pull request and are required checks of the code tier | Done in the workflows (CoreForge 0.19.0); the required checks apply when the Owner re-runs `repo-settings.sh` |
| 6 | This page lists each repository's types, floor and rules from the registry | Done (2026-12-14) |
| Next | Test markers by type; mypy and the common Ruff rules in every forge | Planned |
