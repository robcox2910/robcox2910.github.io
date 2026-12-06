"""Tests for the accessibility fixes the theme override page carries to every site."""

import re

import pytest

from series.render import ACCESSIBILITY_TEMPLATE, TEMPLATES, overrides_main

PAGE = overrides_main()
STYLE = PAGE[PAGE.index("<style>") : PAGE.index("</style>")]

# Material's own code-block backgrounds (mkdocs-material 9.8, as pinned in docs.yml):
# light ("default") is #f5f5f5; dark ("slate") is hsla(225deg, 15%, 18%), which is #272a35.
LIGHT_CODE_BG = "#f5f5f5"
DARK_CODE_BG = "#272a35"
# WCAG 2.2 AA asks for 4.5:1 for normal-sized text (1.4.3 Contrast, Minimum).
AA_NORMAL_TEXT = 4.5
LIGHT_VARIABLES = (
    "--md-code-hl-comment-color",
    "--md-code-hl-operator-color",
    "--md-code-hl-punctuation-color",
    "--md-code-hl-generic-color",
    "--md-code-hl-variable-color",
)
DARK_VARIABLES = ("--md-code-hl-number-color", "--md-code-hl-constant-color")
SRGB_KNEE = 0.04045
HEX_PAIR = 2
FULL_CHANNEL = 255


def _channel(value: int) -> float:
    """Return one sRGB channel as linear light, as WCAG defines it."""
    c = value / FULL_CHANNEL
    return c / 12.92 if c <= SRGB_KNEE else ((c + 0.055) / 1.055) ** 2.4


def _luminance(colour: str) -> float:
    """Return the relative luminance of a ``#rrggbb`` colour."""
    digits = colour.lstrip("#")
    red, green, blue = (_channel(int(digits[i : i + HEX_PAIR], 16)) for i in (0, 2, 4))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(first: str, second: str) -> float:
    """Return the WCAG contrast ratio between two ``#rrggbb`` colours."""
    light, dark = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def _scheme_value(scheme: str, variable: str) -> str:
    """Return the colour the override sets for ``variable`` in one palette scheme."""
    block = re.search(rf'\[data-md-color-scheme="{scheme}"\]\s*\{{([^}}]*)\}}', STYLE)
    assert block, f"no rules for the {scheme} scheme"
    value = re.search(rf"{variable}:\s*(#[0-9a-fA-F]{{6}})", block.group(1))
    assert value, f"{variable} is not set for the {scheme} scheme"
    return value.group(1)


class TestContrastHelper:
    """The contrast helper agrees with the WCAG formula's known answers."""

    def test_black_on_white_is_twenty_one(self) -> None:
        """Black on white is the largest ratio there is, 21 to 1."""
        assert contrast("#000000", "#ffffff") == pytest.approx(21)

    def test_material_comment_grey_falls_short(self) -> None:
        """Material's own light comment grey is just under 4.5 to 1, which is the bug."""
        assert contrast("#717171", LIGHT_CODE_BG) < AA_NORMAL_TEXT


class TestCodeColours:
    """Every code colour the page changes is readable on its code background."""

    @pytest.mark.parametrize("variable", LIGHT_VARIABLES)
    def test_light_code_colours_pass_aa(self, variable: str) -> None:
        """Comments, operators and the other greys pass AA on light code blocks."""
        colour = _scheme_value("default", variable)
        assert contrast(colour, LIGHT_CODE_BG) >= AA_NORMAL_TEXT

    @pytest.mark.parametrize("variable", DARK_VARIABLES)
    def test_dark_code_colours_pass_aa(self, variable: str) -> None:
        """Numbers and built-in names pass AA on dark code blocks."""
        colour = _scheme_value("slate", variable)
        assert contrast(colour, DARK_CODE_BG) >= AA_NORMAL_TEXT


class TestOtherFixes:
    """The page fixes the theme's other shared accessibility problems."""

    def test_links_in_text_are_underlined(self) -> None:
        """Links in the page text are underlined, so colour is not the only clue."""
        assert re.search(r"\.md-typeset a[^{]*\{[^}]*text-decoration:\s*underline", STYLE)

    def test_heading_anchors_and_buttons_keep_their_look(self) -> None:
        """The pilcrow anchors and buttons are not links in running text."""
        assert ":not(.headerlink)" in STYLE
        assert ":not(.md-button)" in STYLE

    def test_repository_facts_are_fully_opaque(self) -> None:
        """The version and star count in the header are not faded below AA."""
        assert re.search(r"\.md-source__facts\s*\{[^}]*opacity:\s*1", STYLE)

    def test_footer_copyright_uses_the_brighter_footer_colour(self) -> None:
        """The 'Made with Material' line uses the footer's AA-safe colour."""
        assert re.search(r"\.md-copyright\s*\{[^}]*var\(--md-footer-fg-color--light\)", STYLE)

    def test_search_dialog_gets_a_name(self) -> None:
        """The search box's dialog role gets a name, which ARIA requires."""
        assert "{% block scripts %}" in PAGE
        assert 'setAttribute("aria-label", "Search")' in PAGE


class TestPlacement:
    """The fixes are part of the page whether or not analytics is on."""

    @pytest.mark.parametrize("code", ["", "example"])
    def test_fixes_are_always_present(self, code: str) -> None:
        """Turning GoatCounter off keeps the accessibility fixes."""
        page = overrides_main(code)
        assert page.startswith('{% extends "base.html" %}\n')
        assert (TEMPLATES / ACCESSIBILITY_TEMPLATE).read_text(encoding="utf-8") in page

    def test_styles_and_scripts_keep_the_theme_s_own(self) -> None:
        """Each block calls super(), so Material's own styles and scripts still load."""
        for block in ("styles", "scripts"):
            body = PAGE.split(f"{{% block {block} %}}", 1)[1].split("{% endblock %}", 1)[0]
            assert "{{ super() }}" in body
