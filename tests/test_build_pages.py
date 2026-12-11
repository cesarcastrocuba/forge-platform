"""Tests of scripts/build_pages.py, offline, with a snapshot of CoreForge's registry."""

from __future__ import annotations

import importlib.util
import json
import re
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("build_pages", ROOT / "scripts" / "build_pages.py")
assert SPEC and SPEC.loader
build_pages = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_pages)

REGISTRY = json.loads((ROOT / "tests" / "fixtures" / "repos.json").read_text(encoding="utf-8"))
ROLES = tomllib.loads((ROOT / "platform.toml").read_text(encoding="utf-8"))["roles"]


def test_every_product_has_a_role_and_every_role_a_product() -> None:
    assert build_pages.check_roles(REGISTRY, ROLES) == []


def test_a_missing_role_is_reported() -> None:
    roles = dict(ROLES)
    roles.pop("coreforge")
    roles["nowhere"] = "x"
    assert build_pages.check_roles(REGISTRY, roles) == [
        "platform.toml: no role for coreforge",
        "platform.toml: nowhere is not a product in the registry",
    ]


def test_products_list_forges_hub_and_template_only() -> None:
    table = build_pages.products_table(REGISTRY, ROLES)
    assert "**CoreForge**" in table and "**Handbook Hub**" in table and "**Handbook template**" in table
    assert "Software Architecture Handbook" not in table
    assert "| — |" in table  # the template has no site


def test_library_lists_books_and_cases_with_their_llms_txt() -> None:
    text = build_pages.library_tables(REGISTRY)
    assert "### Handbooks" in text and "### Case sites" in text
    assert "https://cesarcastrocuba.github.io/handbook-software-architecture/llms.txt" in text
    assert "| Security Architecture Handbook | — |" in text and "In preparation" in text
    assert "CoreForge" not in text


def test_diagram_blocks_are_drawn_as_svg_data_urls() -> None:
    source = (ROOT / "docs" / "architecture.md").read_text(encoding="utf-8")
    page = build_pages.render(source, REGISTRY, ROLES)
    assert "```diagram" not in page
    assert re.search(r'<img src="data:image/svg\+xml;base64,[A-Za-z0-9+/=]+" alt="How the forges', page)


def test_build_writes_every_page_with_markers_filled(tmp_path: Path) -> None:
    written = build_pages.build(ROOT, tmp_path, REGISTRY)
    names = {path.relative_to(tmp_path).as_posix() for path in written}
    assert {"README.md", "docs/products.md", "docs/library.md", "docs/architecture.md"} <= names
    for path in written:
        assert "<!-- products -->" not in path.read_text(encoding="utf-8")
        assert "<!-- library -->" not in path.read_text(encoding="utf-8")


def test_site_toml_lists_every_built_page() -> None:
    site = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))
    listed = {page["source"] for page in site["pages"]}
    expected = {"build/pages/" + path.relative_to(ROOT).as_posix() for path in build_pages.sources(ROOT)}
    assert listed == expected


def test_the_pin_names_one_coreforge_commit() -> None:
    assert re.fullmatch(r"[0-9a-f]{40}", build_pages.coreforge_commit(ROOT / "requirements-site.txt"))


def test_a_requirements_file_without_the_pin_is_refused(tmp_path: Path) -> None:
    file = tmp_path / "requirements-site.txt"
    file.write_text("coreforge\n", encoding="utf-8")
    with pytest.raises(ValueError):
        build_pages.coreforge_commit(file)


def test_relative_links_point_to_site_pages() -> None:
    """Pages are built from build/pages, so a relative link to any other file would break."""

    pages = {path.resolve() for path in build_pages.sources(ROOT)}
    for source in build_pages.sources(ROOT):
        for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", source.read_text(encoding="utf-8")):
            if "://" in target:
                continue
            assert (source.parent / target).resolve() in pages, f"{source.name}: {target}"


STACK = json.loads((ROOT / "tests" / "fixtures" / "stack.json").read_text(encoding="utf-8"))


def test_versions_show_the_expected_stack_and_each_repository() -> None:
    text = build_pages.versions_tables(STACK, REGISTRY)
    assert "| Python in CI | 3.14 |" in text and "| uv | 0.13.14 |" in text
    assert "| `actions/checkout` | v7.0.1 |" in text and "| handbookforge | v0.29.0 |" in text
    assert "| coreforge | >=3.14 | 3.14 | — | — | ubuntu-24.04 | designforge v0.4.3 | 8 | Yes |" in text
    assert "| coreforge v0.12.1; handbookforge v0.29.0 |" in text
    assert "[9 differences](#forge-platform)" in text
    assert "## Differences" in text and "### forge-platform" in text
    assert "designforge v0.4.1; the stack says v0.4.3 (`requirements-theme.txt`)" in text


def test_versions_read_a_registry_from_before_coreforge_0_12() -> None:
    registry = {"stack": {"python": {"minimum": "3.11", "ci": "3.12"}, "actions": {"actions/checkout": "v7.0.1"}}}
    text = build_pages.versions_tables([{"ok": True, "problems": [], "data": {"repo": "x", "found": {}}}], registry)
    assert "| `actions/checkout` | v7.0.1 |" in text and "| x | — | — | — | — | — | — | 0 | Yes |" in text


def test_versions_without_results_say_so() -> None:
    assert "were not collected" in build_pages.versions_tables(None, REGISTRY)


def test_the_versions_marker_is_filled_only_on_its_page() -> None:
    page = build_pages.render("<!-- versions -->", REGISTRY, ROLES, STACK)
    assert "| Repository | Package Python |" in page
