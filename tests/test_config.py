"""Tests for loading the series list from series.yml."""

import tomllib
from pathlib import Path

import pytest

from series.config import (
    MAX_CARD_WORDS,
    MAX_TUTORIAL_WORDS,
    SERIES_FILE,
    Project,
    SeriesError,
    load_series,
)

EXPECTED_COUNT = 19
EXPECTED_NAMES = [
    "PyOS",
    "Pebble",
    "PyDB",
    "PyKV",
    "PyDocDB",
    "PyGraphDB",
    "PyTSDB",
    "PyVecDB",
    "PyColDB",
    "PyCrypt",
    "PyNet",
    "PyWeb",
    "PyGit",
    "PySearch",
    "PyMQ",
    "PyLLM",
    "PyScheduler",
    "PyCPU",
    "PyStack",
]
VALID_STEPS = 3
VALID_ENTRY = """\
  - name: {name}
    repo: {name}
    folder: {name}
    package: {name}
    teaches: Things
    card: A friendly line about things.
    tutorial: a tiny thing that keeps things.
    tutorial_steps: 3
    property: Things stay put
    builds_on: {builds_on}
"""


def _write(tmp_path: Path, text: str) -> Path:
    """Write ``text`` to a temporary series file and return its path."""
    path = tmp_path / "series.yml"
    path.write_text(text, encoding="utf-8")
    return path


class TestRealSeries:
    """Checks on the real series.yml shipped in this repo."""

    def test_series_has_all_19_projects_in_order(self) -> None:
        """All 19 projects appear, PyStack last."""
        names = [p.name for p in load_series()]
        assert len(names) == EXPECTED_COUNT
        assert names == EXPECTED_NAMES

    def test_folder_and_repo_differ_for_pyos_and_pydocdb(self) -> None:
        """PyOS and PyDocDB have checkout folders that differ from their repo names."""
        by_name = {p.name: p for p in load_series()}
        assert (by_name["PyOS"].folder, by_name["PyOS"].repo) == ("os_learning", "py-os")
        assert (by_name["PyDocDB"].folder, by_name["PyDocDB"].repo) == ("pydocdb", "pydoc-db")

    def test_builds_on_names_exist_and_come_earlier(self) -> None:
        """Every builds_on name is a project listed earlier in the series."""
        seen: set[str] = set()
        for project in load_series():
            assert set(project.builds_on) <= seen
            seen.add(project.name)

    def test_site_url(self) -> None:
        """PyDB's site lives under the shared GitHub Pages address."""
        by_name = {p.name: p for p in load_series()}
        assert by_name["PyDB"].site_url == "https://robcox2910.github.io/pydb/"

    def test_every_card_is_short_and_ends_a_sentence(self) -> None:
        """Each real card line is one short sentence, ending with a full stop."""
        for project in load_series():
            assert project.card.endswith("."), project.name
            assert len(project.card.split()) <= MAX_CARD_WORDS, project.name

    def test_every_tutorial_line_is_short_and_ends_a_sentence(self) -> None:
        """Each real "You'll build" line is short and ends with a full stop."""
        for project in load_series():
            assert project.tutorial.endswith("."), project.name
            assert len(project.tutorial.split()) <= MAX_TUTORIAL_WORDS, project.name

    def test_every_project_has_tutorial_steps(self) -> None:
        """Each real project says how many steps its tutorial has."""
        for project in load_series():
            assert project.tutorial_steps > 0, project.name

    def test_github_url(self) -> None:
        """PyDocDB's GitHub address uses its repo name, not its folder."""
        by_name = {p.name: p for p in load_series()}
        assert by_name["PyDocDB"].github_url == "https://github.com/robcox2910/pydoc-db"


class TestValidation:
    """Checks that bad series files are rejected with a clear error."""

    def test_missing_field_raises_series_error(self, tmp_path: Path) -> None:
        """A project without a teaches line is rejected."""
        path = _write(tmp_path, "projects:\n  - name: A\n    repo: a\n")
        with pytest.raises(SeriesError, match="missing"):
            load_series(path)

    def test_property_field_required(self, tmp_path: Path) -> None:
        """A project without a property line is rejected, and the error names the field."""
        text = "projects:\n" + VALID_ENTRY.format(name="A", builds_on="[]").replace(
            "    property: Things stay put\n", ""
        )
        with pytest.raises(SeriesError, match="missing: property"):
            load_series(_write(tmp_path, text))

    def test_card_field_required(self, tmp_path: Path) -> None:
        """A project without a card line is rejected, so no new project can skip it."""
        text = "projects:\n" + VALID_ENTRY.format(name="A", builds_on="[]").replace(
            "    card: A friendly line about things.\n", ""
        )
        with pytest.raises(SeriesError, match="missing: card"):
            load_series(_write(tmp_path, text))

    def test_blank_card_raises_series_error(self, tmp_path: Path) -> None:
        """An empty card line is as bad as a missing one."""
        text = "projects:\n" + VALID_ENTRY.format(name="A", builds_on="[]").replace(
            "card: A friendly line about things.", 'card: "  "'
        )
        with pytest.raises(SeriesError, match="card"):
            load_series(_write(tmp_path, text))

    def test_long_card_raises_series_error(self, tmp_path: Path) -> None:
        """A card line longer than MAX_CARD_WORDS words is rejected: cards stay short."""
        long_line = " ".join(["word"] * (MAX_CARD_WORDS + 1)) + "."
        text = "projects:\n" + VALID_ENTRY.format(name="A", builds_on="[]").replace(
            "A friendly line about things.", long_line
        )
        with pytest.raises(SeriesError, match="words"):
            load_series(_write(tmp_path, text))

    def test_card_is_loaded(self, tmp_path: Path) -> None:
        """The card line is read into the project."""
        text = "projects:\n" + VALID_ENTRY.format(name="A", builds_on="[]")
        assert load_series(_write(tmp_path, text))[0].card == "A friendly line about things."

    @pytest.mark.parametrize("field", ["tutorial", "tutorial_steps"])
    def test_tutorial_fields_required(self, tmp_path: Path, field: str) -> None:
        """A project without its tutorial line or step count is rejected, naming the field."""
        lines = VALID_ENTRY.format(name="A", builds_on="[]").splitlines(keepends=True)
        text = "projects:\n" + "".join(
            line for line in lines if not line.strip().startswith(f"{field}:")
        )
        with pytest.raises(SeriesError, match=f"missing: {field}$"):
            load_series(_write(tmp_path, text))

    def test_blank_tutorial_raises_series_error(self, tmp_path: Path) -> None:
        """An empty tutorial line is as bad as a missing one."""
        text = "projects:\n" + VALID_ENTRY.format(name="A", builds_on="[]").replace(
            "tutorial: a tiny thing that keeps things.", 'tutorial: "  "'
        )
        with pytest.raises(SeriesError, match="empty tutorial line"):
            load_series(_write(tmp_path, text))

    def test_long_tutorial_raises_series_error(self, tmp_path: Path) -> None:
        """A tutorial line longer than MAX_TUTORIAL_WORDS words is rejected."""
        long_line = " ".join(["word"] * (MAX_TUTORIAL_WORDS + 1)) + "."
        text = "projects:\n" + VALID_ENTRY.format(name="A", builds_on="[]").replace(
            "a tiny thing that keeps things.", long_line
        )
        with pytest.raises(SeriesError, match="tutorial line over"):
            load_series(_write(tmp_path, text))

    @pytest.mark.parametrize("bad", ["0", "-2", "three", "true", "2.5", "null"])
    def test_bad_tutorial_steps_raises_series_error(self, tmp_path: Path, bad: str) -> None:
        """The step count must be a whole number of at least one."""
        text = "projects:\n" + VALID_ENTRY.format(name="A", builds_on="[]").replace(
            "tutorial_steps: 3", f"tutorial_steps: {bad}"
        )
        with pytest.raises(SeriesError, match="tutorial_steps"):
            load_series(_write(tmp_path, text))

    def test_tutorial_fields_are_loaded(self, tmp_path: Path) -> None:
        """The tutorial line and step count are read into the project."""
        text = "projects:\n" + VALID_ENTRY.format(name="A", builds_on="[]")
        project = load_series(_write(tmp_path, text))[0]
        assert project.tutorial == "a tiny thing that keeps things."
        assert project.tutorial_steps == VALID_STEPS

    def test_duplicate_name_raises_series_error(self, tmp_path: Path) -> None:
        """Two projects with the same name are rejected."""
        text = "projects:\n" + VALID_ENTRY.format(name="A", builds_on="[]") * 2
        with pytest.raises(SeriesError, match="duplicate"):
            load_series(_write(tmp_path, text))

    def test_duplicate_repo_raises_series_error(self, tmp_path: Path) -> None:
        """Two projects with the same repo are rejected."""
        first = VALID_ENTRY.format(name="A", builds_on="[]")
        second = VALID_ENTRY.format(name="B", builds_on="[]").replace("repo: B", "repo: A")
        with pytest.raises(SeriesError, match="duplicate"):
            load_series(_write(tmp_path, "projects:\n" + first + second))

    def test_unknown_builds_on_raises_series_error(self, tmp_path: Path) -> None:
        """A builds_on name that is not in the series is rejected."""
        text = "projects:\n" + VALID_ENTRY.format(name="A", builds_on="[Nope]")
        with pytest.raises(SeriesError, match="unknown"):
            load_series(_write(tmp_path, text))

    def test_builds_on_later_project_raises_series_error(self, tmp_path: Path) -> None:
        """A builds_on name that is listed later is rejected."""
        text = (
            "projects:\n"
            + VALID_ENTRY.format(name="A", builds_on="[B]")
            + VALID_ENTRY.format(name="B", builds_on="[]")
        )
        with pytest.raises(SeriesError, match="later"):
            load_series(_write(tmp_path, text))

    def test_bad_shape_raises_series_error(self, tmp_path: Path) -> None:
        """A file without a projects list is rejected."""
        with pytest.raises(SeriesError, match="projects"):
            load_series(_write(tmp_path, "nothing: here\n"))

    def test_non_mapping_project_raises_series_error(self, tmp_path: Path) -> None:
        """A project entry that is not a mapping is rejected."""
        with pytest.raises(SeriesError, match="mapping"):
            load_series(_write(tmp_path, "projects:\n  - just a string\n"))

    def test_project_is_frozen(self) -> None:
        """Projects cannot be changed after loading."""
        project = load_series()[0]
        assert isinstance(project, Project)
        with pytest.raises(AttributeError):
            project.name = "Other"  # pyright: ignore[reportAttributeAccessIssue]


def test_hub_does_not_depend_on_pip_audit() -> None:
    """pip-audit runs through ``uvx``, so the hub, like every repo, never depends on it."""
    pyproject = tomllib.loads((SERIES_FILE.parent / "pyproject.toml").read_text(encoding="utf-8"))
    groups = [*pyproject["dependency-groups"].values(), pyproject["project"]["dependencies"]]
    assert not [dep for group in groups for dep in group if dep.startswith("pip-audit")]
