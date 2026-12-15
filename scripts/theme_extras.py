"""Add the platform's own parts to the exported DesignForge site theme (Makefile ``site``).

- ``assets/platform.css`` is appended to the theme's ``site.css``;
- ``assets/site.js`` (search in the header, copy buttons on code) is copied next to it;
- the icons of ``assets/icons.json`` (Bootstrap Icons, MIT, see NOTICE.md) are added to the theme's
  ``theme.json``, so ``site.toml`` pages and the search button can use them.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def extend(theme: Path, assets: Path = ROOT / "assets") -> None:
    css = theme / "site.css"
    css.write_text(css.read_text(encoding="utf-8") + "\n" + (assets / "platform.css").read_text(encoding="utf-8"), encoding="utf-8")
    shutil.copyfile(assets / "site.js", theme / "site.js")
    manifest = theme / "theme.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    icons = json.loads((assets / "icons.json").read_text(encoding="utf-8"))
    data["icons"] = {**icons, **data.get("icons", {})}  # the theme's own icons win
    manifest.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("theme", type=Path, help="the folder written by `python -m designforge.sitetheme export`")
    args = parser.parse_args(argv)
    if not (args.theme / "theme.json").is_file():
        print(f"theme_extras: {args.theme} has no theme.json", file=sys.stderr)
        return 2
    extend(args.theme)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
