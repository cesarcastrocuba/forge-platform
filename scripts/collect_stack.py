"""Collect the technical stack of every active repository into build/stack.json.

For each active repository of CoreForge's registry, this makes a shallow clone and runs
CoreForge's stack check (``coreforge.stack.check_stack``), which reads ``pyproject.toml`` and the
GitHub workflows and compares them with the registry's ``stack`` section. The results, one
``coreforge.result/v1`` document per repository, go into one JSON file that
``scripts/build_pages.py --stack`` turns into the Versions page.

    python scripts/collect_stack.py [--registry repos.json] [--out build/stack.json]
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent


def collect(registry: Mapping[str, Any], workdir: Path) -> list[dict[str, Any]]:
    from coreforge.stack import check_stack

    owner = registry["owner"]
    results = []
    for repo in registry["repos"]:
        if repo.get("status", "active") != "active":
            continue
        clone = workdir / repo["name"]
        subprocess.run(
            ["git", "clone", "--quiet", "--depth", "1", f"https://github.com/{owner}/{repo['name']}", str(clone)],
            check=True,
        )
        results.append(check_stack(clone, registry, repo=repo["name"]).to_dict())
    return results


def main(argv: Sequence[str] | None = None) -> int:
    sys.path.insert(0, str(HERE))
    import build_pages

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registry", type=Path, help="a repos.json (default: CoreForge's at the pinned commit)")
    parser.add_argument("--out", type=Path, default=HERE.parent / "build" / "stack.json")
    args = parser.parse_args(argv)
    if args.registry:
        registry = json.loads(args.registry.read_text(encoding="utf-8"))
    else:
        registry = build_pages.fetch_registry(build_pages.coreforge_commit(build_pages.ROOT / "requirements-site.txt"))
    with tempfile.TemporaryDirectory() as workdir:
        results = collect(registry, Path(workdir))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    drift = sum(1 for result in results if not result.get("ok", True))
    print(f"stack of {len(results)} repositories in {args.out} ({drift} differ from the registry)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
