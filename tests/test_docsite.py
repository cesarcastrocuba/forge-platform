"""Tests of the site builder (docsite), offline, from the fixtures of the page builder's tests."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "tests" / "fixtures"

pytest.importorskip("designforge.quartosite")
from docsite import build


@pytest.fixture(scope="module")
def site(tmp_path_factory: pytest.TempPathFactory) -> Path:
    base = tmp_path_factory.mktemp("platform")
    data = base / "data.json"
    data.write_text(
        json.dumps(
            {
                "registry": json.loads(
                    (FIXTURES / "repos.json").read_text(encoding="utf-8")
                ),
                "catalog": json.loads(
                    (FIXTURES / "catalog.json").read_text(encoding="utf-8")
                ),
                "stack": json.loads(
                    (FIXTURES / "stack.json").read_text(encoding="utf-8")
                ),
                "releases": json.loads(
                    (FIXTURES / "releases.json").read_text(encoding="utf-8")
                ),
                "health": json.loads(
                    (FIXTURES / "health.json").read_text(encoding="utf-8")
                ),
                "roadmap_facts": {},
            }
        ),
        encoding="utf-8",
    )
    out = base / "_docsite"
    build.build_site(out, data=data, log=lambda _: None)
    return out


def test_every_link_resolves_and_every_page_is_on_the_site(site: Path) -> None:
    problems = [
        p
        for p in build.check_site(site)
        if not p.startswith(("roadmap.json", "releases.xml"))
    ]
    assert problems == []


def test_every_page_of_the_map_is_written(site: Path) -> None:
    pages = [*build.SOURCES.values(), *(target for target, _ in build.CUTS.values())]
    pages += [build.WHICH, build.CASES, build.REGISTRY, build.LICENCES]
    for page in pages:
        assert (site / page).is_file(), page
    forges = sorted(
        p.stem
        for p in (site / "products").glob("*.qmd")
        if p.stem != "index"
    )
    assert forges == [
        "assistforge",
        "coreforge",
        "designforge",
        "diagramforge",
        "docforge",
        "handbookforge",
        "mediaforge",
    ]


def test_every_menu_page_exists(site: Path) -> None:
    config = (site / "_quarto.yml").read_text(encoding="utf-8")
    for href in set(re.findall(r'"href": "([^"]+\.qmd)"', config)):
        assert (site / href).is_file(), href


def test_markers_are_filled_and_cut_sections_leave_their_page(site: Path) -> None:
    for page in site.rglob("*.qmd"):
        assert not re.search(r"<!-- [a-z-]+ -->", page.read_text(encoding="utf-8")), (
            page
        )
    overview = (site / "get-started" / "index.qmd").read_text(encoding="utf-8")
    assert "## Before you start" not in overview
    before = (site / "get-started" / "before-you-start.qmd").read_text(encoding="utf-8")
    assert "Python 3.14" in before and (
        "| Tool | Version |" in before or "stack.tools" in before
    )
    assert "## Study products" not in (site / "products" / "index.qmd").read_text(
        encoding="utf-8"
    )


def test_html_links_of_the_markers_point_at_site_pages(site: Path) -> None:
    home = (site / "index.qmd").read_text(encoding="utf-8")
    assert 'href="docs/' not in home and 'href="STATUS.md' not in home
    assert 'href="engineering/architecture.html"' in home


def test_every_old_address_sends_the_reader_on(site: Path) -> None:
    for old in (
        "get-started.html",
        "products.html",
        "architecture.html",
        "versions.html",
        "roadmap.html",
        "status.html",
    ):
        text = (site / old).read_text(encoding="utf-8")
        assert 'http-equiv="refresh"' in text, old
    moved = (site / "get-started.html").read_text(encoding="utf-8")
    assert "get-started/before-you-start.html" in moved
    assert not (site / "contributing.html").exists()  # the same address on the new site


def test_a_product_page_is_read_from_the_registry(site: Path) -> None:
    page = (site / "products" / "diagramforge.qmd").read_text(encoding="utf-8")
    assert re.search(
        r"diagramforge @ git\+https://github.com/cesarcastrocuba/diagramforge@[0-9a-f]{40}",
        page,
    )
    assert "## How it fits" in page and "pins" in page
    assert "## Description" in page and "## Features" in page and "- **Diagrams as YAML**:" in page
    assert 'class="fp fp-glance"' in page and "Coverage floor" in page


def test_llms_lists_the_sections(site: Path) -> None:
    text = (site / "llms.txt").read_text(encoding="utf-8")
    for section in (
        "## Start",
        "## Products",
        "## Library",
        "## Engineering",
        "## Project",
    ):
        assert section in text


def test_engineering_and_project_pages_open_with_a_description(site: Path) -> None:
    for page in ("engineering/testing.qmd", "engineering/registry.qmd", "project/roadmap.qmd", "project/licences.qmd"):
        assert "## Description {#description}" in (site / page).read_text(encoding="utf-8"), page


def test_the_study_products_are_a_section_of_handbookforge(site: Path) -> None:
    page = (site / "products" / "handbookforge.qmd").read_text(encoding="utf-8")
    assert "## Study products {#study}" in page and "Final exam" in page
    assert not (site / "products" / "study-products.qmd").exists()
    assert "Study products from the books" not in (site / "products" / "index.qmd").read_text(encoding="utf-8")
    moved = (site / "products" / "study-products.html").read_text(encoding="utf-8")
    assert "products/handbookforge.html#study" in moved


def test_worked_cases_are_documents_by_series(site: Path) -> None:
    page = (site / "library" / "cases.qmd").read_text(encoding="utf-8")
    assert 'class="fp-case-doc"' in page and "Open the cases" in page


def test_every_page_opens_with_a_sentence(site: Path) -> None:
    """Search engines and readers see a page's first paragraph: never a list item or a date."""
    for page in site.rglob("*.qmd"):
        match = re.search(r"^description: ['\"]?(.+)$", page.read_text(encoding="utf-8"), re.MULTILINE)
        if match:
            text = match.group(1)
            assert not re.match(r"\d|\*\*|Updated", text), (page, text)
