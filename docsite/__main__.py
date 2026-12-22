"""``python -m docsite build|check|chrome [--out DIR]``.

``make pages`` gathers the facts first (CoreForge's registry, the hub's catalog, the releases,
the workflows and the stack of every repository) into ``build/data.json``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m docsite")
    parser.add_argument("command", choices=["build", "check", "chrome"])
    parser.add_argument(
        "--out", type=Path, default=None, help="the Quarto project (default: _docsite)"
    )
    parser.add_argument(
        "--data", type=Path, default=None, help="the facts (default: build/data.json)"
    )
    args = parser.parse_args(argv)
    from docsite import build

    out = (args.out or build.OUT).resolve()
    if args.command == "build":
        build.build_site(out, data=args.data or build.DATA)
        return 0
    if args.command == "chrome":
        print(f"chrome: {build.apply_chrome(out / '_site')} pages")
        return 0
    problems = build.check_site(out)
    for line in problems:
        print(line)
    print(f"{len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
