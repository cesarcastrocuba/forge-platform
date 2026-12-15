"""Add the platform's own layout to the exported DesignForge site theme (Makefile ``site``).

``assets/platform.css`` (the platform's own pictures: the stack of layers, the shelf of books, the
testing matrix, the roadmap board...) is appended to the theme's ``site.css``. Everything the
product sites share (hero, cards, doors, buttons, search, Copy buttons, icons) comes from
DesignForge (``DF-DEC-005``).
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def extend(theme: Path, assets: Path = ROOT / "assets") -> None:
    css = theme / "site.css"
    css.write_text(css.read_text(encoding="utf-8") + "\n" + (assets / "platform.css").read_text(encoding="utf-8"), encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("theme", type=Path, help="the folder written by `python -m designforge.sitetheme export`")
    args = parser.parse_args(argv)
    if not (args.theme / "site.css").is_file():
        print(f"theme_extras: {args.theme} has no site.css", file=sys.stderr)
        return 2
    extend(args.theme)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
