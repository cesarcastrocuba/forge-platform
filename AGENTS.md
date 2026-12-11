# Agent and contributor instructions

These rules apply to every contributor, human or AI, whatever tool or model is used. They describe
**roles, not products**. Status lives only in [`STATUS.md`](STATUS.md); decisions live only in
[`docs/decisions.md`](docs/decisions.md).

## Mission

Maintain the Forge Platform's home: the site that presents every forge, how they fit together, the
books and case sites built with them, the cross-repository roadmap and the decisions that span more
than one repository (`PLAT-DEC`). This repository holds no product code. The repository registry
lives in CoreForge (`sdlc/repos.json`); the catalog of books lives in the hub.

## Roles

| Role | Responsibility |
| --- | --- |
| **Owner** | Approves decisions marked *Owner* and every `PLAT-DEC`. Merges to `main`. |
| **Implementer** | Makes one scoped change in an exclusive write set, runs the checks and records evidence. |
| **Reviewer** | A *different* person or agent. Reviews the exact pull-request HEAD and posts classified findings. |

An implementer must never review or merge their own work.

## Workflow

1. Read `STATUS.md`, `docs/decisions.md` and the pull request or issue that scopes the change.
2. Create a short-lived branch from `main` named `<type>/<topic>`; the pull request title is a
   Conventional Commit.
3. Run `make check` (and `make full` before handoff) and record the commands and results in the
   pull request.
4. The Owner merges (squash only).

## Rules

- Link, never copy: product documentation stays on each forge's site, the catalog in the hub, a
  repository's own decisions in its own register.
- The product and library lists come from CoreForge's registry: to add a repository, register it
  there and give a product its role in `platform.toml`.
- A decision recorded here concerns more than one repository; a decision about one repository goes
  to that repository's register.
- Pin CoreForge, DesignForge and DiagramForge by released commits; never ask for a branch.
- Never invent build results or validation claims. Report the commands actually run.
- No secrets, personal data or unlicensed third-party assets.
- Repository documentation is written in English.
