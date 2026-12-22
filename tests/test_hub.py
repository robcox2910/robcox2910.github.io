"""Tests for keeping the hub itself (home page, README, mkdocs nav) in step with series.yml."""

import shutil
from dataclasses import replace
from pathlib import Path

import pytest

import series.sync as sync_module
from series.config import SERIES_FILE, SITE_ROOT, SeriesError, load_series
from series.glossary import load_glossary, render_glossary_page
from series.sync import (
    GLOSSARY_PAGE,
    HUB_FILES,
    TUTORIALS_PAGE,
    _plan_hub,
    check_hub,
    main,
    render_home,
    render_property_page,
    render_tutorials_page,
)

SERIES = load_series()
ROOT = SERIES_FILE.parent
DRIFT = 1
FAILED = 2


def copy_hub(tmp_path: Path) -> Path:
    """Copy the hub's generated files into ``tmp_path`` and return it."""
    for name in HUB_FILES:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    return tmp_path


def test_committed_hub_matches_series_yml() -> None:
    """The committed home page, README blocks, CLAUDE.md standard and nav are fresh.

    If this fails, run ``uv run series hub`` and commit the result.
    """
    assert check_hub(ROOT, SERIES) == []


def test_hub_command_regenerates_stale_files(tmp_path: Path) -> None:
    """``series hub`` rewrites a stale index, README table and nav, and nothing else."""
    hub = copy_hub(tmp_path)
    (hub / "docs" / "index.md").write_text("# Old\n", encoding="utf-8")
    readme = (hub / "README.md").read_text(encoding="utf-8")
    (hub / "README.md").write_text(readme.replace("| PyKV |", "| PyKVOLD |"), encoding="utf-8")
    mkdocs = (hub / "mkdocs.yml").read_text(encoding="utf-8")
    (hub / "mkdocs.yml").write_text(mkdocs.replace("- PyKV:", "- Old:"), encoding="utf-8")
    assert sorted(check_hub(hub, SERIES)) == ["README.md", "docs/index.md", "mkdocs.yml"]
    assert main(["hub", "--root", str(hub)]) == 0
    assert check_hub(hub, SERIES) == []
    written = sorted(str(p.relative_to(hub)) for p in hub.rglob("*") if p.is_file())
    assert written == sorted(HUB_FILES)
    for name in HUB_FILES:
        assert (hub / name).read_text(encoding="utf-8") == (ROOT / name).read_text(encoding="utf-8")


def test_hub_check_reports_drift_and_writes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """``series hub --check`` exits 1 on drift and leaves the files alone."""
    hub = copy_hub(tmp_path)
    (hub / "docs" / "index.md").write_text("# Old\n", encoding="utf-8")
    assert main(["hub", "--check", "--root", str(hub)]) == DRIFT
    assert "hub: drift in docs/index.md" in capsys.readouterr().out
    assert (hub / "docs" / "index.md").read_text(encoding="utf-8") == "# Old\n"
    shutil.copyfile(ROOT / "docs" / "index.md", hub / "docs" / "index.md")
    assert main(["hub", "--check", "--root", str(hub)]) == 0


def test_hub_blocks_have_no_current_project(tmp_path: Path) -> None:
    """The hub is not a project, so nothing is bold or marked "you are here"."""
    hub = copy_hub(tmp_path)
    main(["hub", "--root", str(hub)])
    readme = (hub / "README.md").read_text(encoding="utf-8")
    assert "| **" not in readme
    assert "You are here" not in (hub / "mkdocs.yml").read_text(encoding="utf-8")


def test_home_count_comes_from_series_yml() -> None:
    """The project count is worked out from series.yml, never a written-out number."""
    assert f"A series of {len(SERIES)} projects" in render_home(SERIES)
    assert "A series of 3 projects" in render_home(SERIES[:3])


def test_ungrouped_project_is_an_error() -> None:
    """A project missing from HOME_GROUPS is an error that says how to fix it."""
    newcomer = replace(SERIES[0], name="PyNew", repo="pynew", folder="pynew")
    with pytest.raises(SeriesError, match=r"pynew.*HOME_GROUPS"):
        render_home([*SERIES, newcomer])


def test_hub_command_reports_ungrouped_project(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """``series hub`` exits 2 with the message instead of a traceback."""
    newcomer = replace(SERIES[0], name="PyNew", repo="pynew", folder="pynew")
    monkeypatch.setattr(sync_module, "load_series", lambda: [*SERIES, newcomer])
    assert main(["hub", "--root", str(copy_hub(tmp_path))]) == FAILED
    assert "pynew" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("name", "content", "message"),
    [
        ("CLAUDE.md", "# No markers\n", "standard:start"),
        ("mkdocs.yml", None, "needs both mkdocs.yml and CLAUDE.md"),
    ],
)
def test_hub_command_reports_a_broken_hub(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    name: str,
    content: str | None,
    message: str,
) -> None:
    """A hub file without its markers, or missing, is an error rather than a guess."""
    hub = copy_hub(tmp_path)
    if content is None:
        (hub / name).unlink()
    else:
        (hub / name).write_text(content, encoding="utf-8")
    assert main(["hub", "--root", str(hub)]) == FAILED
    assert message in capsys.readouterr().err


def test_hub_command_reports_up_to_date(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A fresh hub is left alone and says so."""
    hub = copy_hub(tmp_path)
    assert main(["hub", "--root", str(hub)]) == 0
    assert "hub: up to date" in capsys.readouterr().out


def test_property_page_lists_every_project_in_order() -> None:
    """Each project links to its property-testing page, then its property, in series.yml order."""
    page = render_property_page(SERIES)
    position = 0
    for project in SERIES:
        entry = f"[{project.name}]({SITE_ROOT}/{project.repo}/property-testing/)"
        found = page.find(entry, position)
        assert found >= position, f"{project.name} is missing or out of order"
        position = found + len(entry)
        found = page.find(project.property, position)
        assert found >= position, f"{project.name}'s property does not follow its link"
        position = found + len(project.property)


def test_property_page_has_front_matter() -> None:
    """The property page has a title and description, like every page in the series."""
    page = render_property_page(SERIES)
    assert page.startswith('---\ntitle: "Property Testing"\ndescription: "')
    assert "\n---\n\n# Property Testing\n" in page


def test_hub_plan_includes_property_page(tmp_path: Path) -> None:
    """An empty hub (just mkdocs.yml and CLAUDE.md) is planned a property-testing page."""
    for name in ("mkdocs.yml", "CLAUDE.md"):
        shutil.copyfile(ROOT / name, tmp_path / name)
    plan = _plan_hub(tmp_path, SERIES)
    assert plan["docs/property-testing.md"] == render_property_page(SERIES)


@pytest.mark.parametrize(
    "bad", ["# Heading", "- item", "> quote", "* bold*", "<b>x</b>", "| a |", "two\nlines", "  "]
)
def test_property_page_rejects_markdown_in_a_one_liner(bad: str) -> None:
    """A property that starts with markdown syntax, or spans lines, is an error."""
    with pytest.raises(SeriesError, match="property"):
        render_property_page([replace(SERIES[0], property=bad)])


def test_property_page_accepts_inline_code_and_prose() -> None:
    """Backticks, brackets and colons inside a sentence are fine."""
    ok = "`find` returns [every] match: always."
    assert ok in render_property_page([replace(SERIES[0], property=ok)])


def _tutorial_url(project_name: str) -> str:
    """Return the tutorial address of the project called ``project_name``."""
    by_name = {p.name: p for p in SERIES}
    return f"{by_name[project_name].site_url}tutorial/"


def test_tutorials_page_is_a_hub_file() -> None:
    """The tutorials page is generated and drift-checked like the other hub pages."""
    assert TUTORIALS_PAGE == "docs/tutorials.md"
    assert TUTORIALS_PAGE in HUB_FILES


def test_tutorials_page_drift_is_reported(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """``series hub --check`` spots a stale tutorials page, and ``series hub`` fixes it."""
    hub = copy_hub(tmp_path)
    (hub / TUTORIALS_PAGE).write_text("# Old\n", encoding="utf-8")
    assert main(["hub", "--check", "--root", str(hub)]) == DRIFT
    assert f"hub: drift in {TUTORIALS_PAGE}" in capsys.readouterr().out
    assert main(["hub", "--root", str(hub)]) == 0
    assert (hub / TUTORIALS_PAGE).read_text(encoding="utf-8") == render_tutorials_page(SERIES)


def test_tutorials_page_lists_every_project_in_order() -> None:
    """Each project links to its tutorial, with its line and step count, in series.yml order."""
    page = render_tutorials_page(SERIES)
    position = 0
    for project in SERIES:
        entry = f"### [{project.name}]({project.site_url}tutorial/)"
        found = page.find(entry, position)
        assert found >= position, f"{project.name} is missing or out of order"
        position = found + len(entry)
        line = f"You'll build {project.tutorial}"
        found = page.find(line, position)
        assert found >= position, f"{project.name}'s tutorial line does not follow its link"
        position = found + len(line)
        steps = f"{project.tutorial_steps} steps"
        found = page.find(steps, position)
        assert found >= position, f"{project.name}'s step count does not follow its line"


def test_tutorials_page_links_what_each_project_builds_on() -> None:
    """Every ``builds_on`` name links to that project's tutorial, and nothing else does."""
    page = render_tutorials_page(SERIES)
    for project in SERIES:
        if not project.builds_on:
            continue
        links = ", ".join(f"[{name}]({_tutorial_url(name)})" for name in project.builds_on)
        assert f"Builds on: {links}." in page, project.name
    assert page.count("Builds on:") == sum(1 for p in SERIES if p.builds_on)


def test_tutorials_page_uses_home_groups() -> None:
    """The page is grouped like the home page, so the two read the same way."""
    page = render_tutorials_page(SERIES)
    for title, _ in sync_module.HOME_GROUPS:
        assert f"\n## {title}\n" in page


def test_tutorials_page_has_front_matter() -> None:
    """The tutorials page has a title and description, like every page in the series."""
    page = render_tutorials_page(SERIES)
    assert page.startswith('---\ntitle: "Build It Yourself"\ndescription: "')
    assert "\n---\n\n# Build It Yourself\n" in page


def test_tutorials_page_says_one_step_not_one_steps() -> None:
    """A one-step tutorial reads "1 step", not "1 steps"."""
    page = render_tutorials_page([replace(SERIES[0], tutorial_steps=1)])
    assert "1 step." in page
    assert "1 steps" not in page


def test_tutorials_page_rejects_ungrouped_project() -> None:
    """Like the home page, a project missing from HOME_GROUPS is an error."""
    newcomer = replace(SERIES[0], name="PyNew", repo="pynew", folder="pynew")
    with pytest.raises(SeriesError, match=r"pynew.*HOME_GROUPS"):
        render_tutorials_page([*SERIES, newcomer])


def test_home_page_offers_pyos_in_the_browser_first() -> None:
    """The try-it button comes before the reasons, so a new reader can play at once."""
    home = render_home(SERIES)
    assert home.index("/py-os/try/") < home.index("## Why Build It Yourself?")


def test_home_page_links_the_tutorials_page() -> None:
    """The home page's How to Start section points at the tutorials page."""
    home = render_home(SERIES)
    start = home.index("## How to Start")
    end = home.index("\n## ", start + 1)
    assert "(tutorials.md)" in home[start:end]


def test_mkdocs_nav_lists_tutorials_after_home() -> None:
    """The tutorials page sits in the site nav straight after Home."""
    mkdocs = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    assert "  - Home: index.md\n  - Build It Yourself: tutorials.md\n" in mkdocs


def test_glossary_page_is_a_hub_file() -> None:
    """The glossary page is generated and drift-checked like the other hub pages."""
    assert GLOSSARY_PAGE == "docs/glossary.md"
    assert GLOSSARY_PAGE in HUB_FILES


def test_glossary_page_drift_is_reported(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """``series hub --check`` spots a stale glossary, and ``series hub`` rebuilds it."""
    hub = copy_hub(tmp_path)
    (hub / GLOSSARY_PAGE).write_text("# Old\n", encoding="utf-8")
    assert main(["hub", "--check", "--root", str(hub)]) == DRIFT
    assert f"hub: drift in {GLOSSARY_PAGE}" in capsys.readouterr().out
    assert main(["hub", "--root", str(hub)]) == 0
    expected = render_glossary_page(load_glossary(series=SERIES), SERIES)
    assert (hub / GLOSSARY_PAGE).read_text(encoding="utf-8") == expected


def test_hub_command_reports_a_broken_glossary(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A glossary that fails its checks stops ``series hub`` with the message."""
    bad = tmp_path / "glossary.yml"
    bad.write_text("terms: nope\n", encoding="utf-8")
    monkeypatch.setattr(sync_module, "GLOSSARY_FILE", bad)
    assert main(["hub", "--root", str(copy_hub(tmp_path / "hub"))]) == FAILED
    assert "terms" in capsys.readouterr().err


def test_home_page_links_the_glossary() -> None:
    """The home page's How to Start section points at the glossary."""
    home = render_home(SERIES)
    start = home.index("## How to Start")
    end = home.index("\n## ", start + 1)
    assert "(glossary.md)" in home[start:end]


def test_tutorials_intro_links_the_glossary() -> None:
    """The tutorials page's intro, before the first group, points at the glossary."""
    page = render_tutorials_page(SERIES)
    assert "(glossary.md)" in page[: page.index("\n## ")]


def test_mkdocs_nav_lists_glossary_after_tutorials() -> None:
    """The glossary sits in the site nav straight after Build It Yourself."""
    mkdocs = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    assert "  - Build It Yourself: tutorials.md\n  - Glossary: glossary.md\n" in mkdocs
