"""Tests for the "What's Next" block that the sync puts at the end of every tutorial."""

from pathlib import Path

import pytest

import series.sync as sync_module
from series.blocks import BlockError, put_end_block
from series.config import SITE_ROOT, Project, load_series
from series.render import NEXT_END, NEXT_START, render_next_tutorial
from series.sync import SyncResult, _pr_body, apply_to_tree, check_tree

SERIES = load_series()
BY_REPO = {p.repo: p for p in SERIES}
PYOS, PEBBLE, PYKV, PYDOCDB = (BY_REPO[r] for r in ("py-os", "pebble-lang", "pykv", "pydoc-db"))
LAST = SERIES[-1]
TUTORIALS_URL = f"{SITE_ROOT}/tutorials/"
HEADING = "## What's Next"
START, END = "<!-- s -->", "<!-- e -->"
BODY = f"{HEADING}\n\nRead on."
TUTORIAL = (
    "# Build a Thing\n\n## Step 1: Start\n\n```python\nprint('hi')\n```\n\n"
    "## Make It Better\n\n- Try more.\n"
)


def tutorial_file(repo: Path, text: str = TUTORIAL) -> Path:
    """Write ``text`` as the repo's tutorial page and return its path."""
    page = repo / "docs" / "tutorial.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(text, encoding="utf-8")
    return page


class TestRenderNextTutorial:
    """The text of the block for each project."""

    def test_points_at_the_next_project_in_series_order(self) -> None:
        """PyKV's block sends the reader on to PyDocDB, the next project in series.yml."""
        body = render_next_tutorial(PYKV, SERIES)
        assert body.startswith(f"{HEADING}\n")
        link = f"Next tutorial: [{PYDOCDB.name}]({PYDOCDB.site_url}tutorial/)"
        assert f"{link}: you'll build {PYDOCDB.tutorial}" in body

    def test_first_project_points_at_the_second(self) -> None:
        """PyOS, first in the list, leads to Pebble."""
        body = render_next_tutorial(PYOS, SERIES)
        assert f"[{PEBBLE.name}]({PEBBLE.site_url}tutorial/)" in body

    def test_links_the_docs_home_and_the_tutorials_page(self) -> None:
        """Every block points at the project's own docs and the hub's tutorials page."""
        body = render_next_tutorial(PYKV, SERIES)
        assert f"[{PYKV.name} docs](index.md)" in body
        assert f"]({TUTORIALS_URL})" in body

    def test_last_project_says_the_series_is_finished(self) -> None:
        """The last project has no next tutorial, and links back to the tutorials and hub."""
        body = render_next_tutorial(LAST, SERIES)
        assert "Next tutorial" not in body
        assert "end of the series" in body
        assert f"]({TUTORIALS_URL})" in body
        assert f"]({SITE_ROOT}/)" in body
        assert f"[{LAST.name} docs](index.md)" in body

    @pytest.mark.parametrize("project", SERIES, ids=lambda p: p.repo)
    def test_has_one_heading_and_no_code(self, project: Project) -> None:
        """No code block (the tutorial tests read those) and exactly one heading."""
        body = render_next_tutorial(project, SERIES)
        assert "```" not in body
        assert "~~~" not in body
        assert body.count("\n#") == 0
        assert body.startswith(HEADING)

    def test_sentence_ends_with_one_full_stop(self) -> None:
        """The "you'll build" line ends with a single full stop."""
        body = render_next_tutorial(PYKV, SERIES)
        assert ".." not in body


class TestPutEndBlock:
    """Placing the block at the very end of a page."""

    def test_appends_after_the_last_section(self) -> None:
        """A page with no block gets it at the end, after one blank line."""
        text, removed = put_end_block(TUTORIAL, start=START, end=END, body=BODY, heading=HEADING)
        assert text == f"{TUTORIAL}\n{START}\n{BODY}\n{END}\n"
        assert removed == []

    def test_is_idempotent(self) -> None:
        """Putting the block in twice gives the same text as once."""
        once, _ = put_end_block(TUTORIAL, start=START, end=END, body=BODY, heading=HEADING)
        twice, removed = put_end_block(once, start=START, end=END, body=BODY, heading=HEADING)
        assert twice == once
        assert removed == []

    def test_refreshes_an_old_block(self) -> None:
        """A block from an earlier sync is replaced, not repeated."""
        old, _ = put_end_block(TUTORIAL, start=START, end=END, body="old", heading=HEADING)
        new, _ = put_end_block(old, start=START, end=END, body=BODY, heading=HEADING)
        assert new.count(START) == 1
        assert "old" not in new
        assert new.endswith(f"{BODY}\n{END}\n")

    def test_moves_a_block_that_is_not_last_to_the_end(self) -> None:
        """Something added after the block by hand ends up before it."""
        block = f"{START}\n{BODY}\n{END}"
        text = f"# T\n\n{block}\n\n## Later\n\nMore.\n"
        new, _ = put_end_block(text, start=START, end=END, body=BODY, heading=HEADING)
        assert new == f"# T\n\n## Later\n\nMore.\n\n{block}\n"

    def test_replaces_a_hand_written_whats_next(self) -> None:
        """A hand-written What's Next goes, so the page ends with exactly one."""
        text = f"{TUTORIAL}\n{HEADING}\n\nRead the concept pages.\n"
        new, removed = put_end_block(text, start=START, end=END, body=BODY, heading=HEADING)
        assert new.count(HEADING) == 1
        assert "Read the concept pages." not in new
        assert removed == [HEADING, "Read the concept pages."]
        assert new.endswith(f"{BODY}\n{END}\n")

    def test_replaces_a_whats_next_in_the_middle(self) -> None:
        """A What's Next before other sections goes; the sections after it stay."""
        text = "# T\n\n## What\N{RIGHT SINGLE QUOTATION MARK}s next?\n\nOld.\n\n## Make It Better\n\nTry.\n"
        new, removed = put_end_block(text, start=START, end=END, body=BODY, heading=HEADING)
        assert new == f"# T\n\n## Make It Better\n\nTry.\n\n{START}\n{BODY}\n{END}\n"
        assert removed == ["## What\N{RIGHT SINGLE QUOTATION MARK}s next?", "Old."]

    def test_leaves_headings_inside_code_alone(self) -> None:
        """A What's Next line inside a code fence is code, not a section."""
        text = f"# T\n\n```text\n{HEADING}\nnot a heading\n```\n"
        new, removed = put_end_block(text, start=START, end=END, body=BODY, heading=HEADING)
        assert new.startswith(text)
        assert removed == []

    def test_broken_markers_raise(self) -> None:
        """One marker without the other is an error, as for the README blocks."""
        with pytest.raises(BlockError):
            put_end_block(f"{TUTORIAL}{START}\n", start=START, end=END, body=BODY, heading=HEADING)


class TestSync:
    """The block as part of a sync and a check."""

    def test_sync_adds_the_block_and_is_idempotent(self, tmp_path: Path) -> None:
        """The sync writes the block into the tutorial once, and a second run is clean."""
        page = tutorial_file(tmp_path)
        assert "docs/tutorial.md" in apply_to_tree(tmp_path, PYKV, SERIES).changed
        text = page.read_text(encoding="utf-8")
        assert text.startswith(TUTORIAL)
        expected = f"{NEXT_START}\n{render_next_tutorial(PYKV, SERIES)}\n{NEXT_END}\n"
        assert text.endswith(expected)
        assert apply_to_tree(tmp_path, PYKV, SERIES).changed == []

    def test_sync_never_creates_a_missing_tutorial(self, tmp_path: Path) -> None:
        """No tutorial, no block: the missing page is reported by ``--check`` instead."""
        apply_to_tree(tmp_path, PYKV, SERIES)
        assert not (tmp_path / "docs" / "tutorial.md").exists()

    def test_check_reports_a_missing_or_stale_block(self, tmp_path: Path) -> None:
        """``check_tree`` lists the tutorial until the block is there and up to date."""
        page = tutorial_file(tmp_path)
        assert "docs/tutorial.md" in check_tree(tmp_path, PYKV, SERIES)
        apply_to_tree(tmp_path, PYKV, SERIES)
        assert "docs/tutorial.md" not in check_tree(tmp_path, PYKV, SERIES)
        stale = page.read_text(encoding="utf-8").replace("you'll build", "make")
        page.write_text(stale, encoding="utf-8")
        assert check_tree(tmp_path, PYKV, SERIES) == ["docs/tutorial.md"]

    def test_check_command_prints_the_tutorial_drift(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """``series sync --check`` names the tutorial when its block is missing."""

        def run(cmd: list[str], cwd: Path | None = None) -> str:  # noqa: ARG001
            if cmd[:3] == ["gh", "repo", "clone"]:
                dest = Path(cmd[4])
                dest.mkdir()
                apply_to_tree(dest, PYKV, SERIES)
                steps = "".join(f"## Step {n}: S\n\n" for n in range(1, PYKV.tutorial_steps + 1))
                tutorial_file(dest, f"# T\n\n{steps}## Make It Better\n")
            return ""

        monkeypatch.setattr(sync_module, "_run", run)
        assert sync_module._sync_one(PYKV, SERIES, tmp_path, check=True) is True
        out = capsys.readouterr().out
        assert out == "pykv: drift in docs/tutorial.md\n"

    def test_replaced_whats_next_is_listed_in_the_pr(self, tmp_path: Path) -> None:
        """A hand-written What's Next that the sync replaced is named in the PR body."""
        tutorial_file(tmp_path, f"{TUTORIAL}\n{HEADING}\n\nRead the concept pages.\n")
        result = apply_to_tree(tmp_path, PYKV, SERIES)
        assert result.replaced_tutorial_lines == [HEADING, "Read the concept pages."]
        body = _pr_body(result)
        assert "## Tutorial lines replaced by the What's Next block" in body
        assert "- `Read the concept pages.`" in body

    def test_pr_body_says_none_when_nothing_was_replaced(self) -> None:
        """With nothing replaced, the PR body says so."""
        body = _pr_body(SyncResult(changed=["docs/tutorial.md"]))
        section = body.split("## Tutorial lines replaced by the What's Next block", 1)[1]
        assert section.lstrip("\n").startswith("- none")
