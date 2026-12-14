"""Write the Forge Platform site's Markdown pages into build/pages (PLAT-DEC-001).

The site's pages are the Markdown files of this repository. What a page shows about the platform
(products, books, versions, layers, figures) is never typed by hand: markers in the pages are filled
here from the sources that own the facts, so the site cannot drift from the repositories it describes.

Sources:

- CoreForge's repository registry (``sdlc/repos.json``) at the commit pinned in
  ``requirements-site.txt``: products, books, case sites, layers, check tiers, releases;
- ``platform.toml``: each product's one-line role, its chips and layer, the three doors;
- the Handbook Hub's catalog (``catalog/catalog.json`` on its ``main``): the series and position
  of each book and its current edition, only to order and label the shelf (downloads and summaries
  stay on the hub);
- the results of ``scripts/collect_stack.py`` (``--stack``): what every repository uses, the
  registry's stack on CoreForge's ``main`` (versions, tools) and the number of differences;
- the pages themselves: ``docs/decisions.md`` for the latest decision, the roadmap's clean-up table
  for its progress.

Markers: ``<!-- doors -->``, ``<!-- figures -->``, ``<!-- shelf -->``, ``<!-- latest -->``,
``<!-- products -->``, ``<!-- library -->``, ``<!-- layers -->``, ``<!-- cleanup-progress -->``,
``<!-- tiers -->``, ``<!-- testing -->``, ``<!-- stack-tiles -->``, ``<!-- tools -->`` and ``<!-- versions -->``. A
fenced ``diagram`` block is drawn by DiagramForge as an SVG data URL in the DesignForge colours
(``assets/diagram-tokens.json`` through ``diagramforge.host``). Text between ``<!-- site:skip -->``
and ``<!-- /site:skip -->`` is for GitHub readers only. Each page's leading title and paragraph
become its hero band; the home page's hero carries the stack of layers.

    python scripts/build_pages.py [--registry repos.json] [--catalog catalog.json] [--stack build/stack.json] [--out build/pages]
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import shutil
import sys
import tomllib
import urllib.request
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from html import escape
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
PAGES = ("README.md", "CONTRIBUTING.md", "SECURITY.md", "STATUS.md", "CHANGELOG.md")
"""Root files that are site pages; every ``docs/*.md`` is one too."""

REGISTRY_URL = "https://raw.githubusercontent.com/cesarcastrocuba/coreforge/{commit}/sdlc/repos.json"
CATALOG_URL = "https://raw.githubusercontent.com/cesarcastrocuba/handbooks-hub/main/catalog/catalog.json"
DIAGRAM_TOKENS = ROOT / "assets" / "diagram-tokens.json"
_PIN = re.compile(r"^coreforge\[site\] @ git\+https://github\.com/cesarcastrocuba/coreforge@([0-9a-f]{40})", re.MULTILINE)
_DIAGRAM = re.compile(r"^```diagram\n(.*?)^```\n", re.DOTALL | re.MULTILINE)
_SKIP = re.compile(r"<!-- site:skip -->.*?<!-- /site:skip -->\n?", re.DOTALL)
_LEAD = re.compile(r"\A# (?P<title>[^\n]+)\n\n(?P<lead>(?:[^\n#<|>`-][^\n]*\n)+)")

PRODUCT_KINDS = ("forge", "hub", "template")
STATUS_LABEL = {"active": "Active", "pending": "In preparation"}
LAYER_ORDER = ("library", "products", "look", "base")
"""Top of the stack first, as the home hero and the Architecture page draw it."""
LAYER_NUMBER = {"base": 1, "look": 2, "products": 3, "library": 4}

ICONS = {
    "coreforge": '<rect x="3" y="14" width="18" height="6" rx="1.5"/><path d="M7 14V9h10v5M10 9V5h4v4"/>',
    "designforge": '<circle cx="13.5" cy="6.5" r="2.5"/><circle cx="6.5" cy="12" r="2.5"/><circle cx="17.5" cy="15.5" r="2.5"/>'
    '<path d="M12 22a10 10 0 1 1 10-10c0 3-2 4-4 4"/>',
    "diagramforge": '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>'
    '<path d="M10 6.5h4a3 3 0 0 1 3 3V14"/>',
    "handbookforge": '<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>',
    "docforge": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
    "mediaforge": '<rect x="2" y="5" width="15" height="14" rx="2"/><path d="m17 10 5-3v10l-5-3"/>',
    "handbooks-hub": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/>',
    "handbooks-template": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/>',
    "book": '<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>',
    "pen": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    "doc": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/>',
}


def icon(name: str) -> str:
    path = ICONS.get(name, ICONS["doc"])
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{path}</svg>'
    )


@dataclass
class Context:
    """Everything the markers are filled from."""

    registry: Mapping[str, Any]
    platform: Mapping[str, Any]
    stack: Sequence[Mapping[str, Any]] | None = None
    catalog: Mapping[str, Any] | None = None
    decisions: str = ""
    pages: dict[str, str] = field(default_factory=dict)

    @property
    def roles(self) -> Mapping[str, str]:
        return self.platform["roles"]

    @property
    def owner(self) -> str:
        return str(self.registry["owner"])

    def repos(self, *kinds: str) -> list[Mapping[str, Any]]:
        return [repo for repo in self.registry["repos"] if not kinds or repo["kind"] in kinds]

    def expected(self) -> Mapping[str, Any]:
        """The stack on CoreForge's main when collected, else the pinned registry's."""

        if self.stack:
            expected = self.stack[0].get("data", {}).get("expected")
            if expected:
                return expected
        return self.registry.get("stack", {})

    def layer(self, repo: Mapping[str, Any]) -> str:
        if repo.get("layer"):
            return str(repo["layer"])
        if repo["kind"] in ("book", "cases", "hub", "template"):
            return "library"
        return str(self.platform.get("layers", {}).get(repo["name"], "products"))

    def layer_title(self, layer: str) -> str:
        for entry in self.registry.get("layers") or []:
            if isinstance(entry, Mapping) and entry.get("id") == layer:
                return str(entry.get("title", layer))
        return str(self.platform.get("layer_titles", {}).get(layer, layer.title()))

    def series(self) -> dict[str, Mapping[str, Any]]:
        """Catalog entries by the book's repository name (from its reading URL)."""

        found: dict[str, Mapping[str, Any]] = {}
        for book in (self.catalog or {}).get("books", []):
            url = str(book.get("reading_url") or "")
            name = url.rstrip("/").rsplit("/", 1)[-1] if url else ""
            if name:
                found[name] = book
        return found


def coreforge_commit(requirements: Path) -> str:
    """The CoreForge commit that ``requirements-site.txt`` pins."""

    match = _PIN.search(requirements.read_text(encoding="utf-8"))
    if not match:
        raise ValueError(f"{requirements}: no pinned coreforge[site] requirement")
    return match.group(1)


def _fetch_json(url: str) -> dict[str, Any]:
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_registry(commit: str) -> dict[str, Any]:
    return _fetch_json(REGISTRY_URL.format(commit=commit))


def _repo_url(owner: str, name: str) -> str:
    return f"https://github.com/{owner}/{name}"


def _pinned(entry: Any) -> str:
    """A registry pin's version: ``{version, sha}`` since CoreForge 0.12.0, a bare string before."""

    return str(entry.get("version", "—")) if isinstance(entry, Mapping) else str(entry)


def _md_inline(text: str) -> str:
    """Backticks in a hand-written role become <code>; everything else is escaped."""

    parts = escape(text).split("`")
    return "".join(f"<code>{part}</code>" if index % 2 else part for index, part in enumerate(parts))


def _a(url: str | None, text: str, cls: str = "") -> str:
    if not url:
        return f"<span>{escape(text)}</span>"
    attr = f' class="{cls}"' if cls else ""
    return f'<a{attr} href="{escape(url, quote=True)}">{escape(text)}</a>'


# ---------------------------------------------------------------------------------------------
# Heroes


def hero(text: str, page: str, ctx: Context) -> str:
    """The page's leading title and paragraph as a dark band; the home page also gets the stack."""

    match = _LEAD.match(text)
    if not match:
        return text
    title, lead = match.group("title"), " ".join(match.group("lead").split())
    lead_html = _md_inline(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", lead).replace("*", ""))
    rest = text[match.end():]
    if page == "README.md":
        forges = ctx.repos("forge")
        pill = f"{len(forges)} forges · {len(ctx.repos())} repositories · 1 registry"
        band = (
            '<section class="fp fp-hero fp-home"><div class="fp-hero-in"><div class="fp-hero-text">'
            f'<span class="fp-pill">{escape(pill)}</span>'
            f"<h1>{escape(title)}</h1><p>{lead_html}</p>"
            '<div class="fp-actions"><a class="fp-btn fp-btn-primary" href="#choose-your-door">Choose your door</a>'
            '<a class="fp-btn fp-btn-ghost" href="docs/architecture.md">See how it fits together</a></div>'
            f"</div>{stack_html(ctx)}</div></section>\n"
        )
    else:
        band = (
            '<section class="fp fp-hero"><div class="fp-hero-in"><div class="fp-hero-text">'
            f'<div class="fp-crumb"><a href="{"../" if page.startswith("docs/") else ""}README.md">Home</a> / {escape(title)}</div>'
            f"<h1>{escape(title)}</h1><p>{lead_html}</p></div></div></section>\n"
        )
    return band + rest


def stack_html(ctx: Context) -> str:
    home = ctx.platform.get("home", {})
    outputs = "".join(f"<span>{escape(item)}</span>" for item in home.get("outputs", []))
    outputs += "".join(f'<span class="soon">{escape(item)} soon</span>' for item in home.get("soon", []))
    layers = []
    for layer in LAYER_ORDER:
        if layer == "library":
            books = ctx.repos("book")
            cases = ctx.repos("cases")
            hub = next((repo for repo in ctx.repos("hub")), None)
            items = []
            if hub:
                items.append(_a(hub.get("site"), hub["title"]))
            items.append(_a("docs/library.md", f"{len(books)} handbooks"))
            items.append(_a("docs/library.md", f"{len(cases)} case sites"))
        else:
            items = []
            for repo in ctx.repos("forge"):
                if ctx.layer(repo) != layer:
                    continue
                released = repo["name"] in ctx.expected().get("forges", {})
                if released:
                    items.append(_a(repo.get("site"), repo["title"]))
                else:
                    items.append(f'<span class="planned">{escape(repo["title"])} · planned</span>')
            if layer == "base":
                items.append('<span class="fp-mono">repos.json</span>')
        layers.append(
            f'<div class="fp-layer fp-layer-{LAYER_NUMBER[layer]}"><div class="fp-layer-name">{escape(ctx.layer_title(layer))}</div>'
            f'<div class="fp-layer-items">{"".join(items)}</div></div>'
        )
    return f'<div class="fp-stack" aria-label="The platform in four layers"><div class="fp-outputs">{outputs}</div>{"".join(layers)}</div>'


# ---------------------------------------------------------------------------------------------
# Home


def doors_html(ctx: Context) -> str:
    cards = []
    for door in ctx.platform.get("doors", []):
        dark = " fp-card-dark" if door.get("dark") else ""
        cards.append(
            f'<a class="fp-card fp-door{dark}" href="{escape(door["url"], quote=True)}">'
            f'<span class="fp-icon">{icon(door.get("icon", "doc"))}</span>'
            f'<span class="fp-door-who">{escape(door["who"])}</span>'
            f'<h3>{escape(door["title"])}</h3><p>{escape(door["text"])}</p>'
            f'<span class="fp-card-foot">{escape(door["link"])} <span aria-hidden="true">→</span></span></a>'
        )
    return f'<div class="fp fp-doors" id="choose-your-door">{"".join(cards)}</div>\n'


def figures_html(ctx: Context) -> str:
    forges = ctx.repos("forge")
    released = sum(1 for repo in forges if repo["name"] in ctx.expected().get("forges", {}))
    books = ctx.repos("book")
    published = sum(1 for repo in books if repo.get("site"))
    cases = ctx.repos("cases")
    cells = [
        (str(len(forges)), f"forges, {released} released"),
        (str(len(books)), f"handbooks: {published} published, {len(books) - published} in preparation"),
        (str(len(cases)), "worked-case sites"),
        (str(len(ctx.repos())), "repositories in one registry"),
    ]
    if ctx.stack:
        drift = sum(len(result.get("problems", [])) for result in ctx.stack)
        cells.append((str(drift), "version differences in this build's stack check"))
    body = "".join(f"<div><b>{escape(value)}</b><span>{escape(label)}</span></div>" for value, label in cells)
    return (
        f'<div class="fp fp-figures">{body}</div>\n'
        '<p class="fp-note">Counted from CoreForge\'s registry and stack check each time the site is built.</p>\n'
    )


def latest_decision(decisions: str) -> tuple[str, str, str] | None:
    """The last ``PLAT-DEC`` row: its id, status and decision text, without the owner preamble."""

    rows = re.findall(r"^\| (PLAT-DEC-\d+) \| ([^|]+) \| ([^|]+) \|", decisions, re.MULTILINE)
    if not rows:
        return None
    ident, status, text = rows[-1]
    text = re.sub(r"^Owner decision [0-9-]+(?:, [^:]+)?: ", "", text.strip())
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    first = re.split(r"(?<=\.) ", text, maxsplit=1)[0]
    return ident, status.strip(), first


def latest_html(ctx: Context) -> str:
    forges = ctx.expected().get("forges", {})
    rows = "".join(
        f'<li><span>{escape(_title(ctx, name))}</span><span class="fp-mono fp-version">{escape(_pinned(entry))}</span></li>'
        for name, entry in sorted(forges.items(), key=lambda item: _title(ctx, item[0]))
    )
    releases = (
        '<div class="fp-card"><div class="fp-card-top"><h3>Current releases</h3>'
        '<a href="docs/versions.md">Versions →</a></div>'
        f'<ul class="fp-list">{rows}</ul></div>'
    )
    decision = latest_decision(ctx.decisions)
    if decision:
        ident, status, text = decision
        decided = (
            '<div class="fp-card fp-decision"><div class="fp-card-top"><h3>Latest platform decision</h3>'
            '<a href="docs/decisions.md">All decisions →</a></div>'
            f'<span class="fp-mono">{escape(ident)} · {escape(status)}</span>'
            f'<p class="fp-big">{_md_inline(text)}</p></div>'
        )
    else:
        decided = ""
    return f'<div class="fp fp-grid fp-grid-wide">{releases}{decided}</div>\n'


def _title(ctx: Context, name: str) -> str:
    for repo in ctx.registry["repos"]:
        if repo["name"] == name:
            return str(repo["title"])
    return name


# ---------------------------------------------------------------------------------------------
# Products


def products_html(ctx: Context) -> str:
    """One card per forge, then the hub and the template, in registry order."""

    forges = ctx.expected().get("forges", {})
    chips = ctx.platform.get("chips", {})
    cards = []
    for repo in ctx.repos(*PRODUCT_KINDS):
        name = repo["name"]
        layer = ctx.layer(repo)
        released = name in forges
        planned = repo["kind"] == "forge" and not released
        version = _pinned(forges[name]) if released else ("no release yet" if planned else "")
        style = " fp-card-planned" if planned else (" fp-card-dark" if layer == "products" else "")
        tag = "Planned" if planned else ctx.layer_title(layer)
        tag_cls = "fp-tag fp-tag-warm" if layer in ("base", "library") or planned else "fp-tag"
        chip_html = "".join(f"<span>{escape(chip)}</span>" for chip in chips.get(name, []))
        links = [_a(repo.get("site"), "Site"), _a(_repo_url(ctx.owner, name), "Repository")]
        if not repo.get("site"):
            links = links[1:]
        cards.append(
            f'<article class="fp-card{style}"><div class="fp-card-top"><span class="fp-icon">{icon(name)}</span>'
            f'<span class="{tag_cls}">{escape(tag)}</span></div>'
            f'<div class="fp-title-row"><h3>{escape(repo["title"])}</h3>'
            f'{f"<span class=fp-version>{escape(version)}</span>" if version else ""}</div>'
            f"<p>{_md_inline(ctx.roles[name])}</p>"
            f'{f"<div class=fp-chips>{chip_html}</div>" if chip_html else ""}'
            f'<div class="fp-card-foot">{"".join(links)}'
            f'<span class="fp-muted">{escape(STATUS_LABEL.get(repo.get("status", "active"), ""))}</span></div></article>'
        )
    return f'<div class="fp fp-grid">{"".join(cards)}</div>\n'


# ---------------------------------------------------------------------------------------------
# Library


def _book_card(ctx: Context, repo: Mapping[str, Any], entry: Mapping[str, Any] | None, companions: Mapping[str, Mapping[str, Any]]) -> str:
    series = (entry or {}).get("series") or {}
    position = int(series.get("position", 0) or 0)
    release = (entry or {}).get("latest_release") or {}
    edition = release.get("version")
    published = bool(repo.get("site")) and repo.get("status", "active") == "active"
    short = str(repo["title"]).replace(" Handbook", "")
    cover_cls = f"fp-cover-{position if 1 <= position <= 3 else (2 if published else 0)}"
    small = f"Edition {edition}" if edition else ("Published" if published else "In preparation")
    tags = [f'<span class="fp-tag">{"Published" if published else "In preparation"}</span>']
    if series:
        tags.append(f'<span class="fp-tag fp-tag-warm">{escape(str(series.get("title")))} · Book {position}</span>')
    links = []
    if repo.get("site"):
        links.append(_a(repo["site"], "Read online"))
    if entry and entry.get("github_edition"):
        links.append(_a(entry["github_edition"], "Read on GitHub"))
    links.append(_a(_repo_url(ctx.owner, repo["name"]), "Repository"))
    companion = companions.get(repo["name"])
    comp_html = ""
    if companion:
        comp_html = (
            f'<div class="fp-companion">{icon("link")}<div><strong>{_a(companion.get("site"), companion["title"])}</strong>'
            '<div class="fp-note">Worked cases built with DocForge</div></div></div>'
        )
    cover = (
        f'<a class="fp-cover {cover_cls}" href="{escape(repo.get("site") or _repo_url(ctx.owner, repo["name"]), quote=True)}">'
        f"<small>{escape(small)}</small><strong>{escape(short)}</strong></a>"
    )
    return (
        f'<article class="fp-card fp-book">{cover}<div class="fp-book-body"><div class="fp-chips">{"".join(tags)}</div>'
        f'<h3>{escape(str(repo["title"]))}</h3><div class="fp-card-foot" style="border:0;padding:0;margin:0">{"".join(links)}</div>'
        f"{comp_html}</div></article>"
    )


def library_html(ctx: Context, limit: int | None = None) -> str:
    """The books grouped by series in reading order, each with its case site; then the rest."""

    catalog = ctx.series()
    companions = {str(repo["companion_of"]): repo for repo in ctx.repos("cases") if repo.get("companion_of")}
    groups: dict[str, list[tuple[int, Mapping[str, Any], Mapping[str, Any] | None]]] = {}
    titles: dict[str, str] = {}
    for repo in ctx.repos("book"):
        entry = catalog.get(repo["name"])
        series = (entry or {}).get("series")
        if series:
            key = str(series.get("id"))
            titles[key] = str(series.get("title"))
            groups.setdefault(key, []).append((int(series.get("position", 99)), repo, entry))
        elif repo.get("status") == "pending":
            titles.setdefault("pending", "In preparation")
            groups.setdefault("pending", []).append((99, repo, entry))
        else:
            titles.setdefault("more", "More handbooks")
            groups.setdefault("more", []).append((99, repo, entry))
    order = [key for key in groups if key not in ("pending", "more")] + [k for k in ("pending", "more") if k in groups]
    parts = []
    for key in order[: limit or None]:
        books = sorted(groups[key], key=lambda item: item[0])
        cards = "".join(_book_card(ctx, repo, entry, companions) for _, repo, entry in books)
        note = " Read top down, in this order." if key not in ("pending", "more") else ""
        parts.append(
            f'<div class="fp"><p class="fp-eyebrow">{escape(titles[key])}</p>'
            f'<p class="fp-note">{len(books)} {"book" if len(books) == 1 else "books"}.{note}</p>'
            f'<div class="fp-shelf">{cards}</div></div>'
        )
    return "\n".join(parts) + "\n"


# ---------------------------------------------------------------------------------------------
# Architecture, roadmap, delivery, versions


def layers_html(ctx: Context) -> str:
    texts = ctx.platform.get("layer_texts", {})
    bands = []
    for layer in LAYER_ORDER:
        members = [repo for repo in ctx.repos("forge", "hub", "template") if ctx.layer(repo) == layer]
        if layer == "library":
            names = [repo["title"] for repo in members] + ["Handbooks", "Case sites"]
        else:
            names = [repo["title"] for repo in members]
        chips = "".join(f"<span>{escape(name)}</span>" for name in names)
        bands.append(
            f'<div class="fp-band fp-layer fp-layer-{LAYER_NUMBER[layer]}"><div class="fp-band-head"><small>Layer {LAYER_NUMBER[layer]}</small>'
            f"<strong>{escape(ctx.layer_title(layer))}</strong></div><p>{_md_inline(texts.get(layer, ''))}</p>"
            f'<div class="fp-layer-items">{chips}</div></div>'
        )
    return f'<div class="fp fp-bands">{"".join(bands)}</div>\n'


def cleanup_progress(roadmap: str) -> str:
    section = roadmap.split("## Extraction clean-up", 1)[-1]
    rows = [line for line in section.splitlines() if line.startswith("| ") and not line.startswith("| ---")][1:]
    done = sum(1 for row in rows if row.rstrip(" |").split("|")[-1].strip().startswith("Done"))
    total = len(rows)
    percent = round(100 * done / total) if total else 0
    return (
        f'<div class="fp fp-progress"><b>{done}</b><div><strong>of {total} copies deleted</strong>'
        '<div class="fp-note">Counted from the table below when the site is built.</div></div>'
        f'<div class="fp-bar" role="img" aria-label="{percent}% done"><i style="width:{percent}%"></i></div></div>\n'
    )


TIER_TEXT = {
    "hygiene": "Every repository: conventions, workflow lint and security, secrets, spelling, the stack.",
    "content": "Books, sites and documentation: Markdown lint, links and a preview build.",
    "code": "Forges and the hub: Ruff, gradual types, the minimum Python, dependency audit and CodeQL.",
}


def tiers_html(ctx: Context) -> str:
    kinds = ctx.registry.get("kinds", {})
    cards = []
    for tier, jobs in ctx.registry.get("tiers", {}).items():
        users = [repo for repo in ctx.repos() if tier in (repo.get("tiers") or kinds.get(repo["kind"], {}).get("tiers", []))]
        items = "".join(f"<li>{escape(job.split(' / ', 1)[-1])}</li>" for job in jobs)
        cards.append(
            f'<div class="fp-card fp-tier fp-tier-{escape(tier)}"><span class="fp-mono" style="font-size:.78rem;color:#CFE6E3">'
            f"reusable-{escape(tier)}.yml</span><h3>{escape(tier.title())} tier</h3>"
            f"<p>{escape(TIER_TEXT.get(tier, ''))} {len(users)} repositories.</p><ul>{items}</ul></div>"
        )
    return f'<div class="fp fp-grid">{"".join(cards)}</div>\n'


def testing_table(ctx: Context) -> str:
    """Each active repository's test types and coverage floor, from the registry (PLAT-DEC-007)."""

    testing = ctx.registry.get("testing") or {}
    types = testing.get("types") or {}
    kinds = testing.get("kinds") or {}
    if not types:
        return "> [!NOTE]\n> The registry this build read has no test types yet (`testing`, CoreForge 0.17.0).\n"
    lines = [
        "| Repository | Kind | Layer | Coverage floor | Required | Recommended or conditional |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for repo in ctx.repos():
        if repo.get("status", "active") != "active":
            continue
        levels = kinds.get(repo["kind"], {})
        required = [types[name]["title"] for name, level in levels.items() if level == "required" and name in types]
        other = [
            f"{types[name]['title']} ({level})"
            for name, level in levels.items()
            if level != "required" and name in types
        ]
        floor = (repo.get("coverage") or {}).get("floor")
        lines.append(
            f"| {repo['name']} | {repo['kind']} | {ctx.layer_title(ctx.layer(repo))} "
            f"| {f'{floor} %' if floor is not None else '—'} | {', '.join(required) or '—'} | {', '.join(other) or '—'} |"
        )
    return "\n".join(lines) + "\n"


def stack_tiles(ctx: Context) -> str:
    stack = ctx.expected()
    python = stack.get("python", {})
    tiles = [
        ("Python", python.get("ci", "—"), f"minimum {python.get('minimum', '—')}"),
        ("Quarto", stack.get("quarto", "—"), "books and portal"),
        ("uv", stack.get("uv", "—"), "installs"),
        ("Runner", stack.get("runner", "—"), "every workflow"),
    ]
    body = "".join(
        f'<div class="fp-tile"><span>{escape(name)}</span><b>{escape(str(value))}</b><span>{escape(note)}</span></div>'
        for name, value, note in tiles
    )
    return f'<div class="fp fp-tiles">{body}</div>\n'


def tools_table(ctx: Context) -> str:
    tools = ctx.expected().get("tools") or {}
    if not tools:
        return "> [!NOTE]\n> The registry this build read lists no tools yet (`stack.tools`, CoreForge 0.17.0).\n"
    rows = ["| Tool | Version |", "| --- | --- |"] + [f"| `{name}` | {version} |" for name, version in sorted(tools.items())]
    return "\n".join(rows) + "\n"


def _versions(values: Sequence[str]) -> str:
    return ", ".join(values) if values else "—"


def _forges(found: Mapping[str, Sequence[str]]) -> str:
    return "; ".join(f"{name} {_versions(versions)}" for name, versions in sorted(found.items())) or "—"


def versions_tables(results: Sequence[Mapping[str, Any]] | None, registry: Mapping[str, Any]) -> str:
    """The forge releases and actions of the registry's stack, then what each repository uses."""

    if not results:
        return "> [!NOTE]\n> The versions were not collected for this build (`scripts/collect_stack.py`).\n"
    stack = results[0].get("data", {}).get("expected") or registry.get("stack", {})
    lines = ["| Release | Version |", "| --- | --- |"]
    lines += [f"| {name} | {_pinned(entry)} |" for name, entry in sorted(stack.get("forges", {}).items())]
    lines += [f"| `{name}` | {_pinned(entry)} |" for name, entry in sorted(stack.get("actions", {}).items())]
    lines += [
        "",
        "| Repository | Package Python | CI Python | Quarto | uv | Runner | Forges | Actions | Matches |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    differences = []
    for result in results:
        data = result.get("data", {})
        found = data.get("found", {})
        name = data.get("repo", "?")
        problems = result.get("problems", [])
        matches = "✓ Yes" if result.get("ok", not problems) else f"[{len(problems)} differences](#{name})"
        lines.append(
            f"| {name} | {found.get('requires_python') or '—'} | {_versions(found.get('python', []))} "
            f"| {_versions(found.get('quarto', []))} | {_versions(found.get('uv', []))} "
            f"| {_versions(found.get('runners', []))} | {_forges(found.get('forges', {}))} "
            f"| {len(found.get('actions', {}))} | {matches} |"
        )
        if problems:
            differences.append(f"### {name}\n")
            for problem in problems:
                where = f" (`{problem['file']}`)" if problem.get("file") else ""
                differences.append(f"- {problem.get('message', problem.get('code', ''))}{where}")
            differences.append("")
    text = "\n".join(lines) + "\n"
    if differences:
        text += "\n## Differences\n\n" + "\n".join(differences)
    return text


# ---------------------------------------------------------------------------------------------
# Diagrams


def _brand_host() -> Any:
    from diagramforge.host import default_host

    base = default_host()
    if not DIAGRAM_TOKENS.is_file():
        return base
    return replace(base, current_tokens=lambda: base.load_tokens(DIAGRAM_TOKENS))


def draw(source: str) -> str:
    """One DiagramForge YAML diagram as an ``<img>`` with an SVG data URL, in the site's colours."""

    from diagramforge.host import use_host
    from diagramforge.layout import build_scene
    from diagramforge.model import parse_diagram
    from diagramforge.svg import scene_to_svg

    with use_host(_brand_host()):
        diagram = parse_diagram(source)
        svg = scene_to_svg(build_scene(diagram))
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    alt = getattr(diagram, "alt", None) or getattr(diagram, "title", None) or "Diagram"
    narrow = " fp-figure-narrow" if re.search(r"^view: dsm$", source, re.MULTILINE) else ""
    return (
        f'<figure class="fp-figure{narrow} platform-diagram"><img src="data:image/svg+xml;base64,{data}" '
        f'alt="{escape(str(alt), quote=True)}"><figcaption><b>DiagramForge</b>Drawn from YAML when the site is built'
        "</figcaption></figure>\n"
    )


# ---------------------------------------------------------------------------------------------
# Pages


def render(text: str, ctx: Context, page: str = "") -> str:
    text = _SKIP.sub("", text)
    markers = {
        "<!-- doors -->": lambda: doors_html(ctx),
        "<!-- figures -->": lambda: figures_html(ctx),
        "<!-- shelf -->": lambda: library_html(ctx, limit=1),
        "<!-- latest -->": lambda: latest_html(ctx),
        "<!-- products -->": lambda: products_html(ctx),
        "<!-- library -->": lambda: library_html(ctx),
        "<!-- layers -->": lambda: layers_html(ctx),
        "<!-- cleanup-progress -->": lambda: cleanup_progress(text),
        "<!-- tiers -->": lambda: tiers_html(ctx),
        "<!-- testing -->": lambda: testing_table(ctx),
        "<!-- stack-tiles -->": lambda: stack_tiles(ctx),
        "<!-- tools -->": lambda: tools_table(ctx),
        "<!-- versions -->": lambda: versions_tables(ctx.stack, ctx.registry),
    }
    for marker, make in markers.items():
        if marker in text:
            text = text.replace(marker, make())
    text = _DIAGRAM.sub(lambda match: draw(match.group(1)), text)
    return hero(text, page, ctx)


def check_roles(registry: Mapping[str, Any], roles: Mapping[str, str]) -> list[str]:
    """Every product in the registry has a role, and every role names a product."""

    names = {repo["name"] for repo in registry["repos"] if repo["kind"] in PRODUCT_KINDS}
    problems = [f"platform.toml: no role for {name}" for name in sorted(names - set(roles))]
    problems += [f"platform.toml: {name} is not a product in the registry" for name in sorted(set(roles) - names)]
    return problems


def sources(root: Path) -> list[Path]:
    return [root / name for name in PAGES] + sorted((root / "docs").glob("*.md"))


def build(
    root: Path,
    out: Path,
    registry: Mapping[str, Any],
    stack: Sequence[Mapping[str, Any]] | None = None,
    catalog: Mapping[str, Any] | None = None,
) -> list[Path]:
    platform = tomllib.loads((root / "platform.toml").read_text(encoding="utf-8"))
    problems = check_roles(registry, platform["roles"])
    if problems:
        raise ValueError("\n".join(problems))
    decisions = root / "docs" / "decisions.md"
    ctx = Context(
        registry=registry,
        platform=platform,
        stack=stack,
        catalog=catalog,
        decisions=decisions.read_text(encoding="utf-8") if decisions.is_file() else "",
    )
    if out.exists():
        shutil.rmtree(out)
    written = []
    for source in sources(root):
        relative = source.relative_to(root).as_posix()
        target = out / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(source.read_text(encoding="utf-8"), ctx, relative), encoding="utf-8")
        written.append(target)
    return written


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registry", type=Path, help="a repos.json (default: CoreForge's at the pinned commit)")
    parser.add_argument("--catalog", type=Path, help="a catalog.json (default: the hub's on main; skipped if unreachable)")
    parser.add_argument("--stack", type=Path, help="the results of scripts/collect_stack.py, for the Versions page")
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "pages")
    args = parser.parse_args(argv)
    if args.registry:
        registry = json.loads(args.registry.read_text(encoding="utf-8"))
    else:
        registry = fetch_registry(coreforge_commit(ROOT / "requirements-site.txt"))
    if args.catalog:
        catalog: dict[str, Any] | None = json.loads(args.catalog.read_text(encoding="utf-8"))
    else:
        try:
            catalog = _fetch_json(CATALOG_URL)
        except OSError as exc:  # the shelf then falls back to the registry's order
            print(f"warning: the hub's catalog was not read ({exc})", file=sys.stderr)
            catalog = None
    stack = json.loads(args.stack.read_text(encoding="utf-8")) if args.stack else None
    try:
        written = build(ROOT, args.out, registry, stack, catalog)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"wrote {len(written)} pages into {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
