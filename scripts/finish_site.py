"""Finish the built site: the search index, the "not found" page and the releases feed.

Runs after CoreForge's docs-site generator (Makefile ``site``) on its output folder:

- ``search.json``: every page split at its ``##`` sections (title, anchor, text), read by
  ``assets/search.js``, which the theme folder copies into the site;
- ``404.html``: the home page's header and footer around a "page not found" band, with a ``<base>``
  so that it works at any depth (GitHub Pages serves it for every missing path);
- the files ``scripts/build_pages.py`` left in ``build/extra`` (the Atom feed ``releases.xml``),
  announced in every page's ``<head>``.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from collections.abc import Sequence
from html import escape, unescape
from pathlib import Path

import tomllib

ROOT = Path(__file__).resolve().parent.parent
_MAIN = re.compile(r'<main id="content"[^>]*>(.*?)</main>', re.DOTALL)
_DROP = re.compile(r"<(script|style|svg|nav)\b.*?</\1>|<div class=\"fp-search\".*?</div></div>", re.DOTALL)
_H2 = re.compile(r'<h2 id="([^"]+)">(.*?)</h2>', re.DOTALL)
_TAGS = re.compile(r"<[^>]+>")
TEXT_LIMIT = 1200
"""Characters of text kept per section: enough to match on and to show a snippet."""


def _text(html: str) -> str:
    return " ".join(unescape(_TAGS.sub(" ", html)).split())


def page_sections(html: str) -> tuple[str, list[dict[str, str]]]:
    """A page's title and its sections: the part before the first ``##``, then one per ``##``."""

    title_match = re.search(r"<title>(.*?)</title>", html, re.DOTALL)
    title = unescape(title_match.group(1)).rsplit(" · ", 1)[0].strip() if title_match else ""
    main = _MAIN.search(html)
    body = _DROP.sub(" ", main.group(1) if main else "")
    parts = _H2.split(body)
    sections = [{"heading": "", "anchor": "", "text": _text(parts[0])[:TEXT_LIMIT]}]
    for index in range(1, len(parts) - 1, 3):
        anchor, heading, rest = parts[index], parts[index + 1], parts[index + 2]
        sections.append({"heading": _text(heading), "anchor": anchor, "text": _text(rest)[:TEXT_LIMIT]})
    return title, [section for section in sections if section["text"] or section["heading"]]


def search_index(out: Path) -> list[dict[str, str]]:
    entries = []
    for page in sorted(out.glob("*.html")):
        if page.name == "404.html":
            continue
        title, sections = page_sections(page.read_text(encoding="utf-8"))
        for section in sections:
            url = page.name + (f"#{section['anchor']}" if section["anchor"] else "")
            entries.append({"page": title, "url": url, "heading": section["heading"], "text": section["text"]})
    return entries


NOT_FOUND = """<section class="fp fp-hero"><div class="fp-hero-in"><div class="fp-hero-text">
<div class="fp-crumb"><a href="index.html">Home</a> / 404</div>
<h1>This page is not here</h1>
<p>The address may be old or mistyped. Search the site, or start from one of these pages.</p>
</div></div><div class="fp-search" role="search"><label class="fp-sr" for="fp-q">Search the site</label>
<input id="fp-q" type="search" placeholder="Search the site  /" autocomplete="off" hidden>
<div class="fp-search-out" aria-live="polite"></div></div><script src="search.js" defer></script></section>
<div class="fp fp-grid fp-grid-4 fp-lost">
<a class="fp-card fp-eng" href="index.html"><h3>Home</h3><p>What the platform is and where to start.</p></a>
<a class="fp-card fp-eng" href="get-started.html"><h3>Get started</h3><p>A book, a document or a diagram in five minutes.</p></a>
<a class="fp-card fp-eng" href="products.html"><h3>Products</h3><p>Every forge, what it does and its release.</p></a>
<a class="fp-card fp-eng" href="library.html"><h3>Library</h3><p>The handbooks and their worked cases.</p></a>
</div>
"""


def not_found_page(home: str, site_url: str) -> str:
    """The home page with its content replaced, a ``<base>`` and ``noindex``."""

    html = _MAIN.sub(lambda _: f'<main id="content" class="site-wrap site-main">\n{NOT_FOUND}</main>', home, count=1)
    html = re.sub(r"<title>.*?</title>", "<title>Page not found · Forge Platform</title>", html, count=1, flags=re.DOTALL)
    html = re.sub(r'<link rel="canonical"[^>]*>\n?', "", html)
    html = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", html, flags=re.DOTALL)
    html = html.replace(' aria-current="page"', "")
    head = f'<base href="{escape(site_url, quote=True)}">\n<meta name="robots" content="noindex">\n'
    return html.replace("<head>\n", "<head>\n" + head, 1) if "<head>\n" in html else html.replace("<head>", "<head>" + head, 1)


FEED_LINK = '<link rel="alternate" type="application/atom+xml" title="Forge Platform releases" href="releases.xml">'


def finish(out: Path, extra: Path, site_url: str) -> list[Path]:
    written = []
    has_feed = False
    if extra.is_dir():
        for path in sorted(extra.iterdir()):
            if path.is_file():
                shutil.copyfile(path, out / path.name)
                written.append(out / path.name)
                has_feed = has_feed or path.name == "releases.xml"
    if has_feed:
        for page in sorted(out.glob("*.html")):
            html = page.read_text(encoding="utf-8")
            if FEED_LINK not in html:
                page.write_text(html.replace("</head>", FEED_LINK + "\n</head>", 1), encoding="utf-8")
    (out / "search.json").write_text(json.dumps(search_index(out), ensure_ascii=False), encoding="utf-8")
    written.append(out / "search.json")
    home = out / "index.html"
    if home.is_file():
        (out / "404.html").write_text(not_found_page(home.read_text(encoding="utf-8"), site_url), encoding="utf-8")
        written.append(out / "404.html")
    return written


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("out", type=Path, help="the site built by coreforge-docsite")
    parser.add_argument("--extra", type=Path, default=ROOT / "build" / "extra")
    args = parser.parse_args(argv)
    if not (args.out / "index.html").is_file():
        print(f"finish_site: {args.out} has no index.html", file=sys.stderr)
        return 2
    site_url = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))["url"]
    written = finish(args.out, args.extra, site_url)
    print(f"finish_site: {len(written)} file(s) in {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
