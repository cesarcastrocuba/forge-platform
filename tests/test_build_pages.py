"""Tests of scripts/build_pages.py, offline, with snapshots of CoreForge's registry and the hub's catalog."""

from __future__ import annotations

import importlib.util
import json
import re
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("build_pages", ROOT / "scripts" / "build_pages.py")
assert SPEC and SPEC.loader
build_pages = importlib.util.module_from_spec(SPEC)
sys.modules["build_pages"] = build_pages  # dataclasses look the module up
SPEC.loader.exec_module(build_pages)

REGISTRY = json.loads((ROOT / "tests" / "fixtures" / "repos.json").read_text(encoding="utf-8"))
PLATFORM = tomllib.loads((ROOT / "platform.toml").read_text(encoding="utf-8"))
ROLES = PLATFORM["roles"]
CATALOG = json.loads((ROOT / "tests" / "fixtures" / "catalog.json").read_text(encoding="utf-8"))
STACK = json.loads((ROOT / "tests" / "fixtures" / "stack.json").read_text(encoding="utf-8"))


def context(stack: object = STACK, catalog: object = CATALOG, decisions: str = "") -> object:
    return build_pages.Context(registry=REGISTRY, platform=PLATFORM, stack=stack, catalog=catalog, decisions=decisions)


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


def test_product_cards_list_forges_hub_and_template_with_their_versions() -> None:
    html = build_pages.products_html(context())
    assert "<h3>CoreForge</h3>" in html and "<h3>Handbook Hub</h3>" in html and "<h3>Handbook template</h3>" in html
    assert "Software Architecture Handbook" not in html
    assert "v0.12.1" in html  # CoreForge's release in the stack fixture
    assert "fp-card-planned" in html and "no release yet" in html  # MediaForge has no release
    # Chips from platform.toml: packs, never document types.
    assert "<span>pack learning</span>" in html and "<span>ADR</span>" not in html


def test_the_library_follows_the_catalog_series_order_with_case_sites() -> None:
    html = build_pages.library_html(context())
    trilogy = html.split("In preparation")[0]
    order = [trilogy.index(title) for title in ("Enterprise Architecture Handbook", "Solutions Architecture Handbook", "Software Architecture Handbook")]
    assert order == sorted(order)
    assert "Architecture trilogy · Book 1" in html and "Edition 6.1.3" in html
    assert "Enterprise architecture cases" in html
    assert "Security Architecture Handbook" in html and "In preparation" in html
    assert "CoreForge" not in html


def test_the_shelf_shows_only_the_first_series() -> None:
    html = build_pages.library_html(context(), limit=1)
    assert "Architecture trilogy" in html and "Security Architecture Handbook" not in html


def test_without_the_catalog_the_library_still_lists_every_book() -> None:
    html = build_pages.library_html(context(catalog=None))
    assert "Software Architecture Handbook" in html and "Book 1" not in html


def test_figures_count_the_registry() -> None:
    html = build_pages.figures_html(context())
    forges = sum(1 for repo in REGISTRY["repos"] if repo["kind"] == "forge")
    assert f"<b>{forges}</b><span>forges" in html
    assert f"<b>{len(REGISTRY['repos'])}</b><span>repositories in one registry" in html


def test_the_latest_decision_is_the_last_row() -> None:
    decisions = (
        "| PLAT-DEC-001 | Approved | Owner decision 2026-12-11: One home. More. |\n"
        "| PLAT-DEC-002 | Approved | Owner decision 2026-12-12, by card: One copy. More text. |\n"
    )
    assert build_pages.latest_decision(decisions) == ("PLAT-DEC-002", "Approved", "One copy.")
    assert build_pages.latest_decision("") is None


def test_the_cleanup_progress_counts_done_rows() -> None:
    roadmap = "## Extraction clean-up\n\n| Copy | To | By | State |\n| --- | --- | --- | --- |\n| a | b | c | Done (x) |\n| d | e | f | Open |\n"
    html = build_pages.cleanup_progress(roadmap)
    assert "<b>1</b>" in html and "of 2 copies deleted" in html and "width:50%" in html


def test_tiers_come_from_the_registry() -> None:
    html = build_pages.tiers_html(context())
    for tier in REGISTRY["tiers"]:
        assert f"reusable-{tier}.yml" in html


def test_layers_follow_the_registry_then_platform_toml() -> None:
    ctx = context()
    core = next(repo for repo in REGISTRY["repos"] if repo["name"] == "coreforge")
    assert ctx.layer(core) == "base"
    assert ctx.layer({**core, "layer": "look"}) == "look"
    html = build_pages.layers_html(ctx)
    assert html.index("Library and examples") < html.index("Products") < html.index("Look and diagrams")


def test_other_pages_leave_their_title_and_lead_to_the_shared_hero() -> None:
    page = build_pages.render("# Title\n\nA lead with `code`.\n\n## Body\n", context(), "docs/x.md")
    assert page.startswith("# Title\n\nA lead with `code`.")  # the template draws the page header


def test_the_home_hero_carries_the_stack_and_skips_github_only_text() -> None:
    source = (ROOT / "README.md").read_text(encoding="utf-8")
    page = build_pages.render(source, context(), "README.md")
    assert page.startswith('<section class="site-hero site-hero-home">') and "fp-map" in page
    assert '<a class="fp-node fp-node-core" href="https://cesarcastrocuba.github.io/coreforge/">' in page  # the base in the middle
    assert "EPUB" in page and "MP3" in page
    assert '<a class="site-btn" href="#choose-your-door">' in page
    assert "Start here" not in page and "<!-- site:skip -->" not in page
    assert 'id="choose-your-door"' in page


def test_diagram_blocks_are_drawn_as_svg_data_urls() -> None:
    source = (ROOT / "docs" / "architecture.md").read_text(encoding="utf-8")
    page = build_pages.render(source, context(), "docs/architecture.md")
    assert "```diagram" not in page
    assert re.search(r'<img src="data:image/svg\+xml;base64,[A-Za-z0-9+/=]+" alt="Readers find books', page)
    assert "fp-figure-narrow" in page  # the dependency matrix


def test_build_writes_every_page_with_markers_filled(tmp_path: Path) -> None:
    written = build_pages.build(ROOT, tmp_path, REGISTRY, STACK, CATALOG)
    names = {path.relative_to(tmp_path).as_posix() for path in written}
    assert {"README.md", "docs/products.md", "docs/library.md", "docs/architecture.md", "docs/delivery.md"} <= names
    for path in written:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"<!-- (doors|figures|shelf|latest|products|library|layers|cleanup-progress|tiers|stack-tiles|tools|versions) -->", text), path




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


def test_versions_show_the_releases_and_each_repository() -> None:
    text = build_pages.versions_tables(STACK, REGISTRY)
    assert "| `actions/checkout` | v7.0.1 |" in text and "| handbookforge | v0.29.0 |" in text
    assert "| coreforge | >=3.14 | 3.14 | — | — | ubuntu-24.04 | designforge v0.4.3 | 8 | ✓ Yes |" in text
    assert "[9 differences](#forge-platform)" in text
    assert "## Differences" in text and "### forge-platform" in text
    assert "designforge v0.4.1; the stack says v0.4.3 (`requirements-theme.txt`)" in text


def test_versions_without_results_say_so() -> None:
    assert "were not collected" in build_pages.versions_tables(None, REGISTRY)


def test_stack_tiles_and_tools() -> None:
    ctx = context()
    assert "<b>3.14</b>" in build_pages.stack_tiles(ctx) and "<b>0.13.14</b>" in build_pages.stack_tiles(ctx)
    with_tools = context(stack=[{**STACK[0], "data": {**STACK[0]["data"], "expected": {"tools": {"ruff": "0.17.7"}}}}])
    assert "| `ruff` | 0.17.7 |" in build_pages.tools_table(with_tools)
    assert "| `ruff` |" in build_pages.tools_table(context(stack=None))  # the pinned registry's
    bare = build_pages.Context(registry={"repos": [], "stack": {}}, platform=PLATFORM)
    assert "lists no tools yet" in build_pages.tools_table(bare)


def test_the_testing_table_lists_each_active_repository() -> None:
    table = build_pages.testing_table(context())
    row = table.split('<th scope="row">coreforge')[1].split("</tr>")[0]
    assert "forge · Base" in row and '<td class="fp-floor">85 %</td>' in row and 'title="Required">●' in row
    assert "◐ when it draws or publishes a site" in table  # the legend
    assert "no test types yet" in build_pages.testing_table(
        build_pages.Context(registry={"repos": []}, platform=PLATFORM)
    )


RELEASES = json.loads((ROOT / "tests" / "fixtures" / "releases.json").read_text(encoding="utf-8"))


def test_releases_group_the_latest_of_each_repository_and_skip_drafts() -> None:
    ctx = build_pages.Context(registry=REGISTRY, platform=PLATFORM, releases=RELEASES)
    html = build_pages.releases_html(ctx)
    assert html.index('<p class="site-eyebrow">Forges</p>') < html.index('<p class="site-eyebrow">Handbooks</p>')
    assert "releases/tag/v0.19.0" in html  # CoreForge's latest in the fixture
    draft = {"coreforge": [{"tag_name": "v9.9.9", "published_at": "2030-01-01", "draft": True}]}
    assert "v9.9.9" not in build_pages.releases_html(build_pages.Context(registry=REGISTRY, platform=PLATFORM, releases=draft))
    assert "were not read" in build_pages.releases_html(context())
    recent = build_pages.recent_releases(ctx)
    names = re.findall(r"<li><span>([^<]+)</span>", recent)
    assert len(names) == len(set(names)) <= 5  # one line per repository


ROADMAP = build_pages.load_roadmap(ROOT / "roadmap.toml")
NOW = build_pages.datetime(2026, 12, 17, 23, 0, tzinfo=build_pages.UTC)


def roadmap_context(items: object, releases: object = None, stack: object = STACK, facts: object = None) -> object:
    return build_pages.Context(
        registry=REGISTRY, platform=PLATFORM, stack=stack, catalog=CATALOG, releases=releases, roadmap=items, roadmap_facts=facts, now=NOW
    )


def _release(tag: str, day: str, assets: tuple[str, ...] = ()) -> dict[str, object]:
    return {"tag_name": tag, "published_at": f"{day}T10:00:00Z", "html_url": "u", "draft": False, "prerelease": False, "assets": list(assets)}


def test_every_roadmap_row_has_a_condition_the_build_can_check() -> None:
    assert build_pages.check_roadmap(ROADMAP, REGISTRY) == []
    bad = [{"work": "w", "repositories": "r"}, {"work": "w", "repositories": "r", "stage": "soon", "done": [{"kind": "release", "repo": "nowhere"}, {"kind": "vibes"}]}]
    problems = build_pages.check_roadmap(bad, REGISTRY)
    assert any("no `done` condition" in problem for problem in problems)
    assert any("stage must be" in problem for problem in problems)
    assert any("'nowhere' is not in CoreForge's registry" in problem for problem in problems)
    assert any("needs version or asset" in problem for problem in problems)
    assert any("unknown condition kind 'vibes'" in problem for problem in problems)


def test_a_row_is_done_when_every_condition_is_met_with_the_latest_date() -> None:
    item = {"work": "w", "repositories": "r", "done": [
        {"kind": "release", "repo": "coreforge", "version": "0.2.0"},
        {"kind": "release", "repo": "designforge", "version": "0.5.0"},
    ]}
    releases = {
        "coreforge": [_release("v0.3.0", "2026-12-12"), _release("v0.2.0", "2026-12-10"), _release("v0.1.0", "2026-12-01")],
        "designforge": [_release("v0.5.1", "2026-12-14"), {**_release("v0.6.0", "2026-12-13"), "prerelease": True}],
    }
    column, state, day = build_pages.roadmap_state(roadmap_context([item], releases), item)
    assert (column, day) == ("Done", "2026-12-14")  # CoreForge's first release at 0.2.0 or later is 2026-12-10
    assert state == "Done (2026-12-14): CoreForge 0.2.0, DesignForge 0.5.0."
    releases["designforge"] = [_release("v0.4.9", "2026-12-14")]
    column, state, _ = build_pages.roadmap_state(roadmap_context([item], releases), item)
    assert column == "In progress" and "1 of 2 done: CoreForge 0.2.0." in state and "Waiting for: DesignForge 0.5.0." in state


def test_a_release_condition_can_ask_for_an_asset_and_tags_with_prefixes() -> None:
    item = {"work": "w", "repositories": "r", "done": [
        {"kind": "release", "repo": "handbook-sample-01", "asset": "book.epub"},
        {"kind": "release", "repo": "handbooks-template", "version": "1.27.0"},
    ]}
    releases = {"handbook-sample-01": [_release("v0.7.0", "2026-12-10")], "handbooks-template": [_release("template-v1.27.0", "2026-12-18")]}
    column, state, _ = build_pages.roadmap_state(roadmap_context([item], releases), item)
    assert column == "In progress" and "an edition with `book.epub`" in state.split("Waiting for:")[1]
    releases["handbook-sample-01"].append(_release("v0.8.0", "2026-12-19", ("book.epub",)))
    assert build_pages.roadmap_state(roadmap_context([item], releases), item)[2] == "2026-12-19"


def test_pins_files_pull_requests_and_the_catalog() -> None:
    item = {"work": "w", "repositories": "r", "stage": "planned", "done": [
        {"kind": "pins", "forge": "designforge", "version": "0.4.0", "repos": ["coreforge"]},
        {"kind": "file", "repo": "docforge", "path": "tests/fixtures/diagrams", "exists": False},
        {"kind": "pr", "repo": "coreforge", "number": 99},
        {"kind": "catalog", "slug": "software-architecture-handbook", "version": "1.0.0"},
    ]}
    outcomes = build_pages.roadmap_outcomes(roadmap_context([item], facts={"files": {}, "prs": {}}), item)
    assert [outcome.met for outcome in outcomes] == [True, None, None, True]  # coreforge pins DesignForge v0.4.3
    facts = {"files": {"docforge:tests/fixtures/diagrams": True}, "prs": {"coreforge#99": {"merged_at": "2026-12-18T01:00:00Z"}}}
    outcomes = build_pages.roadmap_outcomes(roadmap_context([item], facts=facts), item)
    assert [outcome.met for outcome in outcomes] == [True, False, True, True] and outcomes[2].day == "2026-12-18"
    column = build_pages.roadmap_state(roadmap_context([item], facts=facts), item)[0]
    assert column == "In progress"  # started: a condition is met, so it leaves Planned
    nothing = {**item, "done": [item["done"][1]]}
    assert build_pages.roadmap_state(roadmap_context([nothing], facts=facts), nothing)[0] == "Planned"


def test_a_pull_request_closed_without_merging_blocks_its_row() -> None:
    item = {"work": "w", "repositories": "r", "done": [{"kind": "pr", "repo": "coreforge", "number": 28}]}
    facts = {"files": {}, "prs": {"coreforge#28": {"merged_at": None, "state": "closed"}}}
    column, state, _ = build_pages.roadmap_state(roadmap_context([item], facts=facts), item)
    assert column == "Blocked" and "closed without merging" in state and "roadmap.toml" in state
    open_pr = {"files": {}, "prs": {"coreforge#28": {"merged_at": None, "state": "open"}}}
    assert build_pages.roadmap_state(roadmap_context([item], facts=open_pr), item)[0] == "In progress"
    board = build_pages.roadmap_board(roadmap_context([item], facts=facts))
    assert "site-col-blocked" in board
    assert "site-col-blocked" not in build_pages.roadmap_board(roadmap_context([item], facts=open_pr))


def test_the_roadmap_is_published_as_json_with_each_rows_state() -> None:
    item = {"work": "w", "repositories": "DocForge", "done": [{"kind": "pr", "repo": "coreforge", "number": 9}]}
    facts = {"files": {}, "prs": {"coreforge#9": {"merged_at": "2026-12-18T01:00:00Z", "state": "closed"}}}
    data = json.loads(build_pages.roadmap_json(roadmap_context([item], facts=facts)))
    assert data["schema"] == "forge-platform.roadmap/1"
    assert data["rows"] == [{"work": "w", "repositories": "DocForge", "column": "Done",
                             "state": "Done (2026-12-18): CoreForge pull request 9 merged.", "day": "2026-12-18"}]
    open_pr = {"files": {}, "prs": {"coreforge#9": {"merged_at": None, "state": "open"}}}
    row = json.loads(build_pages.roadmap_json(roadmap_context([item], facts=open_pr)))["rows"][0]
    assert (row["column"], row["met"], row["total"]) == ("In progress", 0, 1)  # an open row counts its conditions


def test_products_follow_the_forges_menu_order() -> None:
    from designforge.sitechrome import FAMILY

    html = build_pages.products_html(context())
    titles = re.findall(r"<h3>(?:<[^>]+>)*([^<]+)</h3>", html)
    ranks = [build_pages.family_rank(context(), name) for name in ("coreforge", "handbooks-hub", "handbooks-template")]
    assert ranks == sorted(ranks) and ranks[-1] == len(FAMILY)
    assert titles.index("CoreForge") < titles.index("Handbook Hub") < titles.index("Handbook template")


def test_the_roadmap_board_and_the_decision_cards() -> None:
    board = build_pages.roadmap_board(roadmap_context(ROADMAP))
    assert "<header><b>In progress</b>" in board and "<header><b>Planned</b>" in board
    assert "<summary>Conditions</summary>" in board and 'class="site-bar"' in board
    assert "Not checked in this build" in board  # no releases in this context
    assert "2026-12-17 23:00 UTC" in board
    cards = build_pages.decisions_html((ROOT / "docs" / "decisions.md").read_text(encoding="utf-8"))
    ids = re.findall(r'id="(plat-dec-\d+)"', cards)
    assert ids[0] == "plat-dec-014" and ids == sorted(ids, reverse=True)
    # The preamble (owner decision or approval, its date and quote) is folded, not the headline.
    assert "<p class=\"fp-big\">Owner decision" not in cards and "<p class=\"fp-big\">Owner approval" not in cards


def test_the_home_links_the_engineering_pages() -> None:
    html = build_pages.engineering_html(context())
    for page in ("delivery", "testing", "documentation", "versions"):
        assert f'href="docs/{page}.md"' in html


HEALTH = json.loads((ROOT / "tests" / "fixtures" / "health.json").read_text(encoding="utf-8"))


def test_the_health_light_of_a_repository() -> None:
    run = {"name": "ci", "event": "push", "status": "completed", "conclusion": "success"}
    assert build_pages.health_state({"workflows": [run]}) == "green"
    assert build_pages.health_state({"workflows": [run, {**run, "name": "docs", "conclusion": "failure"}]}) == "red"
    assert build_pages.health_state({"workflows": [{**run, "status": "in_progress", "conclusion": None}]}) == "amber"
    assert build_pages.health_state(None) == "unknown"
    runs = [{**run, "conclusion": "success"}, {**run, "conclusion": "failure"}, {**run, "name": "pr", "event": "pull_request"}]
    assert build_pages.workflow_states(runs) == [{**{k: None for k in ("html_url", "created_at", "head_sha")}, **run}]


def test_the_run_building_the_site_does_not_light_its_own_repository() -> None:
    building = {"id": 7, "name": "pages", "event": "schedule", "status": "in_progress", "conclusion": None}
    before = {"id": 6, "name": "pages", "event": "schedule", "status": "completed", "conclusion": "success"}
    assert build_pages.health_state({"workflows": build_pages.workflow_states([building, before])}) == "amber"
    states = build_pages.workflow_states([building, before], skip_run="7")
    assert [run["conclusion"] for run in states] == ["success"]
    assert build_pages.health_state({"workflows": states}) == "green"


def test_health_tiles_strip_and_product_dots() -> None:
    ctx = build_pages.Context(registry=REGISTRY, platform=PLATFORM, health=HEALTH)
    tiles = build_pages.health_html(ctx)
    assert tiles.count('class="site-card fp-health ') == sum(1 for r in REGISTRY["repos"] if r.get("status", "active") == "active")
    assert "repositories with every workflow passing" in build_pages.health_strip(ctx)
    assert 'class="fp-dot fp-dot-' in build_pages.products_html(ctx)
    assert "fp-dot" not in build_pages.products_html(context())
    assert "were not read" in build_pages.health_html(context())


def test_the_releases_feed_is_atom() -> None:
    import xml.etree.ElementTree as ET

    ctx = build_pages.Context(registry=REGISTRY, platform=PLATFORM, releases=RELEASES)
    feed = ET.fromstring(build_pages.releases_feed(ctx, "https://example.org/site/"))
    entries = feed.findall("{http://www.w3.org/2005/Atom}entry")
    assert 0 < len(entries) <= 30
    assert feed.find("{http://www.w3.org/2005/Atom}title").text == "Forge Platform releases"


def test_install_lines_follow_the_registry() -> None:
    ctx = build_pages.Context(registry=REGISTRY, platform=PLATFORM)
    html = build_pages.render("# Title\n\nLead.\n\n<!-- install:diagramforge[pdf] -->\n", ctx, "docs/x.md")
    assert "site.js" not in html  # DesignForge's theme loads the site scripts
    sha = REGISTRY["stack"]["forges"]["diagramforge"]["sha"]
    assert f"diagramforge[pdf] @ git+https://github.com/cesarcastrocuba/diagramforge@{sha}" in html


def test_the_start_pages_get_paths_questions_and_terms() -> None:
    assert build_pages.paths_html().count('class="site-card fp-path"') == 3
    faq = build_pages.questions("## Using\n\n### Why?\n\nBecause.\n\n### How?\n\nLike this.\n")
    assert faq.count('<details class="site-card site-qa" markdown="1"><summary>') == 2 and "<summary>Why?</summary>" in faq
    glossary = build_pages.terms("Intro.\n\n**Pin**: A released\ncommit.\n\n**Forge**: A product.\n")
    assert '<div class="site-card fp-term" id="pin" markdown="1"><h3>Pin</h3>\n\nA released commit.' in glossary
    assert '<a href="#forge">Forge</a>' in glossary and glossary.startswith("Intro.")


def test_the_platform_css_adds_only_the_platform_pictures() -> None:
    css = (ROOT / "assets" / "platform.css").read_text(encoding="utf-8")
    assert ".fp-map" in css
    for shared in (".site-hero {", ".site-card {", ".site-btn {", ".site-toc {", ".site-qa {", "pre {", "fp-search"):
        assert shared not in css, shared  # DesignForge's components, not copied here
    assert not (ROOT / "assets" / "site.js").exists() and not (ROOT / "assets" / "icons.json").exists()


def test_a_book_the_catalog_lists_as_published_is_published_even_if_the_registry_says_pending() -> None:
    url = "https://cesarcastrocuba.github.io/handbook-detection-response/"
    entry = {"slug": "detection-response-handbook", "status": "published", "reading_url": url,
             "series": {"id": "security", "title": "Security trilogy", "position": 3},
             "latest_release": {"version": "1.0.0"}}
    catalog = {**CATALOG, "books": [*CATALOG["books"], entry]}
    html = build_pages.library_html(context(catalog=catalog))
    card = next(part for part in html.split("</article>") if "Detection and Incident Response Handbook" in part)
    card = card[card.rindex("<article"):]
    assert f'href="{url}"' in card
    assert "Edition 1.0.0" in card and "In preparation" not in card
    # Without the catalog entry the registry's pending state holds.
    assert url not in build_pages.library_html(context())


def _with_case_sites() -> dict:
    catalog = json.loads(json.dumps(CATALOG))
    catalog["schema_version"] = "1.4"
    catalog["case_sites"] = [
        {
            "slug": "docforge-security-architecture",
            "title": "Security architecture cases",
            "companion_of": "solutions-architecture-handbook",
            "site_url": "https://cesarcastrocuba.github.io/docforge-security-architecture/",
            "repository": "https://github.com/cesarcastrocuba/docforge-security-architecture",
            "status": "published",
            "latest_release": {"version": "1.0.2", "tag": "v1.0.2", "published_at": "2026-12-16",
                               "url": "https://github.com/cesarcastrocuba/docforge-security-architecture/releases/tag/v1.0.2"},
        }
    ]
    return catalog


def test_the_hub_catalog_names_the_published_case_sites() -> None:
    ctx = context(catalog=_with_case_sites())
    assert [site["name"] for site in ctx.case_sites()] == ["docforge-security-architecture"]
    figures = build_pages.figures_html(ctx)
    assert "<b>1</b><span>worked-case sites</span>" in figures
    html = build_pages.library_html(ctx)
    assert "Security architecture cases" in html and "Enterprise architecture cases" not in html


def test_without_case_sites_in_the_catalog_the_registry_names_them() -> None:
    names = {site["name"] for site in context().case_sites()}
    assert "docforge-enterprise-architecture" in names


def _catalog_with_a_new_series() -> dict:
    book = {
        "slug": "data-governance-handbook",
        "title": "Data Governance Handbook",
        "reading_url": "https://cesarcastrocuba.github.io/handbook-data-governance/",
        "status": "published",
        "latest_release": {"version": "1.0.2", "assets": {"pdf": "x", "epub": "y"}},
        "series": {"id": "data", "title": "Data trilogy", "position": 1},
    }
    case = {"slug": "docforge-data-governance", "title": "Data governance cases", "companion_of": "data-governance-handbook",
            "site_url": "https://cesarcastrocuba.github.io/docforge-data-governance/", "status": "published"}
    return {**CATALOG, "books": [*CATALOG["books"], book], "case_sites": [*CATALOG.get("case_sites", []), case]}


def test_the_library_lists_every_book_of_the_catalog_even_one_the_registry_lacks() -> None:
    ctx = context(catalog=_catalog_with_a_new_series())
    assert "handbook-data-governance" not in {repo["name"] for repo in REGISTRY["repos"]}
    html = build_pages.library_html(ctx)
    assert "Data trilogy" in html and "Data Governance Handbook" in html and "Data governance cases" in html
    assert "the complete list of published books" in html  # the hub is named as the library of record
    shelf = build_pages.library_html(ctx, limit=1)
    assert "Also in the library" in shelf and "Data trilogy" in shelf
    assert "handbooks published in 2 series" in build_pages.figures_html(ctx)


def test_a_catalog_asset_condition_covers_every_published_book() -> None:
    item = {"work": "w", "repositories": "r", "done": [{"kind": "catalog", "asset": "epub"}]}
    outcome = build_pages.roadmap_outcomes(roadmap_context([item]), item)[0]
    assert outcome.met is False and "missing" in outcome.label  # the fixture books carry no epub
    books = [{**book, "status": "published", "latest_release": {"version": "1", "assets": {"epub": "e"}}} for book in CATALOG["books"]]
    ctx = roadmap_context([item])
    ctx.catalog = {**CATALOG, "books": books}
    assert build_pages.roadmap_outcomes(ctx, item)[0].met is True
    assert build_pages.check_roadmap([item], REGISTRY) == []


def test_a_release_summary_is_the_first_item_of_its_notes() -> None:
    body = "### Added\n\n- Registry: the three books (`a`,\n  `b`), released.\n- Another item."
    assert build_pages.release_summary(body) == "Registry: the three books (`a`, `b`), released."
    assert build_pages.release_summary("") == ""
    long = build_pages.release_summary("word " * 80)
    assert long.endswith("…") and len(long) <= 160


def test_every_diagram_shows_its_yaml_and_a_full_screen_button() -> None:
    source = (ROOT / "docs" / "architecture.md").read_text(encoding="utf-8")
    page = build_pages.render(source, context(), "docs/architecture.md")
    assert page.count("data-site-full") == page.count("<figure") == page.count('class="site-figure platform-diagram')
    assert page.count('<pre class="site-figure-code">') == page.count("<figure")


def test_the_decisions_table_has_topics_a_filter_and_folded_rationale() -> None:
    source = (ROOT / "docs" / "decisions.md").read_text(encoding="utf-8")
    html = build_pages.decisions_html(source, PLATFORM["decision_topics"])
    rows = re.findall(r'<details class="site-dec-row" id="(plat-dec-\d+)" data-filter-value="([^"]+)"', html)
    assert rows and all(topic != "Other" for _, topic in rows)  # every decision has its topic
    assert f'aria-pressed="true">All · {len(rows)}</button>' in html
    assert "<strong>Why:</strong>" in html
    assert [ident for ident, _, _ in build_pages.latest_decisions(source, 3)] == ["PLAT-DEC-014", "PLAT-DEC-013", "PLAT-DEC-012"]


def test_the_home_shelf_puts_every_series_on_one_line() -> None:
    html = build_pages.shelf_html(context(catalog=_catalog_with_a_new_series()))
    assert html.count('class="site-card fp-series-row"') == 2
    assert "Architecture trilogy" in html and "Data trilogy" in html and "Every book, download" in html


def test_latest_releases_show_the_time_and_what_changed() -> None:
    release = {"tag_name": "v1.0.0", "published_at": "2026-12-29T12:34:24Z", "html_url": "u", "summary": "Adds `x`."}
    ctx = build_pages.Context(registry=REGISTRY, platform=PLATFORM, catalog=CATALOG, releases={"coreforge": [release]})
    html = build_pages.recent_releases(ctx)
    assert "2026-12-29 12:34" in html and "<code>x</code>" in html


def test_home_covers_carry_the_book_short_name() -> None:
    html = build_pages.shelf_html(context(catalog=_catalog_with_a_new_series()))
    assert re.search(r'<b aria-hidden="true">[A-Z]{2,4}</b>', html)
    assert build_pages.book_initials(context(), {"name": "x", "title": "Detection and Incident Response Handbook"}) == "DIR"


def test_the_home_lists_the_last_decisions_in_a_small_table() -> None:
    ctx = context()
    ctx.decisions = (ROOT / "docs" / "decisions.md").read_text(encoding="utf-8")
    html = build_pages._latest_grid(ctx, "")
    assert '<table class="fp-dec-mini">' in html and html.count("<tr><td>") == 3
    assert 'href="docs/decisions.md#plat-dec-013"' in html


def test_a_cut_off_github_answer_is_a_warning_not_a_crash(monkeypatch) -> None:
    import http.client
    import io

    class CutOff(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def read(self, *args):
            raise http.client.IncompleteRead(b"x", 5)

    monkeypatch.setattr(build_pages.urllib.request, "urlopen", lambda *a, **k: CutOff())
    assert build_pages.fetch_health({"owner": "o", "repos": [{"name": "a"}]}, None) == {}


def test_each_case_document_lists_its_cases(monkeypatch) -> None:
    catalog = json.loads(json.dumps(CATALOG))
    book = catalog["books"][0]
    sites = catalog["case_sites"] = [
        {"slug": "cases-x", "title": "X cases", "companion_of": book["slug"], "status": "published",
         "site_url": "https://x/", "repository": "https://github.com/o/cases-x"}
    ]
    monkeypatch.setattr(
        build_pages,
        "_fetch_json",
        lambda url: {"cases": [
            {"title": "Case one", "summary": "S", "url": "https://elsewhere/site/one/index.html"},
            {"title": "Case two", "slug": "two"},
        ]},
    )
    for site in sites:
        site.setdefault("repository", "https://github.com/o/r")
    build_pages.add_case_lists(catalog)
    published = [site for site in sites if site.get("status") == "published"]
    assert published and all(len(site["cases"]) == 2 for site in published)
    # The catalog's site wins over the address written in the index.
    assert [case["url"] for case in published[0]["cases"]] == ["https://x/site/one/index.html", "https://x/site/two/index.html"]
    html = build_pages.case_documents_html(context(catalog=catalog))
    assert '<ol class="fp-case-list">' in html and ">Case one</a>" in html and "2 cases" in html


def test_generated_release_notes_lose_the_author_and_link() -> None:
    body = "## What's Changed\n* fix: corrections from the review by @someone in https://github.com/o/r/pull/3\n"
    assert build_pages.release_summary(body) == "Corrections from the review"


def test_a_new_pin_is_not_shown_as_what_changed() -> None:
    release = {"tag_name": "v1.0.2", "published_at": "2026-12-29T16:39:00Z", "html_url": "u", "summary": "Pin DocForge v0.15.2"}
    ctx = build_pages.Context(registry=REGISTRY, platform=PLATFORM, catalog=CATALOG, releases={"coreforge": [release]})
    assert "Pin DocForge" not in build_pages.recent_releases(ctx)


def test_health_reads_the_repositories_the_catalog_publishes() -> None:
    registry = {"owner": "o", "repos": [{"name": "cases-x", "kind": "cases", "status": "pending"}, {"name": "f", "kind": "forge"}]}
    catalog = {"case_sites": [{"slug": "cases-x", "status": "published", "site_url": "https://o.github.io/cases-x/"}]}
    shown = build_pages.shown_registry(registry, catalog)
    assert [repo.get("status", "active") for repo in shown["repos"]] == ["active", "active"]
    assert build_pages.shown_registry(registry, None)["repos"][0]["status"] == "pending"


def test_the_unfinished_runs_of_the_commit_being_built_give_way() -> None:
    runs = [
        {"id": 3, "name": "ci", "event": "push", "status": "in_progress", "conclusion": None, "head_sha": "new"},
        {"id": 2, "name": "ci", "event": "push", "status": "completed", "conclusion": "success", "head_sha": "old"},
    ]
    states = build_pages.workflow_states(runs, skip_sha="new")
    assert [(s["status"], s["head_sha"]) for s in states] == [("completed", "old")]
    assert build_pages.workflow_states(runs)[0]["status"] == "in_progress"
