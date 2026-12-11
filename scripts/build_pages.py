"""Write the Forge Platform site's Markdown pages into build/pages (PLAT-DEC-001).

The site's pages are the Markdown files of this repository. Three markers in them are filled in
here, so the lists never drift from the repositories they describe:

- ``<!-- products -->``: the forges, the hub and the template, from CoreForge's repository
  registry (``sdlc/repos.json``) plus the one-line role of each in ``platform.toml``;
- ``<!-- library -->``: the books and the case sites, from the same registry;
- ``<!-- versions -->``: the stack each repository uses next to the registry's ``stack``, from the
  results of ``scripts/collect_stack.py`` (``--stack``); without them the page says so;
- a fenced ``diagram`` block: drawn by DiagramForge as an SVG data URL, so a page needs no
  extra files.

The registry is read from the CoreForge commit pinned in ``requirements-site.txt`` (the same pin
that installs the site generator), so one line decides which registry the site shows. CoreForge's
docs-site generator then builds the site from ``build/pages`` (``site.toml``).

    python scripts/build_pages.py [--registry repos.json] [--stack build/stack.json] [--out build/pages]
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
from html import escape
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
PAGES = ("README.md", "CONTRIBUTING.md", "SECURITY.md", "STATUS.md", "CHANGELOG.md")
"""Root files that are site pages; every ``docs/*.md`` is one too."""

REGISTRY_URL = "https://raw.githubusercontent.com/cesarcastrocuba/coreforge/{commit}/sdlc/repos.json"
_PIN = re.compile(r"^coreforge\[site\] @ git\+https://github\.com/cesarcastrocuba/coreforge@([0-9a-f]{40})", re.MULTILINE)
_DIAGRAM = re.compile(r"^```diagram\n(.*?)^```\n", re.DOTALL | re.MULTILINE)

PRODUCT_KINDS = ("forge", "hub", "template")
STATUS_LABEL = {"active": "Active", "pending": "In preparation"}


def coreforge_commit(requirements: Path) -> str:
    """The CoreForge commit that ``requirements-site.txt`` pins."""

    match = _PIN.search(requirements.read_text(encoding="utf-8"))
    if not match:
        raise ValueError(f"{requirements}: no pinned coreforge[site] requirement")
    return match.group(1)


def fetch_registry(commit: str) -> dict[str, Any]:
    with urllib.request.urlopen(REGISTRY_URL.format(commit=commit), timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def _link(url: str | None, text: str) -> str:
    return f"[{text}]({url})" if url else "—"


def _repo_url(owner: str, name: str) -> str:
    return f"https://github.com/{owner}/{name}"


def products_table(registry: Mapping[str, Any], roles: Mapping[str, str]) -> str:
    """The forges, the hub and the template, in registry order, with their roles."""

    owner = registry["owner"]
    rows = ["| Product | What it does | Site | Repository | State |", "| --- | --- | --- | --- | --- |"]
    for repo in registry["repos"]:
        if repo["kind"] not in PRODUCT_KINDS:
            continue
        rows.append(
            f"| **{repo['title']}** | {roles[repo['name']]} | {_link(repo.get('site'), 'Site')} "
            f"| {_link(_repo_url(owner, repo['name']), repo['name'])} "
            f"| {STATUS_LABEL.get(repo.get('status', 'active'), repo.get('status', ''))} |"
        )
    return "\n".join(rows) + "\n"


def library_tables(registry: Mapping[str, Any]) -> str:
    """The books and the case sites, each with its reading site, repository and llms.txt."""

    owner = registry["owner"]
    parts = []
    for kind, heading in (("book", "Handbooks"), ("cases", "Case sites")):
        rows = [f"### {heading}", "", "| Title | Read | Repository | For assistants | State |",
                "| --- | --- | --- | --- | --- |"]
        for repo in registry["repos"]:
            if repo["kind"] != kind:
                continue
            site = repo.get("site")
            rows.append(
                f"| {repo['title']} | {_link(site, 'Site')} | {_link(_repo_url(owner, repo['name']), repo['name'])} "
                f"| {_link(site + 'llms.txt' if site else None, 'llms.txt')} "
                f"| {STATUS_LABEL.get(repo.get('status', 'active'), repo.get('status', ''))} |"
            )
        parts.append("\n".join(rows) + "\n")
    return "\n".join(parts)


def _versions(values: Sequence[str]) -> str:
    return ", ".join(values) if values else "—"


def _pinned(entry: Any) -> str:
    """A registry pin's version: ``{version, sha}`` since CoreForge 0.12.0, a bare string before."""

    return str(entry.get("version", "—")) if isinstance(entry, Mapping) else str(entry)


def _forges(found: Mapping[str, Sequence[str]]) -> str:
    return "; ".join(f"{name} {_versions(versions)}" for name, versions in sorted(found.items())) or "—"


def versions_tables(results: Sequence[Mapping[str, Any]] | None, registry: Mapping[str, Any]) -> str:
    """The registry's stack, then what each repository uses and where it differs."""

    if not results:
        return "> [!NOTE]\n> The versions were not collected for this build (`scripts/collect_stack.py`).\n"
    # The stack the check compared against (CoreForge's registry on main, scripts/collect_stack.py),
    # else the registry's.
    stack = results[0].get("data", {}).get("expected") or registry.get("stack", {})
    python = stack.get("python", {})
    lines = [
        "| Expected | Value |",
        "| --- | --- |",
        f"| Lowest Python a package supports | {python.get('minimum', '—')} |",
        f"| Python in CI | {python.get('ci', '—')} |",
        f"| Quarto | {stack.get('quarto', '—')} |",
        f"| uv | {stack.get('uv', '—')} |",
        f"| Runner | {stack.get('runner', '—')} |",
    ]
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
        matches = "Yes" if result.get("ok", not problems) else f"[{len(problems)} differences](#{name})"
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


def draw(source: str) -> str:
    """One DiagramForge YAML diagram as an ``<img>`` with an SVG data URL."""

    from diagramforge.layout import build_scene
    from diagramforge.model import parse_diagram
    from diagramforge.svg import scene_to_svg

    diagram = parse_diagram(source)
    svg = scene_to_svg(build_scene(diagram))
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    alt = getattr(diagram, "title", None) or "Diagram"
    return (
        f'<figure class="platform-diagram"><img src="data:image/svg+xml;base64,{data}" '
        f'alt="{escape(str(alt), quote=True)}" style="max-width:100%;height:auto"></figure>\n'
    )


def render(
    text: str,
    registry: Mapping[str, Any],
    roles: Mapping[str, str],
    stack: Sequence[Mapping[str, Any]] | None = None,
) -> str:
    text = text.replace("<!-- products -->", products_table(registry, roles))
    if "<!-- versions -->" in text:
        text = text.replace("<!-- versions -->", versions_tables(stack, registry))
    text = text.replace("<!-- library -->", library_tables(registry))
    return _DIAGRAM.sub(lambda match: draw(match.group(1)), text)


def check_roles(registry: Mapping[str, Any], roles: Mapping[str, str]) -> list[str]:
    """Every product in the registry has a role, and every role names a product."""

    names = {repo["name"] for repo in registry["repos"] if repo["kind"] in PRODUCT_KINDS}
    problems = [f"platform.toml: no role for {name}" for name in sorted(names - set(roles))]
    problems += [f"platform.toml: {name} is not a product in the registry" for name in sorted(set(roles) - names)]
    return problems


def sources(root: Path) -> list[Path]:
    return [root / name for name in PAGES] + sorted((root / "docs").glob("*.md"))


def build(
    root: Path, out: Path, registry: Mapping[str, Any], stack: Sequence[Mapping[str, Any]] | None = None
) -> list[Path]:
    roles = tomllib.loads((root / "platform.toml").read_text(encoding="utf-8"))["roles"]
    problems = check_roles(registry, roles)
    if problems:
        raise ValueError("\n".join(problems))
    if out.exists():
        shutil.rmtree(out)
    written = []
    for source in sources(root):
        target = out / source.relative_to(root)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(source.read_text(encoding="utf-8"), registry, roles, stack), encoding="utf-8")
        written.append(target)
    return written


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registry", type=Path, help="a repos.json (default: CoreForge's at the pinned commit)")
    parser.add_argument("--stack", type=Path, help="the results of scripts/collect_stack.py, for the Versions page")
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "pages")
    args = parser.parse_args(argv)
    if args.registry:
        registry = json.loads(args.registry.read_text(encoding="utf-8"))
    else:
        registry = fetch_registry(coreforge_commit(ROOT / "requirements-site.txt"))
    stack = json.loads(args.stack.read_text(encoding="utf-8")) if args.stack else None
    try:
        written = build(ROOT, args.out, registry, stack)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"wrote {len(written)} pages into {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
