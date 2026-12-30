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
  stay on the hub), and which books and case sites are published (``case_sites``, schema 1.4,
  ``HUB-DEC-068``; the registry's case sites are the fallback for an earlier catalog);
- the results of ``scripts/collect_stack.py`` (``--stack``): what every repository uses, the
  registry's stack on CoreForge's ``main`` (versions, tools) and the number of differences;
- ``roadmap.toml``: the roadmap's rows, each with the conditions that mark it done; the state of
  each row is computed from the GitHub releases, the hub catalog, the stack and, for ``file`` and
  ``pr`` conditions, GitHub's API (``PLAT-DEC-011``); a row without a condition fails the build;
- the pages themselves: ``docs/decisions.md`` for the latest decision, the roadmap's clean-up table
  for its progress.

Markers: ``<!-- doors -->``, ``<!-- figures -->``, ``<!-- shelf -->``, ``<!-- latest -->``,
``<!-- products -->``, ``<!-- library -->``, ``<!-- layers -->``, ``<!-- cleanup-progress -->``,
``<!-- tiers -->``, ``<!-- testing -->``, ``<!-- roadmap-board -->``, ``<!-- stack-tiles -->``, ``<!-- tools -->`` and ``<!-- versions -->``. A
fenced ``diagram`` block is drawn by DiagramForge as an SVG data URL in the DesignForge colours
(``assets/diagram-tokens.json`` through ``diagramforge.host``). Text between ``<!-- site:skip -->``
and ``<!-- /site:skip -->`` is for GitHub readers only. Each page's leading title and paragraph
become its hero band; the home page's hero carries the stack of layers.

    python scripts/build_pages.py [--registry repos.json] [--catalog catalog.json] [--stack build/stack.json] [--out build/pages]
"""

from __future__ import annotations

import argparse
import base64
import http.client
import json
import math
import os
import re
import shutil
import sys
import tomllib
import unicodedata
import urllib.error
import urllib.request
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from html import escape
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
PAGES = ("README.md", "CONTRIBUTING.md", "SECURITY.md", "STATUS.md", "CHANGELOG.md")
"""Root files that are site pages; every ``docs/*.md`` is one too."""

REGISTRY_URL = "https://raw.githubusercontent.com/cesarcastrocuba/coreforge/{commit}/sdlc/repos.json"
HUB_URL = "https://cesarcastrocuba.github.io/handbooks-hub/"
CATALOG_URL = "https://raw.githubusercontent.com/cesarcastrocuba/handbooks-hub/main/catalog/catalog.json"
DIAGRAM_TOKENS = ROOT / "assets" / "diagram-tokens.json"
_PIN = re.compile(r"^coreforge\[site\] @ git\+https://github\.com/cesarcastrocuba/coreforge@([0-9a-f]{40})", re.MULTILINE)
_DIAGRAM = re.compile(r"^```diagram\n(.*?)^```\n", re.DOTALL | re.MULTILINE)
_SKIP = re.compile(r"<!-- site:skip -->.*?<!-- /site:skip -->\n?", re.DOTALL)
_LEAD = re.compile(r"\A# (?P<title>[^\n]+)\n\n(?P<lead>(?:(?!```)[^\n#<|>-][^\n]*\n)+)")

NETWORK_ERRORS = (OSError, http.client.HTTPException, ValueError)
"""What a read from GitHub can raise: no network, an HTTP error, a cut-off body, broken JSON."""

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
    """The ``menu`` of each page in ``site.toml``, by its source path under build/pages."""
    releases: Mapping[str, Sequence[Mapping[str, Any]]] | None = None
    """The latest GitHub releases of each repository (``fetch_releases``), newest first."""
    """The path of the site's address (``/forge-platform/``), for files that are not pages."""
    health: Mapping[str, Mapping[str, Any]] | None = None
    """The state of each repository's workflows on its default branch (``fetch_health``)."""
    roadmap: Sequence[Mapping[str, Any]] | None = None
    """The rows of ``roadmap.toml``, each with the conditions that mark it done (PLAT-DEC-011)."""
    roadmap_facts: Mapping[str, Mapping[str, Any]] | None = None
    """What GitHub said about the roadmap's ``file`` and ``pr`` conditions (``fetch_roadmap_facts``)."""
    now: datetime | None = None
    """The build's time, printed under the roadmap board (tests set it)."""

    @property
    def roles(self) -> Mapping[str, str]:
        return self.platform["roles"]

    @property
    def owner(self) -> str:
        return str(self.registry["owner"])

    def repos(self, *kinds: str) -> list[Mapping[str, Any]]:
        return [self._published(repo) for repo in self.registry["repos"] if not kinds or repo["kind"] in kinds]

    def _published(self, repo: Mapping[str, Any]) -> Mapping[str, Any]:
        """A book or case site the hub's catalog lists as published is published here.

        The catalog is the source of truth for releases (link, never copy; hub ``HUB-DEC-068``);
        the registry at the pinned CoreForge commit can still call a book pending after its first
        edition is listed, or name no site for a case site.
        """
        if repo.get("kind") == "cases":
            listed = self._catalog_case_sites().get(str(repo["name"]))
            return {**repo, **listed} if listed else repo
        if repo.get("kind") != "book":
            return repo
        entry = self.series().get(str(repo["name"]))
        if not entry or entry.get("status") != "published" or not entry.get("reading_url"):
            return repo
        return {**repo, "status": "active", "site": repo.get("site") or entry["reading_url"]}

    def books(self) -> list[Mapping[str, Any]]:
        """Every handbook: the hub catalog's books (the source of what is published, HUB-DEC-068),
        then the registry's book repositories the catalog does not list (in preparation, samples)."""

        registered = {str(repo["name"]): repo for repo in self.repos("book")}
        found: list[Mapping[str, Any]] = []
        for name, entry in self.series().items():
            base = registered.pop(name, None) or {"name": name, "kind": "book", "title": str(entry.get("title") or name)}
            found.append(self._published(base))
        return found + list(registered.values())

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

    def case_sites(self) -> list[Mapping[str, Any]]:
        """The worked-case sites: the hub catalog's ``case_sites`` when it lists them, else the registry's.

        A case site the catalog lists is published at its ``site_url`` and accompanies the book
        whose catalog slug it names (``companion_of``, turned into the book's repository name);
        the registry's ``kind: cases`` entries are the fallback for a catalog before schema 1.4.
        """
        listed = self._catalog_case_sites()
        if not listed:
            return self.repos("cases")
        return [{"kind": "cases", **entry} for entry in listed.values()]

    def _catalog_case_sites(self) -> dict[str, dict[str, Any]]:
        books = {str(book.get("slug")): name for name, book in self.series().items()}
        found: dict[str, dict[str, Any]] = {}
        for entry in (self.catalog or {}).get("case_sites", []):
            if entry.get("status") != "published" or not entry.get("site_url"):
                continue
            book = books.get(str(entry.get("companion_of")))
            found[str(entry["slug"])] = {
                "name": str(entry["slug"]),
                "title": str(entry.get("title") or entry["slug"]),
                "status": "active",
                "site": str(entry["site_url"]),
                "version": str((entry.get("latest_release") or {}).get("version") or ""),
                "cases": list(entry.get("cases") or []),
                **({"companion_of": book} if book else {}),
            }
        return found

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


CASES_INDEX = "{repository}/releases/latest/download/cases-index.json"
"""Each case site's list of cases (DocForge ``docforge.cases-index/1``), a file of its latest release."""


def add_case_lists(catalog: dict[str, Any]) -> None:
    """Give each published case site of the catalog the cases of its latest release (``cases``:
    title, summary, address). A site whose list cannot be read keeps none and is drawn without it."""

    for entry in catalog.get("case_sites", []):
        repository = str(entry.get("repository") or "").rstrip("/")
        if entry.get("status") != "published" or not repository:
            continue
        try:
            index = _fetch_json(CASES_INDEX.format(repository=repository))
        except NETWORK_ERRORS as exc:
            print(f"warning: the cases of {entry.get('slug')} were not read ({exc})", file=sys.stderr)
            continue
        site = str(entry.get("site_url") or "").rstrip("/") + "/"
        entry["cases"] = [
            {"title": str(case["title"]), "summary": str(case.get("summary") or ""), "url": _case_url(site, case)}
            for case in index.get("cases", [])
            if case.get("title")
        ]


def _case_url(site: str, case: Mapping[str, Any]) -> str:
    """A case's address under the site the hub's catalog names: the index's own addresses can name
    another site (DocForge 0.15.1 wrote the Solutions Architecture site into six indexes)."""

    url = str(case.get("url") or "")
    path = url.split("/site/", 1)[1] if "/site/" in url else f"{case.get('slug')}/index.html" if case.get("slug") else ""
    return site + "site/" + path if path else site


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
    """The home page's hero: its title and lead with the stack of layers beside them.

    Every other page's leading title and paragraph become the shared hero of CoreForge's docs-site
    generator (``site-hero``, with breadcrumbs), so only the home page draws its own.
    """

    match = _LEAD.match(text)
    if not match or page != "README.md":
        return text
    title, lead = match.group("title"), " ".join(match.group("lead").split())
    lead_html = _md_inline(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", lead).replace("*", ""))
    forges = ctx.repos("forge")
    pill = f"{len(forges)} forges · {len(ctx.repos())} repositories · 1 registry"
    band = (
        '<section class="site-hero site-hero-home"><div class="site-hero-in site-hero-split"><div class="site-hero-text">'
        f'<span class="site-pill">{escape(pill)}</span>'
        f"<h1>{escape(title)}</h1><p>{lead_html}</p>"
        '<p class="site-actions"><a class="site-btn" href="#choose-your-door">Choose your door</a>'
        '<a class="site-btn site-btn-ghost" href="docs/architecture.md">See how it fits together</a></p>'
        f"</div>{map_html(ctx)}</div></section>\n"
    )
    return band + text[match.end():]


def map_html(ctx: Context) -> str:
    """The home hero's map of the platform: the base in the middle, every other forge around it,
    each with a few words on what it makes; the outputs above. Read from the registry, so a new forge
    joins the map without an edit (a forge without a release yet is drawn dashed, as planned)."""

    home = ctx.platform.get("home", {})
    captions = ctx.platform.get("captions", {})
    outputs = "".join(f"<span>{escape(item)}</span>" for item in home.get("outputs", []))
    released = ctx.expected().get("forges", {})
    forges = sorted(ctx.repos("forge"), key=lambda repo: family_rank(ctx, repo["name"]))
    core = [repo for repo in forges if ctx.layer(repo) == "base" and repo["name"] in released]
    around = [repo for repo in forges if repo not in core]
    around.sort(key=lambda repo: repo["name"] not in released)  # planned forges last

    def node(repo: Mapping[str, Any], cls: str, style: str = "") -> str:
        planned = repo["name"] not in released
        caption = captions.get(repo["name"], "")
        if planned:
            caption = f"{caption} · planned" if caption else "planned"
        tag = "a" if repo.get("site") and not planned else "span"
        href = f' href="{escape(str(repo["site"]), quote=True)}"' if tag == "a" else ""
        return (
            f'<{tag} class="fp-node {cls}{" fp-node-planned" if planned else ""}"{href}{style}>'
            f'<strong>{escape(str(repo["title"]))}</strong><small>{escape(caption)}</small></{tag}>'
        )

    nodes = [node(repo, "fp-node-core") for repo in core]
    count = len(around)
    for index, repo in enumerate(around):
        angle = -math.pi / 2 + 2 * math.pi * index / max(count, 1)
        left = 50 + 38 * math.cos(angle)
        top = 50 + 40 * math.sin(angle)
        nodes.append(node(repo, "fp-node-forge", f' style="left:{left:.1f}%;top:{top:.1f}%"'))
    return (
        f'<div class="fp-map-wrap"><div class="fp-outputs">{outputs}</div>'
        f'<div class="fp-map" role="img" aria-label="{escape(_map_label(core, around), quote=True)}">'
        f'<span class="fp-map-ring" aria-hidden="true"></span>{"".join(nodes)}</div></div>'
    )


def _map_label(core: Sequence[Mapping[str, Any]], around: Sequence[Mapping[str, Any]]) -> str:
    middle = " and ".join(str(repo["title"]) for repo in core) or "The base"
    return f"{middle} in the middle, with {', '.join(str(repo['title']) for repo in around)} around it."


# ---------------------------------------------------------------------------------------------
# Home


def doors_html(ctx: Context) -> str:
    cards = []
    for door in ctx.platform.get("doors", []):
        dark = " site-card-dark" if door.get("dark") else ""
        cards.append(
            f'<a class="site-card site-door{dark}" href="{escape(door["url"], quote=True)}">'
            f'<span class="site-icon">{icon(door.get("icon", "doc"))}</span>'
            f'<span class="site-card-who">{escape(door["who"])}</span>'
            f'<h3>{escape(door["title"])}</h3><p>{escape(door["text"])}</p>'
            f'{_examples(door.get("examples", []))}'
            f'<span class="site-card-foot">{escape(door["link"])} <span aria-hidden="true">→</span></span></a>'
        )
    return f'<div class="fp site-doors" id="choose-your-door">{"".join(cards)}</div>\n'


def _examples(items: Sequence[str]) -> str:
    if not items:
        return ""
    return '<span class="site-chips fp-door-chips">' + "".join(f"<span>{escape(item)}</span>" for item in items) + "</span>"


def figures_html(ctx: Context) -> str:
    forges = ctx.repos("forge")
    released = sum(1 for repo in forges if repo["name"] in ctx.expected().get("forges", {}))
    listed = ctx.series()
    series = {str((entry.get("series") or {}).get("id")) for entry in listed.values() if entry.get("series")}
    preparing = sum(1 for repo in ctx.books() if repo.get("status") == "pending")
    published = len(listed) or sum(1 for repo in ctx.books() if repo.get("site"))
    cases = ctx.case_sites()
    label = f"handbooks published in {len(series)} series" if series else "handbooks published"
    if preparing:
        label += f", {preparing} in preparation"
    cells = [
        (str(len(forges)), f"forges, {released} released"),
        (str(published), label),
        (str(len(cases)), "worked-case sites"),
        (str(len(ctx.repos())), "repositories in one registry"),
    ]
    if ctx.stack:
        drift = sum(len(result.get("problems", [])) for result in ctx.stack)
        cells.append((str(drift), "version differences in this build's stack check"))
    body = "".join(f"<div><b>{escape(value)}</b><span>{escape(label)}</span></div>" for value, label in cells)
    return (
        f'<div class="fp fp-figures">{body}</div>\n'
        '<p class="fp-note">Counted from CoreForge\'s registry, the hub\'s catalog and the stack check each time the site is built.</p>\n'
    )


def latest_decision(decisions: str) -> tuple[str, str, str] | None:
    """The last ``PLAT-DEC`` row: its id, status and decision text, without the owner preamble."""

    rows = re.findall(r"^\| (PLAT-DEC-\d+) \| ([^|]+) \| ([^|]+) \|", decisions, re.MULTILINE)
    if not rows:
        return None
    ident, status, text = rows[-1]
    text = re.sub(r"^Owner (?:decision|approval) [0-9-]+(?: of [^(:]*?)?(?: \([^)]*\))?(?:, [^:]+)?: ", "", text.strip())
    text = text[:1].upper() + text[1:]
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    first = re.split(r"(?<=\.) ", text, maxsplit=1)[0]
    return ident, status.strip(), first


def latest_decisions(decisions: str, limit: int = 3) -> list[tuple[str, str, str]]:
    """The newest ``PLAT-DEC`` rows: (id, day, first sentence), newest first."""

    found = []
    for row in _table_rows(decisions.split("## Where each repository", 1)[0]):
        if len(row) < 3 or not row[0].startswith("PLAT-DEC"):
            continue
        found.append((row[0], _decision_day(row[2]), _decision_first(row[2])))
    return list(reversed(found))[:limit]


def _clip(text: str, limit: int) -> str:
    """Cut a sentence at a word before ``limit`` characters, never inside a code span."""

    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rsplit(" ", 1)[0].rstrip(",;:( ")
    if cut.count("`") % 2:
        cut = cut[: cut.rfind("`")].rstrip(",;:( ")
    return cut + "…"


def _decision_day(text: str) -> str:
    match = re.search(r"(\d{4}-\d{2}-\d{2})", text)
    return match.group(1) if match else ""


def _decision_first(text: str) -> str:
    body = re.sub(r"^(Owner (?:decision|approval) [0-9-]+(?: of [^(:]*?)?(?: \([^)]*\))?(?:, [^:]+)?|Rule of [^:]+): ", "", text.strip())
    body = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", body).replace("**", "")
    first = body.partition(". ")[0].rstrip(".")
    return first[:1].upper() + first[1:] + "."


def latest_html(ctx: Context) -> str:
    forges = ctx.expected().get("forges", {})
    if ctx.releases:
        rows = recent_releases(ctx)
        releases = (
            '<div class="site-card"><div class="fp-card-top"><h3>Latest releases</h3>'
            '<a href="docs/releases.md">All releases →</a></div><small class="fp-rel-utc">Times in UTC</small>'
            f'<ul class="fp-list">{rows}</ul></div>'
        )
        return _latest_grid(ctx, releases)
    rows = "".join(
        f'<li><span>{escape(_title(ctx, name))}</span><span class="fp-mono fp-version">{escape(_pinned(entry))}</span></li>'
        for name, entry in sorted(forges.items(), key=lambda item: family_rank(ctx, item[0]))
    )
    releases = (
        '<div class="site-card"><div class="fp-card-top"><h3>Current releases</h3>'
        '<a href="docs/versions.md">Versions →</a></div>'
        f'<ul class="fp-list">{rows}</ul></div>'
    )
    return _latest_grid(ctx, releases)


def _latest_grid(ctx: Context, releases: str) -> str:
    decisions = latest_decisions(ctx.decisions, 3)
    topics = ctx.platform.get("decision_topics", {})
    if decisions:
        rows = "".join(
            f'<tr><td><a class="fp-mono" href="docs/decisions.md#{ident.lower()}">{escape(ident)}</a>'
            f'<br><small>{escape(str(topics.get(ident, "")))}</small></td>'
            f'<td class="fp-mono">{escape(day)}</td><td>{_md_inline(_clip(text, 80))}</td></tr>'
            for ident, day, text in decisions
        )
        decided = (
            '<div class="site-card fp-decision"><div class="fp-card-top"><h3>Latest platform decisions</h3>'
            '<a href="docs/decisions.md">All decisions →</a></div>'
            '<table class="fp-dec-mini"><thead><tr><th>Decision</th><th>Date</th><th>What it says</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>"
        )
    else:
        decided = ""
    return f'<div class="fp site-cards fp-grid-wide">{releases}{decided}</div>\n'


def _title(ctx: Context, name: str) -> str:
    for repo in ctx.registry["repos"]:
        if repo["name"] == name:
            return str(repo["title"])
    return name


# ---------------------------------------------------------------------------------------------
# Products


def family_rank(ctx: Context, name: str) -> int:
    """Where a repository stands in the Forges menu's order (DesignForge ``FAMILY``, DF-DEC-013);
    a repository without a site of the family, such as the template, comes after them."""

    from designforge.sitechrome import FAMILY

    urls = [url.rstrip("/") for _, url in FAMILY]
    site = next((str(repo.get("site") or "") for repo in ctx.registry["repos"] if repo["name"] == name), "")
    return urls.index(site.rstrip("/")) if site and site.rstrip("/") in urls else len(urls)


def products_html(ctx: Context) -> str:
    """One card per forge, then the hub and the template, in the Forges menu's order (DF-DEC-013)."""

    forges = ctx.expected().get("forges", {})
    chips = ctx.platform.get("chips", {})
    cards = []
    for repo in sorted(ctx.repos(*PRODUCT_KINDS), key=lambda repo: family_rank(ctx, repo["name"])):
        name = repo["name"]
        layer = ctx.layer(repo)
        released = name in forges
        planned = repo["kind"] == "forge" and not released
        version = _pinned(forges[name]) if released else ("no release yet" if planned else "")
        style = " fp-card-planned" if planned else (" site-card-dark" if layer == "products" else "")
        tag = "Planned" if planned else ctx.layer_title(layer)
        tag_cls = "site-tag fp-tag-warm" if layer in ("base", "library") or planned else "site-tag"
        chip_html = "".join(f"<span>{escape(chip)}</span>" for chip in chips.get(name, []))
        links = [_a(repo.get("site"), "Site"), _a(_repo_url(ctx.owner, name), "Repository")]
        if not repo.get("site"):
            links = links[1:]
        cards.append(
            f'<article class="site-card{style}"><div class="fp-card-top"><span class="site-icon">{icon(name)}</span>'
            f'<span class="{tag_cls}">{escape(tag)}</span></div>'
            f'<div class="fp-title-row"><h3>{health_dot(ctx, name)}{escape(repo["title"])}</h3>'
            f'{f"<span class=fp-version>{escape(version)}</span>" if version else ""}</div>'
            f"<p>{_md_inline(ctx.roles[name])}</p>"
            f'{f"<div class=site-chips>{chip_html}</div>" if chip_html else ""}'
            f"{_product_facts(ctx, repo)}"
            f'<div class="site-card-foot">{"".join(links)}'
            f'<span class="fp-muted">{escape(STATUS_LABEL.get(repo.get("status", "active"), ""))}</span></div></article>'
        )
    return f'<div class="fp site-cards">{"".join(cards)}</div>\n'


def _product_facts(ctx: Context, repo: Mapping[str, Any]) -> str:
    """What a product pins, who pins it and its coverage floor, from the registry."""

    names = {other["name"] for other in ctx.repos()}
    uses = [_title(ctx, name) for name in repo.get("uses") or [] if name in names]
    used_by = [other for other in ctx.repos() if repo["name"] in (other.get("uses") or [])]
    floor = (repo.get("coverage") or {}).get("floor")
    facts = []
    if uses:
        facts.append(f"<div><dt>Pins</dt><dd>{escape(', '.join(uses))}</dd></div>")
    if used_by:
        facts.append(f"<div><dt>Pinned by</dt><dd>{len(used_by)} repositories</dd></div>")
    if floor is not None:
        facts.append(f"<div><dt>Coverage floor</dt><dd>{floor} %</dd></div>")
    return f'<dl class="fp-facts">{"".join(facts)}</dl>' if facts else ""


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
    tags = [] if published else ['<span class="site-tag">In preparation</span>']
    if series:
        tags.append(f'<span class="site-tag fp-tag-warm">{escape(str(series.get("title")))} · Book {position}</span>')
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
            '<div class="fp-note">Worked cases, built with DocForge</div></div></div>'
        )
    cover = (
        f'<a class="fp-cover {cover_cls}" href="{escape(repo.get("site") or _repo_url(ctx.owner, repo["name"]), quote=True)}">'
        f"<small>{escape(small)}</small><strong>{escape(short)}</strong></a>"
    )
    return (
        f'<article class="site-card fp-book">{cover}<div class="fp-book-body"><div class="site-chips">{"".join(tags)}</div>'
        f'<h3>{escape(str(repo["title"]))}</h3><div class="fp-book-links">{"".join(links)}</div>'
        f"{comp_html}</div></article>"
    )


def library_html(ctx: Context, limit: int | None = None) -> str:
    """The books grouped by series in reading order, each with its case site; then the rest."""

    catalog = ctx.series()
    companions = {str(repo["companion_of"]): repo for repo in ctx.case_sites() if repo.get("companion_of")}
    groups: dict[str, list[tuple[int, Mapping[str, Any], Mapping[str, Any] | None]]] = {}
    titles: dict[str, str] = {}
    for repo in ctx.books():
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
    def first_release(key: str) -> str:
        """The series whose first book came out first comes first (the order the library grew in)."""
        days = [
            str(release.get("published_at") or "9999")
            for _, repo, _ in groups[key]
            for release in (ctx.releases or {}).get(str(repo["name"]), [])
            if release.get("published_at")
        ]
        return min(days, default="9999")

    series_keys = sorted((key for key in groups if key not in ("pending", "more")), key=first_release)
    order = series_keys + [k for k in ("pending", "more") if k in groups]
    parts = []
    if limit is None:
        in_series = sum(len(groups[key]) for key in series_keys)
        others = sum(len(groups[key]) for key in ("pending", "more") if key in groups)
        extra = f" (and {others} more below)" if others else ""
        parts.append(
            f'<p class="fp fp-hub-note">{in_series} handbooks in {len(series_keys)} series{extra}, each series in reading order, and '
            f'{len(companions)} worked-case sites. <a href="{HUB_URL}">The Handbook Hub</a> is the library of record: '
            "the complete list of published books, with every download (PDF, Word, EPUB, Markdown) and the chapter summaries.</p>"
        )
    hub_link = f' Downloads and chapter summaries are on <a href="{HUB_URL}">the Handbook Hub</a>.'
    for key in order[: limit or None]:
        books = sorted(groups[key], key=lambda item: item[0])
        cards = "".join(_book_card(ctx, repo, entry, companions) for _, repo, entry in books)
        published = sum(1 for _, repo, _ in books if repo.get("site") and repo.get("status", "active") == "active")
        count = f"{len(books)} {'book' if len(books) == 1 else 'books'}"
        if key in ("pending", "more"):
            names = ", ".join(str(repo["title"]) for _, repo, _ in books)
            note = f"{count}: {escape(names)}. Not part of a series in the hub's catalog."
        else:
            note = f"{count}. {published} of {len(books)} published. Read them in this order.{hub_link}"
        parts.append(
            f'<div class="fp"><p class="site-eyebrow">{escape(titles[key])}</p>'
            f'<p class="fp-note">{note}</p>'
            f'<div class="fp-shelf">{cards}</div></div>'
        )
    rest = [key for key in order[limit:] if key not in ("pending", "more")] if limit else []
    if rest:
        chips = "".join(f'<a href="docs/library.md">{escape(titles[key])}</a>' for key in rest)
        total = sum(len(groups[key]) for key in rest)
        parts.append(f'<div class="fp fp-series-more"><span class="fp-note">Also in the library ({total} more books):</span>{chips}</div>')
    return "\n".join(parts) + "\n"


def book_initials(ctx: Context, repo: Mapping[str, Any]) -> str:
    """The short name the project gives a book (``[book_initials]`` in ``platform.toml``), or the
    initials of its title when it has none yet."""

    named = ctx.platform.get("book_initials", {}).get(str(repo["name"]))
    if named:
        return str(named)
    words = str(repo["title"]).replace(" Handbook", "").split()
    return "".join(word[0] for word in words if word[0].isupper()) or "?"


def case_documents_html(ctx: Context) -> str:
    """The worked-case sites as documents, one row per series in reading order, each beside the
    handbook it practises; a case site tied to no listed book goes last."""

    cases = {str(case.get("companion_of")): case for case in ctx.case_sites() if case.get("companion_of")}
    shown: set[str] = set()
    sections = []
    for title, books in _series_groups(ctx):
        cards = []
        for position, (repo, _) in enumerate(books, 1):
            case = cases.get(str(repo["name"]))
            if not case:
                continue
            shown.add(str(case["name"]))
            cards.append(_case_document(case, repo, book_initials(ctx, repo), position))
        if cards:
            sections.append(f'<section class="fp-case-series"><h3>{escape(title)}</h3><div class="fp-case-docs">{"".join(cards)}</div></section>')
    rest = [case for case in ctx.case_sites() if str(case["name"]) not in shown]
    if rest:
        cards = "".join(_case_document(case, None, "", 0) for case in rest)
        sections.append(f'<section class="fp-case-series"><h3>More worked cases</h3><div class="fp-case-docs">{cards}</div></section>')
    return f'<div class="fp fp-cases">{"".join(sections)}</div>\n'


def _case_document(case: Mapping[str, Any], book: Mapping[str, Any] | None, initials: str, position: int) -> str:
    cover = f"fp-cover-{position if 1 <= position <= 3 else 2}"
    version = f'<small>Edition {escape(str(case["version"]))}</small>' if case.get("version") else ""
    practises = (
        f'<p>Practises the {_a(book.get("site"), str(book["title"]))}' + ".</p>"
        if book and book.get("site")
        else ""
    )
    href = escape(str(case.get("site") or ""), quote=True)
    listed = case.get("cases") or []
    items = "".join(
        f'<li><a href="{escape(str(item.get("url") or case.get("site") or ""), quote=True)}"'
        f'{" title=" + chr(34) + escape(str(item.get("summary") or ""), quote=True) + chr(34) if item.get("summary") else ""}>'
        f'{escape(str(item["title"]))}</a></li>'
        for item in listed
    )
    count = f'<span>{len(listed)} cases</span>' if listed else "<span>Worked cases</span>"
    return (
        f'<article class="fp-case-doc"><div class="fp-case-band {cover}"><b>{escape(initials or "Cases")}</b>{count}</div>'
        f'<div class="fp-case-body"><h4><a href="{href}">{escape(str(case["title"]))}</a></h4>{version}{practises}'
        f'{f"<ol class={chr(34)}fp-case-list{chr(34)}>{items}</ol>" if items else ""}'
        f'<a class="fp-case-open" href="{href}">Open the cases →</a></div></article>'
    )


def _series_groups(ctx: Context) -> list[tuple[str, list[tuple[Mapping[str, Any], Mapping[str, Any]]]]]:
    """(series title, [(book, catalog entry)] in reading order), series in the order the library grew."""

    catalog = ctx.series()
    groups: dict[str, list[tuple[int, Mapping[str, Any], Mapping[str, Any]]]] = {}
    titles: dict[str, str] = {}
    for repo in ctx.books():
        entry = catalog.get(str(repo["name"]))
        series = (entry or {}).get("series")
        if not series:
            continue
        key = str(series.get("id"))
        titles[key] = str(series.get("title"))
        groups.setdefault(key, []).append((int(series.get("position", 99)), repo, entry or {}))

    def first(key: str) -> str:
        days = [str(r.get("published_at")) for _, repo, _ in groups[key] for r in (ctx.releases or {}).get(str(repo["name"]), []) if r.get("published_at")]
        return min(days, default="9999")

    return [(titles[key], [(repo, entry) for _, repo, entry in sorted(groups[key], key=lambda item: item[0])]) for key in sorted(groups, key=first)]


def shelf_html(ctx: Context) -> str:
    """The home page's library: every series on one line, each book a small cover with its links."""

    companions = {str(repo["companion_of"]): repo for repo in ctx.case_sites() if repo.get("companion_of")}
    rows = []
    for title, books in _series_groups(ctx):
        cases = sum(1 for repo, _ in books if str(repo["name"]) in companions)
        items = []
        for position, (repo, entry) in enumerate(books, 1):
            short = str(repo["title"]).replace(" Handbook", "")
            edition = ((entry or {}).get("latest_release") or {}).get("version")
            cover = f"fp-cover-{position if position <= 3 else 2}"
            links = [_a(repo.get("site"), "Read")] if repo.get("site") else []
            companion = companions.get(str(repo["name"]))
            if companion and companion.get("site"):
                links.append(_a(companion["site"], "Cases"))
            items.append(
                f'<div class="fp-mini"><a class="fp-mini-cover {cover}" href="{escape(str(repo.get("site") or _repo_url(ctx.owner, repo["name"])), quote=True)}" '
                f'aria-label="{escape(str(repo["title"]), quote=True)}"><b aria-hidden="true">{escape(book_initials(ctx, repo))}</b></a><div><strong>{escape(short)}</strong>'
                f'{f"<small>Edition {escape(str(edition))}</small>" if edition else ""}<span>{" · ".join(links)}</span></div></div>'
            )
        rows.append(
            f'<div class="site-card fp-series-row"><div class="fp-series-name"><strong>{escape(title)}</strong>'
            f'<small>{len(books)} books · {cases} case sites</small></div><div class="fp-series-books">{"".join(items)}</div></div>'
        )
    if not rows:
        return library_html(ctx, limit=1)
    hub = f'<p class="fp-note"><a href="{HUB_URL}">Every book, download and chapter summary is on the Handbook Hub →</a></p>'
    return f'<div class="fp fp-series">{"".join(rows)}</div>\n{hub}\n'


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
            f'<div class="site-card fp-tier fp-tier-{escape(tier)}"><span class="fp-mono" style="font-size:.78rem;color:#CFE6E3">'
            f"reusable-{escape(tier)}.yml</span><h3>{escape(tier.title())} tier</h3>"
            f"<p>{escape(TIER_TEXT.get(tier, ''))} {len(users)} repositories.</p><ul>{items}</ul></div>"
        )
    return f'<div class="fp site-cards">{"".join(cards)}</div>\n'


LEVEL_MARK = {"required": ("●", "Required"), "recommended": ("○", "Recommended")}


def testing_table(ctx: Context) -> str:
    """Each active repository's test types and coverage floor as a matrix, from the registry (PLAT-DEC-007)."""

    testing = ctx.registry.get("testing") or {}
    types = testing.get("types") or {}
    kinds = testing.get("kinds") or {}
    if not types:
        return "> [!NOTE]\n> The registry this build read has no test types yet (`testing`, CoreForge 0.17.0).\n"
    head = "".join(f'<th scope="col" class="fp-rot"><span>{escape(str(spec.get("title", name)))}</span></th>' for name, spec in types.items())
    rows = []
    for repo in ctx.repos():
        if repo.get("status", "active") != "active":
            continue
        levels = kinds.get(repo["kind"], {})
        cells = []
        for name in types:
            level = levels.get(name)
            mark, label = LEVEL_MARK.get(level or "", ("◐", f"When {level.removeprefix('when ')}") if level else ("·", "Not applicable"))
            cells.append(f'<td class="fp-lv fp-lv-{slug(level or "na")}" title="{escape(label, quote=True)}">{mark}</td>')
        floor = (repo.get("coverage") or {}).get("floor")
        rows.append(
            f'<tr><th scope="row">{escape(repo["name"])}<small>{escape(repo["kind"])} · {escape(ctx.layer_title(ctx.layer(repo)))}</small></th>'
            f'<td class="fp-floor">{f"{floor} %" if floor is not None else "—"}</td>{"".join(cells)}</tr>'
        )
    legend = (
        '<p class="fp-legend"><span>● required</span><span>○ recommended</span>'
        '<span>◐ when it draws or publishes a site</span><span>· not applicable</span></p>'
    )
    return (
        f'<div class="fp fp-matrix-wrap"><table class="fp-matrix"><thead><tr><th scope="col">Repository</th>'
        f'<th scope="col" class="fp-rot"><span>Coverage floor</span></th>{head}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>{legend}\n'
    )


def testing_tiles(ctx: Context) -> str:
    testing = ctx.registry.get("testing") or {}
    floors = [int(repo["coverage"]["floor"]) for repo in ctx.repos() if (repo.get("coverage") or {}).get("floor") is not None]
    active = [repo for repo in ctx.repos() if repo.get("status", "active") == "active"]
    tiles = [
        ("Test types", str(len(testing.get("types") or {})), "one list for every repository"),
        ("Kinds of repository", str(len(testing.get("kinds") or {})), "each with its required types"),
        ("Coverage floors", str(len(floors)), f"lowest {min(floors)} %, highest {max(floors)} %" if floors else "none set yet"),
        ("Repositories", str(len(active)), "active in the registry"),
    ]
    body = "".join(
        f'<div class="fp-tile"><span>{escape(name)}</span><b>{escape(value)}</b><span>{escape(note)}</span></div>'
        for name, value, note in tiles
    )
    return f'<div class="fp fp-tiles">{body}</div>\n'


def stack_tiles(ctx: Context) -> str:
    stack = ctx.expected()
    python = stack.get("python", {})
    tiles = [
        ("Python", python.get("ci", "—"), f"minimum {python.get('minimum', '—')}"),
        ("Quarto", stack.get("quarto", "—"), "books and portal"),
        ("uv", stack.get("uv", "—"), "installs"),
        ("Runner", stack.get("runner", "—"), "every workflow"),
    ]
    if ctx.stack:
        matching = sum(1 for result in ctx.stack if result.get("ok", not result.get("problems")))
        tiles.append(("Match the registry", f"{matching}/{len(ctx.stack)}", "repositories in this build"))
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
# Site map, contents, engineering, releases, roadmap board, decisions


def slug(heading: str) -> str:
    """The anchor Python-Markdown's ``toc`` extension gives a heading."""

    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading).replace("`", "")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", text)


def engineering_html(ctx: Context) -> str:
    """Three cards on the home page for the pages of the Engineering menu, with live counts."""

    tiers = ctx.registry.get("tiers", {})
    jobs = sum(len(names) for names in tiers.values())
    testing = ctx.registry.get("testing") or {}
    types = len(testing.get("types") or {})
    floors = [repo for repo in ctx.repos() if (repo.get("coverage") or {}).get("floor") is not None]
    tools = len(ctx.expected().get("tools") or {})
    cards = [
        ("docs/delivery.md", "Delivery", "From a pull request to a published site: the same checks, rules and release everywhere.",
         f"{len(tiers)} tiers · {jobs} required jobs"),
        ("docs/testing.md", "Testing", "One testing strategy for every repository, with types by kind and a coverage floor per forge.",
         f"{types} test types · {len(floors)} coverage floors"),
        ("docs/documentation.md", "Documentation", "Every version, command and link a document repeats is checked against its owner.",
         "Checked on every pull request and every morning"),
        ("docs/versions.md", "Stack and versions", "The same Python, tools, actions and forge releases in every repository.",
         f"{tools} pinned tools" if tools else "Pinned in one registry"),
    ]
    body = "".join(
        f'<a class="site-card fp-eng" href="{href}"><h3>{escape(title)}</h3><p>{escape(text)}</p>'
        f'<span class="site-card-foot"><span class="fp-mono">{escape(figure)}</span><span aria-hidden="true">→</span></span></a>'
        for href, title, text, figure in cards
    )
    return f'<div class="fp site-cards fp-grid-4">{body}</div>\n'


RELEASES_URL = "https://api.github.com/repos/{owner}/{name}/releases?per_page=100"


def fetch_releases(registry: Mapping[str, Any], token: str | None = None) -> dict[str, list[dict[str, Any]]]:
    """The releases of every repository of the registry, from GitHub's API (skipped on error).

    Pending repositories are read too: the registry at the pinned commit can lag a book's first
    release, and the roadmap's conditions count every release.
    """

    found: dict[str, list[dict[str, Any]]] = {}
    for repo in registry["repos"]:
        request = urllib.request.Request(RELEASES_URL.format(owner=registry["owner"], name=repo["name"]))
        request.add_header("Accept", "application/vnd.github+json")
        if token:
            request.add_header("Authorization", f"Bearer {token}")
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                items = json.loads(response.read().decode("utf-8"))
        except NETWORK_ERRORS as exc:
            print(f"warning: the releases of {repo['name']} were not read ({exc})", file=sys.stderr)
            continue
        found[repo["name"]] = [
            {
                **{key: item.get(key) for key in ("tag_name", "name", "published_at", "html_url", "prerelease", "draft")},
                "assets": [asset.get("name") for asset in item.get("assets", [])],
                "summary": release_summary(item.get("body") or ""),
            }
            for item in items
        ]
    return found


def release_summary(body: str, limit: int = 160) -> str:
    """The first paragraph or bullet of a release's notes (no heading), as one plain line.

    Notes are wrapped at about 100 columns, so the lines of the first item are joined first.
    """

    item: list[str] = []
    for line in body.splitlines():
        text = line.strip()
        if item and (not text or text.startswith(("#", "- ", "* ", "|"))):
            break
        if not text or text.startswith(("#", "<!--", "|", "---")):
            continue
        item.append(re.sub(r"^[-*] ", "", text))
    text = " ".join(item)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text).replace("**", "")
    # GitHub's generated notes: "fix: what changed by @someone in https://…/pull/3".
    text = re.sub(r"\s+by @\S+ in https?://\S+", "", text)
    text = re.sub(r"^[a-z]+(?:\([^)]*\))?!?:\s+", "", text)
    text = text[:1].upper() + text[1:]
    if len(text) > limit:
        cut = text[: limit - 1].rsplit(" ", 1)[0].rstrip(",;:( ")
        if cut.count("`") % 2:
            cut = cut[: cut.rfind("`")].rstrip(",;:( ")
        text = cut + "…"
    return text


def _published(ctx: Context) -> list[tuple[Mapping[str, Any], Mapping[str, Any]]]:
    """(repository, release) pairs, newest first, drafts and pre-releases left out."""

    pairs = []
    for repo in ctx.repos():
        for release in (ctx.releases or {}).get(repo["name"], []):
            if release.get("draft") or release.get("prerelease") or not release.get("published_at"):
                continue
            pairs.append((repo, release))
    return sorted(pairs, key=lambda pair: str(pair[1]["published_at"]), reverse=True)


def _day(stamp: str) -> str:
    return str(stamp)[:10]


KIND_GROUP = {"forge": "Forges", "platform": "Forges", "hub": "Library", "template": "Library", "book": "Handbooks", "cases": "Case sites"}


def releases_html(ctx: Context) -> str:
    """The latest release of each repository, by group, then the last releases across the platform."""

    if not ctx.releases:
        return "> [!NOTE]\n> The releases were not read for this build (GitHub's API).\n"
    pairs = _published(ctx)
    latest: dict[str, tuple[Mapping[str, Any], Mapping[str, Any]]] = {}
    for repo, release in pairs:
        latest.setdefault(repo["name"], (repo, release))
    parts = []
    for group in ("Forges", "Library", "Handbooks", "Case sites"):
        cards = [
            f'<a class="site-card fp-release" href="{escape(str(release["html_url"]), quote=True)}">'
            f'<span class="site-icon">{icon(repo["name"] if repo["name"] in ICONS else "book")}</span>'
            f'<span class="fp-release-name">{escape(str(repo["title"]))}</span>'
            f'<b class="fp-mono">{escape(str(release["tag_name"]))}</b>'
            f'<span class="fp-note">{_day(release["published_at"])}</span></a>'
            for repo, release in latest.values()
            if KIND_GROUP.get(repo["kind"]) == group
        ]
        if cards:
            parts.append(f'<p class="site-eyebrow">{group}</p><div class="fp site-cards fp-grid-releases">{"".join(cards)}</div>')
    rows = "".join(
        f'<li><span class="fp-mono fp-date">{_day(release["published_at"])}</span>'
        f'<span>{escape(str(repo["title"]))}</span>'
        f'<a class="fp-mono" href="{escape(str(release["html_url"]), quote=True)}">{escape(str(release["tag_name"]))}</a></li>'
        for repo, release in pairs[:12]
    )
    recent = f'<h2 id="latest-releases">Latest releases</h2>\n<ol class="fp fp-timeline">{rows}</ol>\n'
    return "\n".join(parts) + "\n\n" + recent


def recent_releases(ctx: Context, limit: int = 5) -> str:
    """The newest release of the repositories released most recently, one line each."""

    seen: dict[str, tuple[Mapping[str, Any], Mapping[str, Any]]] = {}
    for repo, release in _published(ctx):
        seen.setdefault(repo["name"], (repo, release))
    rows = []
    for repo, release in list(seen.values())[:limit]:
        summary = str(release.get("summary") or "")
        if re.fullmatch(r"(?:Release )?v?[0-9][0-9.]*\.?", summary) or re.match(r"(?:re)?pin |bump |align ", summary, re.IGNORECASE):
            summary = ""  # a book's notes only name the tag; a new pin says nothing to a reader
        note = f"<small>{_md_inline(summary)}</small>" if summary else ""
        rows.append(
            f'<li class="fp-rel"><div><a href="{escape(str(release.get("html_url") or ""), quote=True)}">{escape(str(repo["title"]).replace(" Handbook", ""))}</a>'
            f'<span class="fp-mono fp-version">{escape(str(release["tag_name"]))} · {_stamp(release["published_at"]).removesuffix(" UTC")}</span></div>{note}</li>'
        )
    return "".join(rows)


def _stamp(stamp: str) -> str:
    """``2026-12-29T12:34:24Z`` as ``2026-12-29 12:34 UTC``: the day and time of a release."""

    text = str(stamp)
    return f"{text[:10]} {text[11:16]} UTC" if len(text) >= 16 and text[10] == "T" else text[:10]


def _md_cell(text: str) -> str:
    """A Markdown table cell as HTML: code spans, links and bold."""

    out = escape(text.strip())
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"&lt;(https://[^&\s]+)&gt;", r'<a href="\1">\1</a>', out)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', out)


def _table_rows(section: str) -> list[list[str]]:
    rows = [line for line in section.splitlines() if line.startswith("| ") and not line.startswith("| ---")]
    return [[cell.strip() for cell in row.strip().strip("|").split(" | ")] for row in rows[1:]]


ROADMAP_KINDS = ("release", "catalog", "pins", "file", "pr")
ROADMAP_STAGES = ("planned", "proposed")
_VERSION = re.compile(r"(\d+(?:\.\d+)+)$")


def version_key(text: str) -> tuple[int, ...] | None:
    """``v6.1.5``, ``template-v1.26.3`` or ``0.21.0`` as numbers; None when it names no version."""

    match = _VERSION.search(str(text).strip())
    return tuple(int(part) for part in match.group(1).split(".")) if match else None


def load_roadmap(path: Path) -> list[dict[str, Any]]:
    return list(tomllib.loads(path.read_text(encoding="utf-8")).get("item", []))


def check_roadmap(items: Sequence[Mapping[str, Any]], registry: Mapping[str, Any]) -> list[str]:
    """Every row names its work and at least one condition that the build can check (PLAT-DEC-011)."""

    names = {repo["name"] for repo in registry["repos"]}
    problems = []
    for number, item in enumerate(items, 1):
        where = f"roadmap.toml item {number} ({str(item.get('work', '?'))[:40]})"
        if not item.get("work") or not item.get("repositories"):
            problems.append(f"{where}: needs `work` and `repositories`")
        if item.get("stage") not in (None, *ROADMAP_STAGES):
            problems.append(f"{where}: stage must be one of {', '.join(ROADMAP_STAGES)}")
        conditions = item.get("done") or []
        if not conditions:
            problems.append(f"{where}: no `done` condition; say what marks it done")
        for condition in conditions:
            kind = condition.get("kind")
            if kind not in ROADMAP_KINDS:
                problems.append(f"{where}: unknown condition kind {kind!r}")
                continue
            repos = list(condition.get("repos", [])) + ([condition["repo"]] if "repo" in condition else [])
            if kind == "pins":
                repos.append(condition.get("forge", ""))
            for name in repos:
                if name not in names:
                    problems.append(f"{where}: {name!r} is not in CoreForge's registry")
            needs = {
                "release": ("repo",),
                "catalog": (),
                "pins": ("forge", "version", "repos"),
                "file": ("repo", "path"),
                "pr": ("repo", "number"),
            }[kind]
            missing = [key for key in needs if key not in condition]
            if kind == "release" and not ("version" in condition or "asset" in condition):
                missing.append("version or asset")
            if kind == "catalog" and not ({"slug", "schema", "language", "asset"} & set(condition)):
                missing.append("slug, schema, language or asset")
            if missing:
                problems.append(f"{where}: a {kind} condition needs {', '.join(missing)}")
    return problems


FILE_URL = "https://api.github.com/repos/{owner}/{name}/contents/{path}"
PULL_URL = "https://api.github.com/repos/{owner}/{name}/pulls/{number}"


def _github(url: str, token: str | None) -> Any:
    request = urllib.request.Request(url)
    request.add_header("Accept", "application/vnd.github+json")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_roadmap_facts(items: Sequence[Mapping[str, Any]], owner: str, token: str | None = None) -> dict[str, dict[str, Any]]:
    """What the roadmap's ``file`` and ``pr`` conditions ask GitHub (each skipped on error)."""

    facts: dict[str, dict[str, Any]] = {"files": {}, "prs": {}}
    for item in items:
        for condition in item.get("done") or []:
            kind, repo = condition.get("kind"), condition.get("repo")
            try:
                if kind == "file":
                    key = f"{repo}:{condition['path']}"
                    try:
                        _github(FILE_URL.format(owner=owner, name=repo, path=condition["path"]), token)
                        facts["files"][key] = True
                    except urllib.error.HTTPError as exc:
                        if exc.code != 404:
                            raise
                        facts["files"][key] = False
                elif kind == "pr":
                    pull = _github(PULL_URL.format(owner=owner, name=repo, number=condition["number"]), token)
                    facts["prs"][f"{repo}#{condition['number']}"] = {"merged_at": pull.get("merged_at"), "state": pull.get("state")}
            except NETWORK_ERRORS as exc:
                print(f"warning: roadmap condition {kind} {repo} was not checked ({exc})", file=sys.stderr)
    return facts


@dataclass
class Outcome:
    """One condition of a roadmap row once checked: met, not met or not checked (``met is None``)."""

    label: str
    met: bool | None
    day: str = ""
    blocked: bool = False
    """The condition can never be met as written, such as a pull request closed without merging."""


def _repo_title(ctx: Context, name: str) -> str:
    for repo in ctx.registry["repos"]:
        if repo["name"] == name:
            return str(repo.get("title") or name)
    return name


def _releases_of(ctx: Context, name: str) -> list[Mapping[str, Any]] | None:
    if ctx.releases is None:
        return None
    return [
        release
        for release in ctx.releases.get(name, [])
        if not release.get("draft") and not release.get("prerelease") and release.get("published_at")
    ]


def _release_outcome(ctx: Context, condition: Mapping[str, Any]) -> Outcome:
    repo, version, asset = condition["repo"], condition.get("version"), condition.get("asset")
    title = _repo_title(ctx, repo)
    label = f"{title} {version}" if version else title
    if asset:
        label += f" with `{asset}`" if version else f": an edition with `{asset}`"
    releases = _releases_of(ctx, repo)
    if releases is None:
        return Outcome(label, None)
    floor = version_key(version) if version else None
    found = [
        release
        for release in releases
        if (floor is None or (version_key(release.get("tag_name", "")) or ()) >= floor)
        and (not asset or asset in (release.get("assets") or []))
    ]
    if not found:
        return Outcome(label, False)
    first = min(found, key=lambda release: str(release["published_at"]))
    return Outcome(label, True, _day(first["published_at"]))


def _catalog_outcome(ctx: Context, condition: Mapping[str, Any]) -> Outcome:
    catalog = ctx.catalog
    if "schema" in condition:
        label = f"hub catalog schema {condition['schema']}"
        if catalog is None:
            return Outcome(label, None)
        have = version_key(str(catalog.get("schema_version", ""))) or ()
        return Outcome(label, have >= (version_key(str(condition["schema"])) or ()))
    if "language" in condition:
        label = f"a published edition in `{condition['language']}` in the hub catalog"
        if catalog is None:
            return Outcome(label, None)
        return Outcome(label, any(book.get("status") == "published" and book.get("language") == condition["language"] for book in catalog.get("books", [])))
    if "asset" in condition:
        # Every book the hub publishes has the asset in its latest release (catalog `assets` keys):
        # a new book joins the condition without an edit here.
        asset = str(condition["asset"])
        label = f"every published handbook in the hub catalog with its `{asset}` edition"
        if catalog is None:
            return Outcome(label, None)
        books = [book for book in catalog.get("books", []) if book.get("status") == "published"]
        missing = [str(book.get("title") or book.get("slug")) for book in books if asset not in ((book.get("latest_release") or {}).get("assets") or {})]
        if missing:
            return Outcome(f"{label} ({len(books) - len(missing)} of {len(books)}; missing: {', '.join(missing)})", False)
        # The day it became true: the latest of each book's first release that carried the asset.
        days = []
        for name in ctx.series():
            firsts = [str(r["published_at"]) for r in (ctx.releases or {}).get(name, []) if any(a.startswith("book.") and a.endswith("." + asset) for a in r.get("assets") or [])]
            if firsts:
                days.append(_day(min(firsts)))
        return Outcome(f"{label} ({len(books)} of {len(books)})", bool(books), max(days, default=""))
    slug, version = condition["slug"], condition.get("version")
    entries = (catalog or {}).get("books", []) + (catalog or {}).get("case_sites", [])
    entry = next((item for item in entries if item.get("slug") == slug), None)
    title = str(entry.get("title") or slug) if entry else slug
    label = f"{title} {version} in the hub catalog" if version else f"{title} in the hub catalog"
    if catalog is None:
        return Outcome(label, None)
    if not entry or entry.get("status") != "published":
        return Outcome(label, False)
    latest = (entry.get("latest_release") or {}).get("version", "")
    return Outcome(label, not version or (version_key(str(latest)) or ()) >= (version_key(str(version)) or ()))


def _pins_outcomes(ctx: Context, condition: Mapping[str, Any]) -> list[Outcome]:
    forge, floor = condition["forge"], version_key(condition["version"]) or ()
    found = {result.get("data", {}).get("repo"): result.get("data", {}).get("found", {}) for result in ctx.stack or []}
    outcomes = []
    for repo in condition["repos"]:
        label = f"{_repo_title(ctx, repo)} pins {_repo_title(ctx, forge)} {condition['version']}"
        if repo not in found:
            outcomes.append(Outcome(label, None))
            continue
        pins = (found[repo].get("forges") or {}).get(forge) or []
        outcomes.append(Outcome(label, bool(pins) and all((version_key(pin) or ()) >= floor for pin in pins)))
    return outcomes


def _file_outcome(ctx: Context, condition: Mapping[str, Any]) -> Outcome:
    repo, path, exists = condition["repo"], condition["path"], condition.get("exists", True)
    label = f"`{path}` in {_repo_title(ctx, repo)}" if exists else f"`{path}` gone from {_repo_title(ctx, repo)}"
    seen = (ctx.roadmap_facts or {}).get("files", {}).get(f"{repo}:{path}")
    return Outcome(label, None if seen is None else seen == exists)


def _pr_outcome(ctx: Context, condition: Mapping[str, Any]) -> Outcome:
    repo, number = condition["repo"], condition["number"]
    label = f"{_repo_title(ctx, repo)} pull request {number} merged"
    pull = (ctx.roadmap_facts or {}).get("prs", {}).get(f"{repo}#{number}")
    if pull is None:
        return Outcome(label, None)
    merged = pull.get("merged_at")
    if not merged and pull.get("state") == "closed":
        return Outcome(f"{_repo_title(ctx, repo)} pull request {number} (closed without merging)", False, blocked=True)
    return Outcome(label, bool(merged), _day(merged) if merged else "")


def roadmap_outcomes(ctx: Context, item: Mapping[str, Any]) -> list[Outcome]:
    outcomes: list[Outcome] = []
    for condition in item.get("done") or []:
        kind = condition["kind"]
        if kind == "pins":
            outcomes += _pins_outcomes(ctx, condition)
        else:
            outcomes.append({"release": _release_outcome, "catalog": _catalog_outcome, "file": _file_outcome, "pr": _pr_outcome}[kind](ctx, condition))
    return outcomes


def roadmap_state(ctx: Context, item: Mapping[str, Any]) -> tuple[str, str, str]:
    """(column, state text, day) of a row, computed from its conditions."""

    outcomes = roadmap_outcomes(ctx, item)
    met = [outcome for outcome in outcomes if outcome.met]
    unchecked = [outcome for outcome in outcomes if outcome.met is None]
    waiting = [outcome for outcome in outcomes if outcome.met is False]
    if outcomes and len(met) == len(outcomes):
        day = max((outcome.day for outcome in met), default="")
        when = f" ({day})" if day else ""
        return "Done", f"Done{when}: {', '.join(outcome.label for outcome in met)}.", day
    blocked = [outcome for outcome in outcomes if outcome.blocked]
    if blocked:
        # A condition that can never be met holds the row forever: it shows apart until the row is
        # fixed in roadmap.toml, instead of reading as work still in progress.
        return "Blocked", f"Blocked: the condition {', '.join(outcome.label for outcome in blocked)} can never be met; fix the row in `roadmap.toml`.", ""
    parts = []
    if met:
        parts.append(f"{len(met)} of {len(outcomes)} done: {', '.join(outcome.label for outcome in met)}.")
    if waiting:
        parts.append(f"Waiting for: {', '.join(outcome.label for outcome in waiting)}.")
    if unchecked:
        parts.append(f"Not checked in this build: {', '.join(outcome.label for outcome in unchecked)}.")
    stage = item.get("stage")
    if stage and not met:
        return "Planned", f"{str(stage).title()}. " + " ".join(parts), ""
    return "In progress", "In progress. " + " ".join(parts), ""


BOARD = ("Done", "In progress", "Blocked", "Planned")


def roadmap_board(ctx: Context, shown: int = 8) -> str:
    """The roadmap's rows (``roadmap.toml``), each row's state computed (PLAT-DEC-011): the work in
    progress, blocked or planned as cards with their progress, then what is done as a table, newest
    first."""

    open_cards: dict[str, list[str]] = {"In progress": [], "Blocked": [], "Planned": []}
    done: list[tuple[str, Mapping[str, Any], str]] = []
    for item in ctx.roadmap or []:
        column, state, day = roadmap_state(ctx, item)
        if column == "Done":
            done.append((day, item, state))
            continue
        outcomes = roadmap_outcomes(ctx, item)
        met = sum(1 for outcome in outcomes if outcome.met)
        share = round(100 * met / len(outcomes)) if outcomes else 0
        open_cards[column].append(
            f'<article class="site-card fp-task"><h3>{_md_cell(str(item["work"]))}</h3>'
            f'<p class="fp-note">{_md_cell(str(item["repositories"]))}</p>'
            f'<div class="fp-bar" role="img" aria-label="{met} of {len(outcomes)} conditions met"><span style="width:{share}%"></span></div>'
            f'<p class="fp-bar-text">{met} of {len(outcomes)} done</p>'
            f'<details><summary>Conditions</summary><p>{_md_cell(state)}</p></details></article>'
        )
    columns = "".join(
        f'<section class="fp-col fp-col-{slug(name)}"><header><b>{escape(name)}</b><span>{len(cards)}</span></header>'
        f'{"".join(cards) or "<p class=fp-note>Nothing right now.</p>"}</section>'
        for name, cards in open_cards.items()
        if cards or name != "Blocked"  # the Blocked column shows only when a row is blocked
    )
    done.sort(key=lambda entry: entry[0], reverse=True)  # newest first; ties keep the file's order

    def rows(entries: Sequence[tuple[str, Mapping[str, Any], str]]) -> str:
        return "".join(
            f'<tr><td class="fp-mono">{escape(day or "—")}</td><td><details><summary>{_md_cell(str(item["work"]))}</summary>'
            f'<p>{_md_cell(state)}</p></details></td><td>{_md_cell(str(item["repositories"]))}</td></tr>'
            for day, item, state in entries
        )

    head = "<thead><tr><th>Done</th><th>Work</th><th>Repositories</th></tr></thead>"
    cols = '<colgroup><col style="width:7.5rem"><col><col style="width:32%"></colgroup>'
    table = f'<table class="fp-done">{cols}{head}<tbody>{rows(done[:shown])}</tbody></table>'
    if len(done) > shown:
        table += (
            f'<details class="fp-more"><summary>Show the other {len(done) - shown} done rows</summary>'
            f'<table class="fp-done">{cols}{head}<tbody>{rows(done[shown:])}</tbody></table></details>'
        )
    stamp = (ctx.now or datetime.now(UTC)).strftime("%Y-%m-%d %H:%M UTC")
    note = f'<p class="fp-note">State computed from each row\'s conditions when the site was built, {stamp}.</p>'
    return (
        f'<div class="fp fp-board">{columns}</div>\n'
        f'<div class="fp fp-done-wrap"><p class="site-eyebrow">Done · {len(done)}</p>{table}</div>\n{note}\n'
    )


def roadmap_json(ctx: Context) -> str:
    """The roadmap's rows with their computed state, published as ``roadmap.json`` so each forge's
    own Roadmap page lists its rows without computing them again (one computation, PLAT-DEC-011)."""

    rows = []
    for item in ctx.roadmap or []:
        column, state, day = roadmap_state(ctx, item)
        rows.append({"work": str(item["work"]), "repositories": str(item["repositories"]),
                     "column": column, "state": state, "day": day})
    stamp = (ctx.now or datetime.now(UTC)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return json.dumps({"schema": "forge-platform.roadmap/1", "built": stamp, "rows": rows}, indent=2) + "\n"


def decisions_html(decisions: str, topics: Mapping[str, str] | None = None) -> str:
    """Every PLAT-DEC as one row of a table (id, date, topic, first sentence), newest first; a row
    opens to the whole decision and its rationale; topic chips above filter the rows."""

    topics = topics or {}
    rows = []
    counts: dict[str, int] = {}
    for row in _table_rows(decisions.split("## Where each repository", 1)[0]):
        if len(row) < 4 or not row[0].startswith("PLAT-DEC"):
            continue
        ident, status, text, rationale = row[:4]
        topic = str(topics.get(ident, "Other"))
        counts[topic] = counts.get(topic, 0) + 1
        rows.append(
            f'<details class="fp-dec-row" id="{ident.lower()}" data-topic="{escape(topic, quote=True)}"><summary>'
            f'<span class="fp-mono fp-dec-id">{escape(ident)}</span><span class="fp-mono fp-dec-day">{escape(_decision_day(text) or "—")}</span>'
            f'<span class="fp-dec-topic">{escape(topic)}</span><span class="fp-dec-text">{_md_cell(_decision_first(text))}</span></summary>'
            f'<div class="fp-dec-body"><p><strong>{escape(status)}.</strong> {_md_cell(text)}</p>'
            f'<p><strong>Why:</strong> {_md_cell(rationale)}</p></div></details>'
        )
    rows.reverse()
    chips = f'<button type="button" class="fp-chip" data-fp-topic="" aria-pressed="true">All · {len(rows)}</button>' + "".join(
        f'<button type="button" class="fp-chip" data-fp-topic="{escape(name, quote=True)}" aria-pressed="false">{escape(name)} · {count}</button>'
        for name, count in sorted(counts.items())
    )
    head = '<div class="fp-dec-head" aria-hidden="true"><span>Id</span><span>Date</span><span>Topic</span><span>Decision</span></div>'
    return f'<div class="fp fp-dec-filter">{chips}</div>\n<div class="fp fp-dec-table">{head}{"".join(rows)}</div>\n'


# ---------------------------------------------------------------------------------------------
# Diagrams


def _brand_host() -> Any:
    from diagramforge.host import default_host

    base = default_host()
    if not DIAGRAM_TOKENS.is_file():
        return base
    return replace(base, current_tokens=lambda: base.load_tokens(DIAGRAM_TOKENS))


ZOOM_BUTTON = (
    '<button type="button" class="fp-zoom" data-fp-zoom aria-label="Show the diagram full screen" title="Full screen">'
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
    '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button>'
)
"""The full-screen button at the bottom right of every diagram (``ZOOM_SCRIPT`` in docsite/build.py)."""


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
        f'<figure class="fp-figure{narrow} platform-diagram site-diagram"><img src="data:image/svg+xml;base64,{data}" '
        f'alt="{escape(str(alt), quote=True)}">{ZOOM_BUTTON}</figure>\n'
    )


# ---------------------------------------------------------------------------------------------
# Pages


# ---------------------------------------------------------------------------------------------
# Health: the state of every repository's workflows on its default branch


RUNS_URL = "https://api.github.com/repos/{owner}/{name}/actions/runs?branch={branch}&per_page=50&exclude_pull_requests=true"
HEALTH_EVENTS = ("push", "schedule", "workflow_dispatch")
FAILED = ("failure", "timed_out", "startup_failure", "action_required")


def shown_registry(registry: Mapping[str, Any], catalog: Mapping[str, Any] | None) -> dict[str, Any]:
    """The registry with each repository as the site shows it: a book or case site the catalog
    publishes is active even when the registry still calls it pending."""

    return {**registry, "repos": Context(registry=registry, platform={}, catalog=catalog).repos()}


def fetch_health(registry: Mapping[str, Any], token: str | None = None) -> dict[str, dict[str, Any]]:
    """The last run of each workflow on every active repository's ``main``, from GitHub's API."""

    found: dict[str, dict[str, Any]] = {}
    own_run = os.environ.get("GITHUB_RUN_ID")
    for repo in registry["repos"]:
        if repo.get("status", "active") != "active":
            continue
        url = RUNS_URL.format(owner=registry["owner"], name=repo["name"], branch=repo.get("branch", "main"))
        request = urllib.request.Request(url)
        request.add_header("Accept", "application/vnd.github+json")
        if token:
            request.add_header("Authorization", f"Bearer {token}")
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                runs = json.loads(response.read().decode("utf-8")).get("workflow_runs", [])
        except NETWORK_ERRORS as exc:
            print(f"warning: the workflows of {repo['name']} were not read ({exc})", file=sys.stderr)
            continue
        own = repo["name"] == os.environ.get("GITHUB_REPOSITORY", "").rpartition("/")[2]
        skip_sha = os.environ.get("GITHUB_SHA") if own else None
        found[repo["name"]] = {"workflows": workflow_states(runs, skip_run=own_run, skip_sha=skip_sha)}
    return found


def workflow_states(
    runs: Sequence[Mapping[str, Any]], skip_run: str | None = None, skip_sha: str | None = None
) -> list[dict[str, Any]]:
    """The newest run of each workflow (pushes, schedules and manual runs), newest first.

    ``skip_run`` is the id of the run building this site: it is always in progress while it reads
    the runs, so the platform's own light would always show amber. The run before it counts instead.
    ``skip_sha`` is the commit being built: the other workflows of that push are still running too,
    so their unfinished runs give way to the run before them.
    """

    latest: dict[str, dict[str, Any]] = {}
    for run in runs:
        if run.get("event") not in HEALTH_EVENTS or run.get("name") in latest:
            continue
        if skip_run and str(run.get("id")) == str(skip_run):
            continue
        if skip_sha and run.get("head_sha") == skip_sha and run.get("status") != "completed":
            continue
        latest[str(run.get("name"))] = {
            key: run.get(key) for key in ("name", "event", "status", "conclusion", "html_url", "created_at", "head_sha")
        }
    return list(latest.values())


def health_state(entry: Mapping[str, Any] | None) -> str:
    """``green``, ``red`` (a workflow's last run failed), ``amber`` (one is running) or ``unknown``."""

    workflows = (entry or {}).get("workflows") or []
    if not workflows:
        return "unknown"
    if any(run.get("conclusion") in FAILED for run in workflows):
        return "red"
    if any(run.get("status") != "completed" for run in workflows):
        return "amber"
    return "green"


HEALTH_LABEL = {"green": "All workflows passing", "red": "A workflow is failing", "amber": "A workflow is running", "unknown": "Not read in this build"}


def health_dot(ctx: Context, name: str) -> str:
    if not ctx.health:
        return ""
    state = health_state(ctx.health.get(name))
    return f'<span class="fp-dot fp-dot-{state}" title="{HEALTH_LABEL[state]}" role="img" aria-label="{HEALTH_LABEL[state]}"></span>'


def health_html(ctx: Context) -> str:
    """One tile per active repository: its light, its failing workflows and when it last ran."""

    if not ctx.health:
        return "> [!NOTE]\n> The workflows were not read for this build (GitHub's API).\n"
    tiles = []
    for repo in ctx.repos():
        if repo.get("status", "active") != "active":
            continue
        entry = ctx.health.get(repo["name"])
        state = health_state(entry)
        workflows = (entry or {}).get("workflows") or []
        failing = [run for run in workflows if run.get("conclusion") in FAILED]
        running = [run for run in workflows if run.get("status") != "completed"]
        shown = failing or running
        detail = ", ".join(_a(run.get("html_url"), str(run.get("name"))) for run in shown) if shown else f"{len(workflows)} workflows"
        when = max((str(run.get("created_at") or "") for run in workflows), default="")
        tiles.append(
            f'<a class="site-card fp-health fp-health-{state}" href="{_repo_url(ctx.owner, repo["name"])}/actions">'
            f'<span class="fp-dot fp-dot-{state}" aria-hidden="true"></span>'
            f'<b>{escape(_title(ctx, repo["name"]))}</b><span class="fp-note">{escape(HEALTH_LABEL[state])}</span>'
            f'<span class="fp-note fp-mono">{_strip_links(detail)}{" · " + _day(when) if when else ""}</span></a>'
        )
    return f'{health_strip(ctx, link=False)}<div class="fp site-cards fp-grid-health">{"".join(tiles)}</div>\n'


def _strip_links(html: str) -> str:
    """Tiles are links themselves: keep a nested link's text only."""

    return re.sub(r"<a [^>]*>(.*?)</a>", r"\1", html)


def health_strip(ctx: Context, link: bool = True) -> str:
    """A one-line count of the lights, with one dot per repository."""

    if not ctx.health:
        return ""
    active = [repo for repo in ctx.repos() if repo.get("status", "active") == "active"]
    states = [(repo, health_state(ctx.health.get(repo["name"]))) for repo in active]
    green = sum(1 for _, state in states if state == "green")
    dots = "".join(
        f'<span class="fp-dot fp-dot-{state}" title="{escape(_title(ctx, repo["name"]))}: {HEALTH_LABEL[state]}"></span>'
        for repo, state in states
    )
    more = '<a href="STATUS.md#health">Health of every repository →</a>' if link else ""
    return (
        f'<div class="fp fp-health-strip"><b>{green} of {len(states)}</b><span>repositories with every workflow '
        f"passing on <code>main</code></span><span class=\"fp-dots\">{dots}</span>{more}</div>\n"
    )


# ---------------------------------------------------------------------------------------------
# The releases feed (Atom)


def releases_feed(ctx: Context, site_url: str, limit: int = 30) -> str:
    """An Atom feed of the last releases across the platform."""

    pairs = _published(ctx)[:limit]
    updated = str(pairs[0][1]["published_at"]) if pairs else "1970-01-01T00:00:00Z"
    entries = []
    for repo, release in pairs:
        title = f"{_title(ctx, repo['name'])} {release.get('tag_name')}"
        url = str(release.get("html_url") or _repo_url(ctx.owner, repo["name"]))
        entries.append(
            f"<entry><title>{escape(title)}</title><link href=\"{escape(url, quote=True)}\"/>"
            f"<id>{escape(url)}</id><updated>{escape(str(release['published_at']))}</updated>"
            f"<summary>{escape(str(release.get('name') or title))}</summary></entry>"
        )
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">'
        f"<title>Forge Platform releases</title><link href=\"{site_url}releases.xml\" rel=\"self\"/>"
        f"<link href=\"{site_url}project/releases.html\"/><id>{site_url}releases.xml</id><updated>{updated}</updated>"
        f"{''.join(entries)}</feed>\n"
    )


# ---------------------------------------------------------------------------------------------
# The Start pages: paths, questions and terms


PATHS = (
    ("handbookforge", "Write a handbook", "From the book template to a reading site, PDF and Word editions.", "#write-a-handbook", "HandbookForge"),
    ("docforge", "Write a document", "Architecture, CVs, decks, proposals: Markdown in, Word and PDF out.", "#write-a-document", "DocForge"),
    ("diagramforge", "Draw a diagram", "A diagram in YAML, drawn as SVG, PNG, PDF, draw.io or Mermaid.", "#draw-a-diagram", "DiagramForge"),
)


def paths_html() -> str:
    """The three ways in on Get started, as cards that jump to their section."""

    cards = "".join(
        f'<a class="site-card fp-path" href="{anchor}"><span class="site-icon">{icon(name)}</span>'
        f'<span class="site-tag">{escape(product)} · 5 min</span><h3>{escape(title)}</h3><p>{escape(text)}</p>'
        '<span class="site-card-foot">Show the steps <span aria-hidden="true">↓</span></span></a>'
        for name, title, text, anchor, product in PATHS
    )
    return f'<div class="fp site-cards fp-grid-paths">{cards}</div>\n'


_QUESTION = re.compile(r"^### ([^\n]+)\n\n(.*?)(?=^### |^## |\Z)", re.DOTALL | re.MULTILINE)
_TERM = re.compile(r"^\*\*(.+?)\*\*: (.+?)(?=\n\n|\Z)", re.DOTALL | re.MULTILINE)


def questions(text: str) -> str:
    """Each ``### question`` and its answer as a folding card (the FAQ)."""

    return _QUESTION.sub(
        lambda m: f'<details class="site-card site-qa" markdown="1"><summary>{_md_inline(m.group(1))}</summary>\n\n'
        f"{m.group(2).strip()}\n\n</details>\n\n",
        text,
    )


def terms(text: str) -> str:
    """Each ``**Term**: definition`` paragraph as a card with an anchor (the glossary)."""

    found = _TERM.findall(text)
    if not found:
        return text
    cards = "".join(
        f'<div class="site-card fp-term" id="{slug(term)}" markdown="1"><h3>{escape(term)}</h3>\n\n{" ".join(body.split())}\n\n</div>\n'
        for term, body in found
    )
    letters = "".join(f'<a href="#{slug(term)}">{escape(term)}</a>' for term, _ in found)
    first = _TERM.search(text)
    assert first
    rest = _TERM.sub("", text[first.start():]).strip()
    return f'{text[:first.start()]}<nav class="fp site-toc fp-term-index" aria-label="Terms"><span>Terms</span>{letters}</nav>\n\n<div class="fp fp-terms" markdown="1">\n{cards}</div>\n\n{rest}\n'


_INSTALL = re.compile(r"<!-- install:([a-z-]+)(\[[a-z,]+\])? -->")


def install_line(ctx: Context, name: str, extras: str = "") -> str:
    """The requirement line that installs a forge at the commit of its release in the registry."""

    entry = ctx.expected().get("forges", {}).get(name)
    if not isinstance(entry, Mapping) or not entry.get("sha"):
        return f"```text\n{name}{extras} @ git+https://github.com/{ctx.owner}/{name}@<commit of its latest release>\n```"
    return f"```text\n{name}{extras} @ git+https://github.com/{ctx.owner}/{name}@{entry['sha']} # {entry.get('version', '')}\n```"


def render(text: str, ctx: Context, page: str = "", home_hero: bool = True) -> str:
    """Fill the markers of one page. ``home_hero`` draws the home page's own hero band; the
    Quarto site (``docsite``) draws its hero from DesignForge instead."""
    source = text  # the decision cards read a table that is skipped on the site
    text = _SKIP.sub("", text)
    markers = {
        "<!-- doors -->": lambda: doors_html(ctx),
        "<!-- figures -->": lambda: figures_html(ctx),
        "<!-- shelf -->": lambda: shelf_html(ctx),
        "<!-- latest -->": lambda: latest_html(ctx),
        "<!-- products -->": lambda: products_html(ctx),
        "<!-- library -->": lambda: library_html(ctx),
        "<!-- layers -->": lambda: layers_html(ctx),
        "<!-- cleanup-progress -->": lambda: cleanup_progress(text),
        "<!-- tiers -->": lambda: tiers_html(ctx),
        "<!-- testing -->": lambda: testing_table(ctx),
        "<!-- testing-tiles -->": lambda: testing_tiles(ctx),
        "<!-- engineering -->": lambda: engineering_html(ctx),
        "<!-- releases -->": lambda: releases_html(ctx),
        "<!-- roadmap-board -->": lambda: roadmap_board(ctx),
        "<!-- decisions -->": lambda: decisions_html(source, ctx.platform.get("decision_topics", {})),
        "<!-- paths -->": paths_html,
        "<!-- health -->": lambda: health_html(ctx),
        "<!-- health-strip -->": lambda: health_strip(ctx),
        "<!-- stack-tiles -->": lambda: stack_tiles(ctx),
        "<!-- tools -->": lambda: tools_table(ctx),
        "<!-- versions -->": lambda: versions_tables(ctx.stack, ctx.registry),
    }
    for marker, make in markers.items():
        if marker in text:
            text = text.replace(marker, make())
    if page == "docs/faq.md":
        text = questions(text)
    if page == "docs/glossary.md":
        text = terms(text)
    text = _INSTALL.sub(lambda match: install_line(ctx, match.group(1), match.group(2) or ""), text)
    text = _DIAGRAM.sub(lambda match: draw(match.group(1)), text)
    return hero(text, page, ctx) if home_hero else text


def check_roles(registry: Mapping[str, Any], roles: Mapping[str, str]) -> list[str]:
    """Every product in the registry has a role, and every role names a product."""

    names = {repo["name"] for repo in registry["repos"] if repo["kind"] in PRODUCT_KINDS}
    problems = [f"platform.toml: no role for {name}" for name in sorted(names - set(roles))]
    problems += [f"platform.toml: {name} is not a product in the registry" for name in sorted(set(roles) - names)]
    return problems


def sources(root: Path) -> list[Path]:
    return [root / name for name in PAGES] + sorted((root / "docs").glob("*.md"))


SITE_URL = "https://cesarcastrocuba.github.io/forge-platform/"


def context(
    root: Path,
    registry: Mapping[str, Any],
    stack: Sequence[Mapping[str, Any]] | None = None,
    catalog: Mapping[str, Any] | None = None,
    releases: Mapping[str, Sequence[Mapping[str, Any]]] | None = None,
    health: Mapping[str, Mapping[str, Any]] | None = None,
    roadmap_facts: Mapping[str, Mapping[str, Any]] | None = None,
) -> Context:
    """The facts every marker is filled from; a product without a role or a roadmap row without a
    condition raises ``ValueError``."""
    platform = tomllib.loads((root / "platform.toml").read_text(encoding="utf-8"))
    roadmap = load_roadmap(root / "roadmap.toml")
    problems = check_roles(registry, platform["roles"]) + check_roadmap(roadmap, registry)
    if problems:
        raise ValueError("\n".join(problems))
    decisions = root / "docs" / "decisions.md"
    return Context(
        registry=registry,
        platform=platform,
        stack=stack,
        catalog=catalog,
        decisions=decisions.read_text(encoding="utf-8") if decisions.is_file() else "",
        releases=releases,
        health=health,
        roadmap=roadmap,
        roadmap_facts=roadmap_facts,
    )


def build(
    root: Path,
    out: Path,
    registry: Mapping[str, Any],
    stack: Sequence[Mapping[str, Any]] | None = None,
    catalog: Mapping[str, Any] | None = None,
    releases: Mapping[str, Sequence[Mapping[str, Any]]] | None = None,
    health: Mapping[str, Mapping[str, Any]] | None = None,
    roadmap_facts: Mapping[str, Mapping[str, Any]] | None = None,
) -> list[Path]:
    ctx = context(root, registry, stack, catalog, releases, health, roadmap_facts)
    site_url = SITE_URL
    if out.exists():
        shutil.rmtree(out)
    written = []
    for source in sources(root):
        relative = source.relative_to(root).as_posix()
        target = out / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(source.read_text(encoding="utf-8"), ctx, relative), encoding="utf-8")
        written.append(target)
    extra = out.parent / "extra"  # files copied as they are into the site (scripts/finish_site.py)
    extra.mkdir(parents=True, exist_ok=True)
    # The feed is always written: a build whose releases could not be read (a preview without a
    # token, over GitHub's rate limit) publishes an empty feed rather than none.
    (extra / "releases.xml").write_text(releases_feed(ctx, site_url), encoding="utf-8")
    if ctx.roadmap:
        (extra / "roadmap.json").write_text(roadmap_json(ctx), encoding="utf-8")
    # What the site was built from, for the Quarto site's builder (``python -m docsite build``).
    data = {
        "registry": registry,
        "catalog": catalog,
        "stack": stack,
        "releases": releases,
        "health": health,
        "roadmap_facts": roadmap_facts,
    }
    (out.parent / "data.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return written


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registry", type=Path, help="a repos.json (default: CoreForge's on main, else at the pinned commit)")
    parser.add_argument("--catalog", type=Path, help="a catalog.json (default: the hub's on main; skipped if unreachable)")
    parser.add_argument("--stack", type=Path, help="the results of scripts/collect_stack.py, for the Versions page")
    parser.add_argument("--releases", type=Path, help="a releases.json (default: GitHub's API; skipped if unreachable)")
    parser.add_argument("--health", type=Path, help="a health.json (default: GitHub's API; skipped if unreachable)")
    parser.add_argument("--roadmap-facts", type=Path, help="a JSON of the roadmap's file and pr conditions (default: GitHub's API)")
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "pages")
    args = parser.parse_args(argv)
    if args.registry:
        registry = json.loads(args.registry.read_text(encoding="utf-8"))
    else:
        # The registry on CoreForge's main, as scripts/collect_stack.py and CoreForge's daily audit
        # read it: a release of CoreForge can only list the repositories registered before it, so the
        # pinned commit's registry lags every new book, case site or forge. The pinned commit is the
        # fallback when main cannot be read.
        try:
            registry = fetch_registry("main")
        except NETWORK_ERRORS as exc:
            print(f"warning: the registry on main was not read ({exc}); using the pinned commit's", file=sys.stderr)
            registry = fetch_registry(coreforge_commit(ROOT / "requirements-site.txt"))
    if args.catalog:
        catalog: dict[str, Any] | None = json.loads(args.catalog.read_text(encoding="utf-8"))
    else:
        try:
            catalog = _fetch_json(CATALOG_URL)
        except NETWORK_ERRORS as exc:  # the shelf then falls back to the registry's order
            print(f"warning: the hub's catalog was not read ({exc})", file=sys.stderr)
            catalog = None
        else:
            add_case_lists(catalog)
    stack = json.loads(args.stack.read_text(encoding="utf-8")) if args.stack else None
    if args.releases:
        releases = json.loads(args.releases.read_text(encoding="utf-8"))
    else:
        releases = fetch_releases(registry, os.environ.get("GITHUB_TOKEN")) or None
    if args.health:
        health = json.loads(args.health.read_text(encoding="utf-8"))
    else:
        # Read every repository the site shows as active: the catalog can publish a book or case
        # site the registry still calls pending, and its light would otherwise stay grey.
        health = fetch_health(shown_registry(registry, catalog), os.environ.get("GITHUB_TOKEN")) or None
    if args.roadmap_facts:
        facts = json.loads(args.roadmap_facts.read_text(encoding="utf-8"))
    else:
        facts = fetch_roadmap_facts(load_roadmap(ROOT / "roadmap.toml"), registry["owner"], os.environ.get("GITHUB_TOKEN"))
    try:
        written = build(ROOT, args.out, registry, stack, catalog, releases, health, facts)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"wrote {len(written)} pages into {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
