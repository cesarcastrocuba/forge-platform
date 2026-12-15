# Delivery

One delivery pipeline for every repository of the platform: the same checks on every pull request,
the same rules on `main`, the same release and the same published-site check. It all comes from
CoreForge's SDLC baseline, which each repository pins at a released commit.

```diagram
type: swimlane
title: "From pull request to published site"
lanes:
  - {id: author, label: Contributor}
  - {id: ci, label: "Checks on every PR"}
  - {id: owner, label: Owner}
  - {id: release, label: "Release and Pages"}
steps:
  - {id: s, lane: author, kind: start}
  - {id: pr, lane: author, kind: task, label: "Opens a pull request"}
  - {id: hyg, lane: ci, kind: task, label: "Hygiene: lint, secrets, stack"}
  - {id: tier, lane: ci, kind: task, label: "Content and code tiers"}
  - {id: green, lane: ci, kind: decision, label: "All green?"}
  - {id: fix, lane: author, kind: task, label: "Fixes findings"}
  - {id: merge, lane: owner, kind: task, label: "Reviews and squash-merges"}
  - {id: rel, lane: release, kind: task, label: "Release check, tag, checksums"}
  - {id: pages, lane: release, kind: task, label: "Deploy site and site-check"}
  - {id: e, lane: release, kind: end}
flows:
  - {from: s, to: pr}
  - {from: pr, to: hyg}
  - {from: hyg, to: tier}
  - {from: tier, to: green}
  - {from: green, to: merge, label: "yes"}
  - {from: green, to: fix, label: "no"}
  - {from: fix, to: hyg}
  - {from: merge, to: rel}
  - {from: rel, to: pages}
  - {from: pages, to: e}
```

<p class="site-eyebrow">Checks on every pull request</p>

## Three tiers of reusable workflows

Every repository runs the hygiene tier; books, sites and documentation add the content tier; the
forges and the hub add the code tier. Which tiers each kind of repository runs, and which jobs are
required before a merge, come from CoreForge's registry.

<!-- tiers -->

<p class="site-eyebrow">Guardrails</p>

## What protects `main` and the releases

<div class="fp-rules" markdown="1">

- **Rulesets, not good intentions.** `main` takes squash merges only, through a pull request whose
  required checks are green; nobody bypasses it, the owner included. The rulesets are files in
  CoreForge (`sdlc/rulesets/`), applied by its repository settings script.
- **Immutable tags.** Release tags cannot be moved or deleted, so a pin to a released commit always
  installs the same code (`PLAT-DEC-003`).
- **Secrets stay out.** Secret scanning with push protection is on in every repository, and the
  hygiene tier runs gitleaks on every pull request.
- **Pinned actions.** Every GitHub action is pinned by commit, at the versions CoreForge's registry
  sets; zizmor and actionlint check the workflows, and Dependabot proposes updates.
- **Code scanning.** CodeQL runs on the forges and the hub; the code tier adds a dependency audit
  and a licence check.
- **The same versions everywhere.** The stack check compares each repository with the registry on
  every pull request, and a daily audit runs it against every `main` (see [Versions](versions.md)).

</div>

<p class="site-eyebrow">Release and publish</p>

## From a merge to a published site

A release is cut from a commit that is already on `main` and green: the release workflow checks the
version and the changelog, builds the archives reproducibly, writes their checksums and the build
information, and tags the commit. Each site is built by CoreForge's Pages workflow and checked once
deployed (`coreforge site-check`): pages answer, links resolve, metadata and contrast hold.

This site follows the same path, and it is also rebuilt every six hours so its figures, versions and
library stay current without a commit.
