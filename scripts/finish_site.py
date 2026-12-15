"""Finish the built site: the releases feed.

Runs after CoreForge's docs-site generator (Makefile ``site``) on its output folder: copies the
files ``scripts/build_pages.py`` left in ``build/extra`` (the Atom feed ``releases.xml``) and
announces the feed in every page's ``<head>``. The search index and the "not found" page come from
the generator itself (CoreForge ``CF-DEC-014``).
"""

from __future__ import annotations

import argparse
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEED_LINK = '<link rel="alternate" type="application/atom+xml" title="Forge Platform releases" href="releases.xml">'


def finish(out: Path, extra: Path) -> list[Path]:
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
    return written


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("out", type=Path, help="the site built by coreforge-docsite")
    parser.add_argument("--extra", type=Path, default=ROOT / "build" / "extra")
    args = parser.parse_args(argv)
    if not (args.out / "index.html").is_file():
        print(f"finish_site: {args.out} has no index.html", file=sys.stderr)
        return 2
    written = finish(args.out, args.extra)
    print(f"finish_site: {len(written)} file(s) in {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
