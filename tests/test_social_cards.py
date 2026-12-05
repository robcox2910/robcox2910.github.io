"""Tests for the series social cards: the plugin block, the layout file and the workflow."""

import re
import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml

from series.config import HUB_CARD_LABEL, Project, load_series
from series.render import (
    LAYOUT_FILE,
    TEMPLATES,
    THEME_START,
    Rendered,
    apply_mkdocs_blocks,
    render,
    render_hub,
)
from series.sync import HUB_FILES, apply_to_tree, check_hub, check_tree

SERIES = load_series()
ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "docs.yml"
MATERIAL_PIN = "9.8.*"
CARD_WIDTH = 1200
CARD_HEIGHT = 630
QUOTED = next(p for p in SERIES if '"' in p.card)
EXISTING_MKDOCS = "site_name: X\nsite_url: https://example.com/x/\nrepo_name: r\n"


class _MkdocsLoader(yaml.SafeLoader):
    """A safe loader that reads mkdocs tags such as ``!ENV`` as plain values."""


def _plain(loader: yaml.SafeLoader, _suffix: str, node: yaml.Node) -> object:
    """Read a tagged node as the value it would have without the tag."""
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node)
    return loader.construct_scalar(node)  # type: ignore[arg-type]


_MkdocsLoader.add_multi_constructor("!", _plain)  # pyright: ignore[reportUnknownMemberType]


def load_mkdocs(text: str) -> Any:
    """Parse an mkdocs.yml text, keeping tagged values as plain data."""
    return yaml.load(text, Loader=_MkdocsLoader)  # noqa: S506 - SafeLoader subclass


def copy_hub(tmp_path: Path) -> Path:
    """Copy the hub's generated files into ``tmp_path`` and return it."""
    for name in HUB_FILES:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    return tmp_path


def theme_block(rendered: Rendered) -> str:
    """Return the body of the rendered mkdocs theme block."""
    return next(e[3] for e in rendered.blocks["mkdocs.yml"] if e[1] == THEME_START)


def social_options(rendered: Rendered) -> dict[str, Any]:
    """Return the social plugin's settings from a rendered theme block."""
    return social_of(load_mkdocs(theme_block(rendered)))


def social_of(config: dict[str, Any]) -> dict[str, Any]:
    """Return the social plugin's settings from a parsed mkdocs config."""
    plugins: list[dict[str, Any] | str] = config["plugins"]
    return next(p["social"] for p in plugins if isinstance(p, dict) and "social" in p)


def project_render(project: Project, tmp_path: Path) -> Rendered:
    """Render ``project`` for a fake repo that already has an mkdocs.yml."""
    (tmp_path / "mkdocs.yml").write_text(EXISTING_MKDOCS, encoding="utf-8")
    return render(project, SERIES, tmp_path)


class TestPluginBlock:
    """Every theme block turns on the series card layout with that site's own words."""

    @pytest.mark.parametrize("project", SERIES, ids=lambda p: p.repo)
    def test_each_project_gets_its_own_card(self, project: Project, tmp_path: Path) -> None:
        """The card line from series.yml reaches the layout, with no hub label."""
        social = social_options(project_render(project, tmp_path))
        assert social["cards_layout_dir"] == "layouts"
        assert social["cards_layout"] == "series"
        assert social["cards_layout_options"] == {"card": project.card}

    def test_card_with_quotes_is_escaped(self, tmp_path: Path) -> None:
        """A card line holding double quotes is still valid YAML that reads back exactly."""
        rendered = project_render(QUOTED, tmp_path)
        assert '\\"' in theme_block(rendered)
        assert social_options(rendered)["cards_layout_options"]["card"] == QUOTED.card

    def test_cards_stay_behind_the_env_switch(self, tmp_path: Path) -> None:
        """Cards need cairo, so the plugin is only on when SOCIAL_CARDS is set."""
        assert "enabled: !ENV [SOCIAL_CARDS, false]" in theme_block(
            project_render(SERIES[0], tmp_path)
        )

    def test_hub_has_the_series_label_and_no_card(self) -> None:
        """The hub's home card shows the series label and its own description."""
        options = social_options(render_hub(SERIES))["cards_layout_options"]
        assert options == {"card": "", "label": HUB_CARD_LABEL}
        assert HUB_CARD_LABEL == "Build real software from scratch, one step at a time"

    def test_new_mkdocs_file_gets_the_card(self, tmp_path: Path) -> None:
        """A repo with no mkdocs.yml gets a whole file carrying its card line."""
        rendered = render(QUOTED, SERIES, tmp_path)
        social = social_of(load_mkdocs(rendered.files["mkdocs.yml"]))
        assert social["cards_layout_options"]["card"] == QUOTED.card

    def test_apply_is_idempotent_and_replaces_the_old_block(self, tmp_path: Path) -> None:
        """An old plugin block is replaced, and a second apply changes nothing."""
        old = (
            EXISTING_MKDOCS
            + "# theme:start\ntheme:\n  name: material\n"
            + "plugins:\n  - search\n# theme:end\n"
        )
        rendered = project_render(QUOTED, tmp_path)
        once = apply_mkdocs_blocks(old, rendered)
        assert apply_mkdocs_blocks(once, rendered) == once
        assert once.count("cards_layout: series") == 1


class TestLayoutFile:
    """``layouts/series.yml`` is owned by the sync, in every project and in the hub."""

    def test_every_project_gets_the_layout(self, tmp_path: Path) -> None:
        """The layout is an owned file, copied from the template."""
        rendered = render(SERIES[0], SERIES, tmp_path)
        template = (TEMPLATES / "layouts_series.yml").read_text(encoding="utf-8")
        assert rendered.files[LAYOUT_FILE] == template

    def test_layout_is_a_one_size_card(self) -> None:
        """The layout parses and draws a 1200 by 630 card with a web address line."""
        layout = yaml.safe_load((TEMPLATES / "layouts_series.yml").read_text(encoding="utf-8"))
        assert layout["size"] == {"width": CARD_WIDTH, "height": CARD_HEIGHT}
        assert layout["tags"]["og:image"] == "{{ image.url }}"

    def test_project_layout_drift_is_found_and_fixed(self, tmp_path: Path) -> None:
        """An edited layout shows up as drift and the apply puts it back."""
        apply_to_tree(tmp_path, SERIES[0], SERIES)
        (tmp_path / LAYOUT_FILE).write_text("size: {}\n", encoding="utf-8")
        assert LAYOUT_FILE in check_tree(tmp_path, SERIES[0], SERIES)
        apply_to_tree(tmp_path, SERIES[0], SERIES)
        assert check_tree(tmp_path, SERIES[0], SERIES) == []

    def test_hub_layout_is_a_hub_file(self) -> None:
        """The hub carries the same layout at its root, kept fresh by ``series hub``."""
        assert LAYOUT_FILE in HUB_FILES
        template = (TEMPLATES / "layouts_series.yml").read_text(encoding="utf-8")
        assert (ROOT / LAYOUT_FILE).read_text(encoding="utf-8") == template

    def test_hub_layout_drift_is_reported(self, tmp_path: Path) -> None:
        """A stale hub layout is drift."""
        hub = copy_hub(tmp_path)
        (hub / LAYOUT_FILE).write_text("size: {}\n", encoding="utf-8")
        assert check_hub(hub, SERIES) == [LAYOUT_FILE]


class TestWorkflow:
    """The shared docs workflow can draw the cards."""

    TEXT = WORKFLOW.read_text(encoding="utf-8")

    def test_material_is_new_enough_for_custom_layouts(self) -> None:
        """Custom card layouts need Material 9.7 or later."""
        workflow = yaml.safe_load(self.TEXT)
        assert workflow["env"]["MATERIAL_VERSION"] == MATERIAL_PIN
        assert '"mkdocs-material[imaging]==${MATERIAL_VERSION}"' in self.TEXT
        assert "9.6.*" not in self.TEXT

    def test_fonts_are_cached(self) -> None:
        """The card fonts and images are cached, keyed on Material and the layout."""
        steps: list[dict[str, Any]] = yaml.safe_load(self.TEXT)["jobs"]["build"]["steps"]
        cache = next(s for s in steps if str(s.get("uses", "")).startswith("actions/cache@"))
        assert cache["with"]["path"] == ".cache/plugin/social"
        key = cache["with"]["key"]
        assert re.search(r"hashFiles\('layouts/series\.yml'\)", key)
        assert "MATERIAL" in key

    def test_hub_ignores_the_cache_folder(self) -> None:
        """A local build with cards on leaves its cache out of git."""
        assert ".cache/" in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
