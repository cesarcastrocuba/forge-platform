"""Write the Forge Platform site (a Quarto website) from the repository (``PLAT-DEC-013``).

The site follows the common template of the forge sites (CoreForge ``CF-DEC-017`` and
``CF-DEC-018``, DesignForge ``DF-DEC-014``): five sections in the top bar and the sidebar (Get
started, Products, Library, Engineering, Project), then the Forges menu and Source, the template's
look and page parts. What a page shows about the platform is never typed by hand
(``PLAT-DEC-001``): ``scripts/build_pages.py`` fills the markers of each page from the facts that
``make pages`` gathered into ``build/data.json`` (CoreForge's registry, the hub's catalog, the
releases, the workflows, the stack of every repository and ``roadmap.toml``).

Around the repository's pages the build writes:

- one page per forge (Products), the worked-case sites (Library), the repository registry
  (Engineering), the licences (Project) and "Which forge do I need?" (Get started);
- two pages cut from longer ones: "Before you start" from Get started and "Study products from
  the books" from Products;
- ``roadmap.json`` and the releases feed ``releases.xml`` at the addresses other sites read;
- a page at every address the site had before, which sends the reader to the new page.
"""

from __future__ import annotations

import json
import posixpath
import re
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

from coreforge import quartosite as qs
from coreforge import sitebuild as sb
from coreforge.site import Link as LlmsLink
from coreforge.site import llms_txt, robots_txt
from coreforge.sitebuild import header, page_description, slug

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "_docsite"
DATA = REPO / "build" / "data.json"
EXTRA = REPO / "build" / "extra"
SITE_URL = "https://cesarcastrocuba.github.io/forge-platform/"
OWNER_REPO = "cesarcastrocuba/forge-platform"
REPOSITORY = f"https://github.com/{OWNER_REPO}"
RAW = f"https://raw.githubusercontent.com/{OWNER_REPO}/main/"
THEME = "_theme"
LAYER = "platform.css"
TITLE = "Forge Platform"
DESCRIPTION = (
    "The home of the forges: what CoreForge, DesignForge, DiagramForge, HandbookForge, DocForge and "
    "MediaForge do, how they fit together, and the handbooks and case sites built with them."
)

sys.path.insert(0, str(REPO / "scripts"))
import build_pages as bp

Page = tuple[str, str, str]
"""``(site path, title, icon)``."""

SOURCES: dict[str, str] = {
    "docs/get-started.md": "get-started/index.qmd",
    "docs/faq.md": "get-started/faq.qmd",
    "docs/glossary.md": "get-started/glossary.qmd",
    "docs/products.md": "products/index.qmd",
    "docs/library.md": "library/index.qmd",
    "docs/architecture.md": "engineering/architecture.qmd",
    "docs/delivery.md": "engineering/delivery.qmd",
    "docs/testing.md": "engineering/testing.qmd",
    "docs/documentation.md": "engineering/documentation.qmd",
    "docs/versions.md": "engineering/versions.qmd",
    "STATUS.md": "project/status.qmd",
    "docs/roadmap.md": "project/roadmap.qmd",
    "docs/releases.md": "project/releases.qmd",
    "CHANGELOG.md": "project/changelog.qmd",
    "docs/decisions.md": "project/decisions.qmd",
    "CONTRIBUTING.md": "contributing.qmd",
    "docs/how-this-site-is-built.md": "project/site.qmd",
    "SECURITY.md": "project/security.qmd",
    "README.md": "index.qmd",
}
"""Every repository page and its place on the site."""

TOOLS = (
    "## Tool versions {#tools}\n\nThe tools every repository runs, at the versions of CoreForge's registry "
    "on its `main`:\n\n<!-- tools -->"
)
CUTS: dict[tuple[str, str], tuple[str, str]] = {
    ("docs/get-started.md", "Before you start"): (
        "get-started/before-you-start.qmd",
        TOOLS,
    ),
}
"""Sections that are pages of their own: ``(file, heading) -> (site path, marker added under it)``."""

STUDY_SOURCE = ("docs/products.md", "Study products from the books")
"""The study products are a HandbookForge feature: this section of the Products overview is shown
on HandbookForge's page, under "Study products"."""
STUDY_ANCHOR = "study"

TITLES = {
    "docs/get-started.md": "Overview",
    "docs/products.md": "Overview",
    "docs/library.md": "Books",
    "docs/versions.md": "Stack and versions",
    "docs/faq.md": "FAQ",
}
"""A page's name on the site when it differs from its heading."""

WHICH = "get-started/which-forge.qmd"
CASES = "library/cases.qmd"
REGISTRY = "engineering/registry.qmd"
LICENCES = "project/licences.qmd"


def product_path(name: str) -> str:
    return f"products/{name}.qmd"


# --------------------------------------------------------------------------- facts


def load_context(data: Path = DATA) -> bp.Context:
    """The facts ``make pages`` gathered, as ``build_pages`` reads them."""
    if not Path(data).is_file():
        raise SystemExit(f"{data} is missing: run `make pages` first")
    facts = json.loads(Path(data).read_text(encoding="utf-8"))
    return bp.context(
        REPO,
        facts["registry"],
        facts.get("stack"),
        facts.get("catalog"),
        facts.get("releases"),
        facts.get("health"),
        facts.get("roadmap_facts"),
    )


def forges(ctx: bp.Context) -> list[Mapping[str, Any]]:
    """The forges in the Forges menu's order (DesignForge ``FAMILY``)."""
    return sorted(
        ctx.repos("forge"), key=lambda repo: bp.family_rank(ctx, repo["name"])
    )


# --------------------------------------------------------------------------- links


_HREF = re.compile(r'(href|src)="([^"]+)"')


def place(path: str, anchor: str) -> tuple[str, str] | None:
    """The site page and anchor of a repository file's heading; None when the file is no page."""
    for (source, heading), (target, _) in CUTS.items():
        if source == path and anchor == slug(heading):
            return target, ""
    if (path, anchor) == (STUDY_SOURCE[0], slug(STUDY_SOURCE[1])):
        return product_path("handbookforge"), STUDY_ANCHOR
    if path in SOURCES:
        return SOURCES[path], anchor
    return None


def href_for(href: str, source: str, here: str) -> str:
    """A link written in ``source`` (a repository path) for the page at ``here`` (a site path)."""
    if sb.SCHEME.match(href) or href.startswith(("#", "{", "data:")):
        return href
    path, _, anchor = href.partition("#")
    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(source), path))
    if resolved.startswith(".."):
        return href
    found = place(resolved, anchor)
    if found is None:
        kind = "tree" if (REPO / resolved).is_dir() else "blob"
        return f"{REPOSITORY}/{kind}/main/{resolved}" + (f"#{anchor}" if anchor else "")
    target, anchor = found
    relative = posixpath.relpath(target, posixpath.dirname(here) or ".")
    return re.sub(r"\.q?md$", ".html", relative) + (f"#{anchor}" if anchor else "")


def rewrite(text: str, source: str, here: str) -> str:
    """Rewrite the Markdown links and the ``href``/``src`` of raw HTML for the page at ``here``."""

    def markdown(match: re.Match[str]) -> str:
        return f"[{match.group(1)}]({href_for(match.group(2), source, here)})"

    def html(match: re.Match[str]) -> str:
        return f'{match.group(1)}="{href_for(match.group(2), source, here)}"'

    out, fence = [], ""
    for line in text.splitlines(keepends=True):
        mark = re.match(r"\s*(`{3,}|~{3,})", line)
        if mark:
            fence = "" if fence and line.strip() == fence else (fence or mark.group(1))
            out.append(line)
            continue
        if fence:
            out.append(line)
            continue
        spans = [code.span() for code in sb.CODE_SPAN.finditer(line)]
        line = sb.LINK.sub(
            lambda m, spans=spans: (
                m.group(0) if any(a < m.start() < b for a, b in spans) else markdown(m)
            ),
            line,
        )
        out.append(_HREF.sub(html, line))
    return "".join(out)


def raw_blocks(text: str) -> str:
    """A line of raw HTML that the markers wrote becomes a raw block, so Pandoc leaves it as it
    is; blocks that hold Markdown (``markdown="1"``) stay for Pandoc to read."""
    out, fence = [], ""
    for line in text.splitlines(keepends=True):
        mark = re.match(r"\s*(`{3,}|~{3,})", line)
        if mark:
            fence = "" if fence and line.strip() == fence else (fence or mark.group(1))
        stripped = line.strip()
        if (
            not fence
            and stripped.startswith("<")
            and stripped.endswith(">")
            and len(stripped) > 40
            and 'markdown="1"' not in stripped
            and not stripped.startswith("<!--")
        ):
            out.append(sb.html_block(stripped) + "\n")
        else:
            out.append(line)
    return "".join(out)


# --------------------------------------------------------------------------- page parts


def docs_page(
    title: str, body: str, source: str, *, raw: str, description: str = ""
) -> str:
    """A docs page: the header, the metadata line, the body, the tools."""
    from designforge.quartosite import last_changed, page_meta, page_tools

    meta = page_meta(RAW + source, raw, last_changed(REPO, source))
    tools = page_tools(REPOSITORY, source, title)
    return (
        header(title, description or page_description(body))
        + sb.html_block(meta)
        + "\n"
        + body.strip()
        + "\n\n"
        + sb.html_block(tools)
    )


def generated_page(title: str, description: str, body: str) -> str:
    return header(title, description) + body.strip() + "\n"


def split(text: str) -> tuple[str, str]:
    """A page's ``# title`` and the rest."""
    match = re.match(r"\A#\s+(.+?)\n+", text)
    return (match.group(1).strip(), text[match.end() :]) if match else ("", text)


def sections_of(text: str) -> list[tuple[str, str]]:
    """``(heading, body)`` of each ``##`` section; the text before the first is ``("", intro)``."""
    found: list[tuple[str, list[str]]] = [("", [])]
    fence = ""
    for line in text.splitlines(keepends=True):
        mark = re.match(r"\s*(`{3,}|~{3,})", line)
        if mark:
            fence = "" if fence and line.strip() == fence else (fence or mark.group(1))
        heading = None if fence else re.match(r"## (.+)", line)
        if heading:
            found.append((heading.group(1).strip(), []))
            continue
        found[-1][1].append(line)
    return [(title, "".join(body)) for title, body in found]


def described(target: str, text: str) -> str:
    """An Engineering or Project page opens with a Description heading over its first paragraph."""
    sections_pages = {path for path, _, _ in ENGINEERING} | {
        path for _, pages in PROJECT for path, _, _ in pages
    }
    body = text.lstrip()
    if target not in sections_pages or body.startswith("## "):
        return text
    return "## Description {#description}\n\n" + body


def repository_page(
    ctx: bp.Context, source: str, here: str
) -> tuple[str, dict[str, str]]:
    """A repository page filled from the facts, without the sections cut into pages of their own,
    and those pages."""
    raw = (REPO / source).read_text(encoding="utf-8")
    title, rest = split(raw)
    cut_pages: dict[str, str] = {}
    kept = []
    for heading, body in sections_of(rest):
        if (source, heading) == STUDY_SOURCE:
            continue
        cut = CUTS.get((source, heading))
        if cut is None:
            kept.append((f"## {heading}\n" if heading else "") + body)
            continue
        target, marker = cut
        text = body.strip() + ("\n\n" + marker if marker else "") + "\n"
        filled = raw_blocks(
            rewrite(bp.render(text, ctx, source, home_hero=False), source, target)
        )
        cut_pages[target] = docs_page(heading, filled, source, raw=body)
    text = described(here, "".join(kept))
    filled = raw_blocks(
        rewrite(bp.render(text, ctx, source, home_hero=False), source, here)
    )
    return docs_page(TITLES.get(source, title), filled, source, raw=raw), cut_pages


# --------------------------------------------------------------------------- generated pages


def _site_or_repo(ctx: bp.Context, repo: Mapping[str, Any]) -> str:
    return str(repo.get("site") or f"https://github.com/{ctx.owner}/{repo['name']}")


def _cell(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def which_forge_page(ctx: bp.Context) -> str:
    rows = [
        "| I want to… | Use | Start at |",
        "| --- | --- | --- |",
    ]
    wants = {
        "handbookforge": "Write a handbook and publish its site, PDF and Word editions",
        "docforge": "Write a document: ADR, architecture document, CV, deck, proposal",
        "diagramforge": "Draw architecture diagrams from YAML",
        "mediaforge": "Turn a repository's content into narrated videos",
        "designforge": "Give a site or a document the platform's look",
        "coreforge": "Run the same checks, workflows and releases in a repository",
    }
    for repo in forges(ctx):
        name = repo["name"]
        want = wants.get(name) or re.split(r"(?<=[.:])\s", ctx.roles[name], maxsplit=1)[
            0
        ].rstrip(":.")
        page = "../" + product_path(name).replace(".qmd", ".html")
        rows.append(
            f"| {_cell(want)} | [{_cell(repo['title'])}]({page}) | [{_cell(repo['title'])} site]({_site_or_repo(ctx, repo)}) |"
        )
    hub = next(iter(ctx.repos("hub")), None)
    if hub:
        rows.insert(
            2,
            f"| Read a handbook or download an edition | [{_cell(hub['title'])}]({_site_or_repo(ctx, hub)}) | [The library](../library/index.html) |",
        )
    intro = (
        "Each forge does one job and installs the others it needs at released commits, so you only "
        "pick the one for your task. The roles come from `platform.toml` and the products from "
        "CoreForge's registry when the site is built.\n\n"
    )
    after = (
        "\n\nNot sure yet? The [three paths](index.html) of Get started take five minutes each, and "
        "[Products](../products/index.html) shows what every forge publishes.\n"
    )
    return generated_page(
        "Which forge do I need?",
        "The forge for each job: handbooks, documents, diagrams, videos, the look and the shared checks.",
        intro + "\n".join(rows) + after,
    )


def _release_rows(
    ctx: bp.Context, name: str, limit: int = 5
) -> list[Mapping[str, Any]]:
    releases = (ctx.releases or {}).get(name) or []
    return [
        r
        for r in releases
        if not r.get("draft") and not r.get("prerelease") and r.get("published_at")
    ][:limit]


def study_section(ctx: bp.Context) -> str:
    """The Products overview's study section, as HandbookForge's "Study products" section."""
    source, heading = STUDY_SOURCE
    _, rest = split((REPO / source).read_text(encoding="utf-8"))
    body = dict(sections_of(rest)).get(heading, "").strip()
    text = f"## Study products {{#{STUDY_ANCHOR}}}\n\n{body}\n"
    return rewrite(bp.render(text, ctx, source, home_hero=False), source, product_path("handbookforge"))


def product_page(ctx: bp.Context, repo: Mapping[str, Any]) -> str:
    name = repo["name"]
    title = str(repo["title"])
    role = ctx.roles[name]
    forges_released = ctx.expected().get("forges", {})
    release = forges_released.get(name)
    version = bp._pinned(release) if release else "no release yet"
    repo_url = f"https://github.com/{ctx.owner}/{name}"
    chips = ctx.platform.get("chips", {}).get(name, [])
    floor = (repo.get("coverage") or {}).get("floor")
    state = bp.health_state((ctx.health or {}).get(name)) if ctx.health else "unknown"
    site = repo.get("site")
    glance = [
        ("Layer", ctx.layer_title(ctx.layer(repo))),
        ("Latest release", version),
        ("Workflows on main", bp.HEALTH_LABEL[state]),
        ("Coverage floor", f"{floor} %" if floor is not None else "none"),
        ("Site", bp._a(site, site.replace("https://", "").rstrip("/")) if site else "none yet"),
        ("Repository", bp._a(repo_url, f"{ctx.owner}/{name}")),
    ]
    cells = "".join(
        f'<div><span>{key}</span><b>{value if key in ("Site", "Repository") else bp.escape(str(value))}</b></div>'
        for key, value in glance
    )
    features = ctx.platform.get("features", {}).get(name) or [[chip, ""] for chip in chips]
    parts = [
        "## Description {#description}",
        "",
        role,
        "",
        "## Features {#features}",
        "",
        *[
            f"- **{title}**" + (f": {text}" if text else "")
            + (f" See [Study products](#{STUDY_ANCHOR})." if name == "handbookforge" and title == "Study pages" else "")
            for title, text in features
        ],
        "",
        "## At a glance {#glance}",
        "",
        f'<div class="fp fp-glance">{cells}</div>',
        "",
    ]
    names = {other["name"]: other for other in ctx.repos()}
    uses = [names[n] for n in repo.get("uses") or [] if n in names]
    used_by = [other for other in ctx.repos() if name in (other.get("uses") or [])]
    parts += ["## How it fits {#fits}", ""]
    if uses:
        links = ", ".join(
            f"[{u['title']}]({u['name']}.html)"
            if u["kind"] == "forge"
            else f"[{u['title']}]({_site_or_repo(ctx, u)})"
            for u in uses
        )
        parts.append(f"{title} pins {links}, each at a released commit.\n")
    else:
        parts.append(f"{title} pins no other forge.\n")
    if used_by:
        by_kind: dict[str, list[str]] = {}
        for other in used_by:
            link = (
                f"[{other['title']}]({other['name']}.html)"
                if other["kind"] == "forge"
                else f"[{other['title']}]({_site_or_repo(ctx, other)})"
            )
            by_kind.setdefault(str(other["kind"]), []).append(link)
        parts.append(f"{len(used_by)} repositories of the registry pin {title}:\n")
        plural = {"forge": "Forges", "platform": "Platform", "hub": "Hub", "template": "Template", "book": "Handbooks", "cases": "Case sites"}
        for kind, links in by_kind.items():
            parts.append(f"- **{plural.get(kind, kind.capitalize())} ({len(links)})**: {', '.join(links)}")
        parts.append("")
    if name == "handbookforge":
        parts += [study_section(ctx), ""]
    parts += [
        "## Install {#install}",
        "",
        f"The requirement line at the commit of {title}'s latest release in CoreForge's registry:",
        "",
        bp.install_line(ctx, name),
        "",
    ]
    rows = _release_rows(ctx, name)
    if rows:
        parts += [
            "## Recent releases {#releases}",
            "",
            "| Release | Published | What changed |",
            "| --- | --- | --- |",
            *[
                f"| [{_cell(r.get('tag_name') or r.get('name'))}]({r.get('html_url')}) | {bp._day(str(r['published_at']))} "
                f"| {_cell(r.get('summary') or 'See the release notes')} |"
                for r in rows
            ],
            "",
            (
                f"Every release of the platform is on [Releases](../project/releases.html); {title}'s own "
                f"decisions and changelog are on [its site]({_site_or_repo(ctx, repo)})."
            ),
            "",
        ]
    parts.append(
        "Read from CoreForge's registry, `platform.toml`, GitHub's releases and workflow runs when the "
        "site is built; nothing on this page is typed by hand."
    )
    head, _, rest = role.partition(": ")
    first = re.split(r"(?<=\.)\s", rest or head, maxsplit=1)[0].rstrip(".")
    first = re.sub(r"`([^`]+)`", r"\1", first)
    return generated_page(title, first[:1].upper() + first[1:] + ".", raw_blocks("\n".join(parts)))


def cases_page(ctx: bp.Context) -> str:
    cases = ctx.case_sites()
    body = (
        f"{len(cases)} sites of worked cases, each built with DocForge beside the handbook it practises: "
        "the decisions, documents and diagrams of one realistic case, published like a book. The list "
        "is read from the Handbook Hub's catalog when the site is built.\n\n"
        + bp.case_documents_html(ctx)
        + "\n[Books](index.html) shows each handbook beside its case site, in reading order.\n"
    )
    return generated_page(
        "Worked cases",
        "Every worked-case site beside the handbook it practises, from the hub's catalog.",
        raw_blocks(body),
    )


def registry_page(ctx: bp.Context) -> str:
    repos = ctx.repos()
    kinds: dict[str, list[Mapping[str, Any]]] = {}
    for repo in repos:
        kinds.setdefault(str(repo["kind"]), []).append(repo)
    released = ctx.expected().get("forges", {})
    parts = [
        (
            f"CoreForge's registry (`sdlc/repos.json`) lists {len(repos)} repositories. Every check, version "
            "table and product card on this site reads it, on CoreForge's `main` when the site is built. Its "
            "fields are described on [CoreForge's Registry page]"
            "(https://cesarcastrocuba.github.io/coreforge/reference/registry.html).\n"
        ),
    ]
    for kind, items in kinds.items():
        parts.append(f"## {kind.capitalize()} {{#{kind}}}\n")
        parts.append(
            "| Repository | Layer | Status | Release | Site |\n| --- | --- | --- | --- | --- |"
        )
        for repo in items:
            name = repo["name"]
            title = f"[{_cell(repo['title'])}](https://github.com/{ctx.owner}/{name})"
            version = bp._pinned(released[name]) if name in released else ""
            site = f"[site]({repo['site']})" if repo.get("site") else ""
            status = bp.STATUS_LABEL.get(
                str(repo.get("status", "active")), str(repo.get("status", ""))
            )
            parts.append(
                f"| {title} | {_cell(ctx.layer_title(ctx.layer(repo)))} | {status} | {version} | {site} |"
            )
        parts.append("")
    return generated_page(
        "Repository registry",
        "Every repository of the platform, from CoreForge's registry.",
        described(REGISTRY, "\n".join(parts)),
    )


def licences_page() -> str:
    notice = (
        (REPO / "NOTICE.md").read_text(encoding="utf-8")
        if (REPO / "NOTICE.md").is_file()
        else ""
    )
    _, notice_body = split(notice)
    body = (
        "The pages of this site are licensed under "
        f"[CC BY-SA 4.0]({REPOSITORY}/blob/main/LICENSE) and its code (the page builder, the tests) under "
        f"the [MIT licence]({REPOSITORY}/blob/main/LICENSE-CODE). Each forge, book and case site carries "
        "its own licence; its site says which.\n\n"
        "## Notices {#notices}\n\n" + sb.demote(notice_body.strip()) + "\n\n"
        "## Fonts {#fonts}\n\n"
        "The look comes from DesignForge, with "
        "[Inter](https://github.com/rsms/inter/blob/master/LICENSE.txt) and "
        "[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono/blob/master/OFL.txt) under the SIL Open "
        "Font License.\n"
    )
    return generated_page(
        "Licences",
        "The licences of this site's content and code, and its notices.",
        described(LICENCES, body),
    )


# --------------------------------------------------------------------------- home


def home_page(ctx: bp.Context) -> str:
    from designforge.quartosite import front_matter

    raw = (REPO / "README.md").read_text(encoding="utf-8")
    filled = bp.render(raw, ctx, "README.md")
    filled = re.sub(r"^## Start here\n+", "", filled, flags=re.MULTILINE)
    body = raw_blocks(rewrite(filled, "README.md", "index.qmd"))
    return (
        front_matter(
            TITLE, DESCRIPTION, body_classes="portal-home site-portal platform-home"
        )
        + body
    )


# --------------------------------------------------------------------------- sections and config


def get_started_pages() -> list[Page]:
    return [
        ("get-started/index.qmd", "Overview", "signpost"),
        (WHICH, "Which forge do I need?", "compass"),
        ("get-started/before-you-start.qmd", "Before you start", "list-check"),
        ("get-started/faq.qmd", "FAQ", "question-circle"),
        ("get-started/glossary.qmd", "Glossary", "alphabet"),
    ]


ENGINEERING: list[Page] = [
    ("engineering/architecture.qmd", "Architecture", "diagram-3"),
    ("engineering/delivery.qmd", "Delivery", "gear"),
    ("engineering/testing.qmd", "Testing", "shield-check"),
    ("engineering/documentation.qmd", "Documentation", "file-earmark-text"),
    ("engineering/versions.qmd", "Stack and versions", "layers"),
    (REGISTRY, "Repository registry", "table"),
]
PROJECT: list[tuple[str, list[Page]]] = [
    (
        "Status",
        [
            ("project/status.qmd", "Status", "activity"),
            ("project/roadmap.qmd", "Roadmap", "signpost-2"),
        ],
    ),
    (
        "Changes",
        [
            ("project/releases.qmd", "Releases", "tag"),
            ("project/changelog.qmd", "Changelog", "clock-history"),
            ("project/decisions.qmd", "Decisions", "check2-square"),
        ],
    ),
    (
        "Contribute",
        [
            ("contributing.qmd", "Contributing", "people"),
            ("project/site.qmd", "How this site is built", "tools"),
        ],
    ),
    (
        "Policies",
        [
            ("project/security.qmd", "Security", "shield-lock"),
            (LICENCES, "Licences", "file-earmark-ruled"),
        ],
    ),
]


def _links(pages: Sequence[Page]) -> tuple[qs.Link, ...]:
    return tuple(qs.Link(path, text, icon) for path, text, icon in pages)


def product_pages(ctx: bp.Context) -> list[Page]:
    return [
        (product_path(repo["name"]), str(repo["title"]), "box") for repo in forges(ctx)
    ]


def sections(ctx: bp.Context) -> list[qs.Section]:
    return [
        qs.Section(
            "Get started",
            "rocket-takeoff",
            (qs.Group("", _links(get_started_pages())),),
        ),
        qs.Section(
            "Products",
            "box-seam",
            (
                qs.Group(
                    "", (qs.Link("products/index.qmd", "Overview", "grid-3x3-gap"),)
                ),
                qs.Group("Forges", _links(product_pages(ctx))),
            ),
        ),
        qs.Section(
            "Library",
            "collection",
            (
                qs.Group(
                    "",
                    (
                        qs.Link("library/index.qmd", "Books", "book"),
                        qs.Link(CASES, "Worked cases", "briefcase"),
                    ),
                ),
            ),
        ),
        qs.Section("Engineering", "gear", (qs.Group("", _links(ENGINEERING)),)),
        qs.Section(
            "Project",
            "journal-text",
            tuple(qs.Group(title, _links(pages)) for title, pages in PROJECT),
        ),
    ]


def footer() -> str:
    from designforge.sitechrome import family_footer

    fonts = (
        '<a href="https://github.com/rsms/inter/blob/master/LICENSE.txt">Inter OFL</a>, '
        '<a href="https://github.com/JetBrains/JetBrainsMono/blob/master/OFL.txt">JetBrains Mono OFL</a>'
    )
    links = [
        "Content: CC BY-SA 4.0",
        "Code: MIT",
        f"Fonts: {fonts}",
        f'<a href="{REPOSITORY}">Source</a>',
        f'<a href="{REPOSITORY}/issues">Report an issue</a>',
        '<a href="releases.xml">Releases feed</a>',
    ]
    return (
        '<strong class="footer-lead">Forge Platform: the home of the forges.</strong><br>'
        + " · ".join(links)
        + family_footer(SITE_URL)
    )


def site_config(ctx: bp.Context, redirect_paths: Sequence[str]) -> str:
    from designforge.quartosite import theme_format, theme_resources
    from designforge.sitechrome import family_menu, source_item

    html = theme_format(THEME, layer_name=LAYER, header=(FEED_LINK, ZOOM_SCRIPT))
    site = qs.Site(
        title=TITLE,
        url=SITE_URL,
        description=DESCRIPTION,
        repository=REPOSITORY,
        favicon=f"{THEME}/favicon.svg",
        social_image=f"{THEME}/og-image.png",
        footer=footer(),
        post_render=("chrome.py",),
    )
    config = qs.quarto_config(
        site,
        sections(ctx),
        html=html,
        after=[family_menu(), source_item(REPOSITORY)],
        resources=[
            *theme_resources(THEME),
            "robots.txt",
            "llms.txt",
            "roadmap.json",
            "releases.xml",
            *redirect_paths,
        ],
    )
    return qs.to_yaml(config)


ZOOM_SCRIPT = (
    "<script>document.addEventListener('click',function(e){var b=e.target.closest('[data-fp-zoom]');if(!b)return;"
    "var f=b.closest('figure');if(document.fullscreenElement){document.exitFullscreen();}"
    "else if(f&&f.requestFullscreen){f.requestFullscreen();}});"
    "document.addEventListener('click',function(e){var c=e.target.closest('[data-fp-topic]');if(!c)return;"
    "var t=c.getAttribute('data-fp-topic');document.querySelectorAll('[data-fp-topic]').forEach(function(b){"
    "b.setAttribute('aria-pressed',b===c?'true':'false');});document.querySelectorAll('.fp-dec-row').forEach(function(r){"
    "r.hidden=!!t&&r.getAttribute('data-topic')!==t;});});</script>"
)
"""Opens a diagram's figure full screen from its button (``build_pages.ZOOM_BUTTON``; Escape closes
it), and filters the Decisions table by topic (``build_pages.decisions_html``)."""

FEED_LINK = '<link rel="alternate" type="application/atom+xml" title="Forge Platform releases" href="https://cesarcastrocuba.github.io/forge-platform/releases.xml">'


# --------------------------------------------------------------------------- old addresses


def redirects() -> dict[str, str]:
    """A page at each address of the site before the template (``site.toml``)."""
    get_started = {
        slug(h): t.replace(".qmd", ".html")
        for (s, h), (t, _) in CUTS.items()
        if s == "docs/get-started.md"
    }
    products = {
        slug(h): t.replace(".qmd", ".html")
        for (s, h), (t, _) in CUTS.items()
        if s == "docs/products.md"
    }
    study = f"{product_path('handbookforge').replace('.qmd', '.html')}#{STUDY_ANCHOR}"
    products[slug(STUDY_SOURCE[1])] = study
    table: dict[str, tuple[str, Mapping[str, str]]] = {
        "get-started.html": ("get-started/index.html", get_started),
        "faq.html": ("get-started/faq.html", {}),
        "glossary.html": ("get-started/glossary.html", {}),
        "products.html": ("products/index.html", products),
        "products/study-products.html": (study, {}),
        "library.html": ("library/index.html", {}),
        "architecture.html": ("engineering/architecture.html", {}),
        "delivery.html": ("engineering/delivery.html", {}),
        "testing.html": ("engineering/testing.html", {}),
        "documentation.html": ("engineering/documentation.html", {}),
        "versions.html": ("engineering/versions.html", {}),
        "roadmap.html": ("project/roadmap.html", {}),
        "releases.html": ("project/releases.html", {}),
        "decisions.html": ("project/decisions.html", {}),
        "status.html": ("project/status.html", {}),
        "changelog.html": ("project/changelog.html", {}),
        "security.html": ("project/security.html", {}),
    }
    return sb.redirect_pages(SITE_URL, table)


# --------------------------------------------------------------------------- the build

CHROME = sb.chrome_script("docsite.build")
NOT_FOUND = sb.not_found_page(TITLE)


def _has_hero(html: str) -> bool:
    return "portal-home" not in html


def apply_chrome(site: Path) -> int:
    from designforge.quartosite import apply_chrome as chrome

    return int(chrome(Path(site), hero=_has_hero))


def llms(ctx: bp.Context) -> str:
    base = SITE_URL.rstrip("/")

    def link(path: str, text: str) -> LlmsLink:
        return LlmsLink(text, f"{base}/{path.rsplit('.', 1)[0]}.html")

    return llms_txt(
        TITLE,
        DESCRIPTION,
        [
            ("Start", [link(p, t) for p, t, _ in get_started_pages()]),
            (
                "Products",
                [
                    link("products/index.qmd", "Products"),
                    *[link(p, t) for p, t, _ in product_pages(ctx)],
                ],
            ),
            (
                "Library",
                [link("library/index.qmd", "Books"), link(CASES, "Worked cases")],
            ),
            ("Engineering", [link(p, t) for p, t, _ in ENGINEERING]),
            ("Project", [link(p, t) for _, pages in PROJECT for p, t, _ in pages]),
            (
                "Optional",
                [
                    LlmsLink("Source", REPOSITORY),
                    LlmsLink(
                        "Roadmap data (forge-platform.roadmap/1)",
                        f"{base}/roadmap.json",
                    ),
                    LlmsLink("Releases feed", f"{base}/releases.xml"),
                ],
            ),
        ],
    )


def build_site(
    out: Path = OUT, data: Path = DATA, log: Callable[[str], None] = print
) -> dict[str, int]:
    from designforge.design import favicon_svg
    from designforge.quartosite import write_theme

    out = Path(out)
    ctx = load_context(data)
    images = [p for p in (REPO / "assets" / "og-image.png",) if p.is_file()]
    layer = (REPO / "assets" / "platform.css").read_text(encoding="utf-8")
    write_theme(out / THEME, layer=layer, layer_name=LAYER, images=images)
    (out / THEME / "favicon.svg").write_text(favicon_svg(), encoding="utf-8")
    pages: dict[str, str] = {}
    for source, here in SOURCES.items():
        if source == "README.md":
            continue
        page, cut_pages = repository_page(ctx, source, here)
        pages[here] = page
        pages.update(cut_pages)
    pages["index.qmd"] = home_page(ctx)
    pages[WHICH] = which_forge_page(ctx)
    for repo in forges(ctx):
        pages[product_path(repo["name"])] = product_page(ctx, repo)
    pages[CASES] = cases_page(ctx)
    pages[REGISTRY] = registry_page(ctx)
    pages[LICENCES] = licences_page()
    pages["404.qmd"] = NOT_FOUND
    moved = redirects()
    pages.update(moved)
    for name in ("roadmap.json", "releases.xml"):
        if (EXTRA / name).is_file():
            pages[name] = (EXTRA / name).read_text(encoding="utf-8")
    pages["_quarto.yml"] = site_config(ctx, sorted(moved))
    pages["chrome.py"] = CHROME
    pages["robots.txt"] = robots_txt(SITE_URL)
    pages["llms.txt"] = llms(ctx)
    count = sb.write_files(out, pages)
    log(f"Wrote {count} files in {out}")
    return {"pages": count}


def check_site(out: Path = OUT) -> list[str]:
    """Every relative link of the generated pages resolves, and every repository page is on the site."""
    problems = sb.check_links(Path(out))
    for source in bp.sources(REPO):
        relative = source.relative_to(REPO).as_posix()
        if relative not in SOURCES:
            problems.append(
                f"{relative}: on no page of the site (docsite.build.SOURCES)"
            )
    for name in ("roadmap.json", "releases.xml"):
        if not (Path(out) / name).is_file():
            problems.append(f"{name}: missing (run `make pages` with the network)")
    return problems
