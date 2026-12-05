"""Tests for the glossary: loading glossary.yml and rendering the hub's glossary page."""

import re
from pathlib import Path

import pytest

from series.config import SITE_ROOT, SeriesError, load_series
from series.glossary import (
    GLOSSARY_FILE,
    MAX_DEFINITION_WORDS,
    MIN_SEE_PROJECTS,
    SeeLink,
    Term,
    anchor_for,
    load_glossary,
    pages_for,
    render_glossary_page,
)

SERIES = load_series()
GLOSSARY = load_glossary(series=SERIES)
FEWEST_TERMS = 40
MOST_TERMS = 60
GOOD_TERM = """\
  - term: {term}
    definition: {definition}
    like: Like a phone book.
    see:
      - project: PyKV
        page: concepts/basics.md
      - project: Pebble
        page: concepts/dicts.md
"""


def _write(tmp_path: Path, text: str) -> Path:
    """Write ``text`` to a temporary glossary file and return its path."""
    path = tmp_path / "glossary.yml"
    path.write_text(text, encoding="utf-8")
    return path


def _one(tmp_path: Path, **changes: str) -> Path:
    """Write a one-term glossary, with ``changes`` swapped into the good entry."""
    values = {"term": "Key-value pair", "definition": "A name joined to what it stands for."}
    values.update(changes)
    return _write(tmp_path, "terms:\n" + GOOD_TERM.format(**values))


class TestRealGlossary:
    """The committed glossary.yml loads and fits the house rules."""

    def test_glossary_file_sits_next_to_series_yml(self) -> None:
        """The glossary lives at the hub root, beside series.yml."""
        assert GLOSSARY_FILE.name == "glossary.yml"
        assert GLOSSARY_FILE.is_file()

    def test_term_count_is_in_range(self) -> None:
        """There are about 40 to 60 terms: enough to help, few enough to read."""
        assert FEWEST_TERMS <= len(GLOSSARY) <= MOST_TERMS

    def test_every_term_links_at_least_two_projects(self) -> None:
        """A glossary word is one that turns up in more than one project."""
        for term in GLOSSARY:
            projects = {link.project for link in term.see}
            assert len(projects) >= MIN_SEE_PROJECTS, term.term

    def test_every_definition_is_one_short_sentence(self) -> None:
        """Each definition is short, ends with a full stop and has no line breaks."""
        for term in GLOSSARY:
            assert len(term.definition.split()) <= MAX_DEFINITION_WORDS, term.term
            assert term.definition.endswith("."), term.term
            assert "\n" not in term.definition, term.term

    def test_comparisons_start_with_like(self) -> None:
        """Every everyday comparison reads "Like ...", so the page sounds the same throughout."""
        for term in GLOSSARY:
            if term.like:
                assert term.like.startswith("Like "), term.term
                assert term.like.endswith("."), term.term

    def test_every_see_link_names_a_real_project(self) -> None:
        """Each link names a project in series.yml (the loader checks; this proves it ran)."""
        names = {p.name for p in SERIES}
        for term in GLOSSARY:
            for link in term.see:
                assert link.project in names, (term.term, link.project)

    def test_no_american_spellings(self) -> None:
        """The glossary is written in British English."""
        american = re.compile(
            r"\b(serializ|organiz|recogniz|color|behavior|center)\w*", re.IGNORECASE
        )
        text = GLOSSARY_FILE.read_text(encoding="utf-8")
        prose = "\n".join(
            line for line in text.splitlines() if not line.strip().startswith("page:")
        )
        assert american.search(prose) is None


class TestLoader:
    """The loader insists on every field and checks each one."""

    def test_good_entry_loads(self, tmp_path: Path) -> None:
        """A complete entry becomes a ``Term`` with its links."""
        (term,) = load_glossary(_one(tmp_path), SERIES)
        assert term == Term(
            term="Key-value pair",
            definition="A name joined to what it stands for.",
            like="Like a phone book.",
            see=(SeeLink("PyKV", "concepts/basics.md"), SeeLink("Pebble", "concepts/dicts.md")),
        )

    def test_like_is_optional(self, tmp_path: Path) -> None:
        """A term without a comparison loads with an empty ``like``."""
        text = (
            "terms:\n" + GOOD_TERM.format(term="Hash", definition="A fingerprint of data.")
        ).replace("    like: Like a phone book.\n", "")
        (term,) = load_glossary(_write(tmp_path, text), SERIES)
        assert term.like == ""

    @pytest.mark.parametrize("text", ["[]", "terms: nope", "terms:\n  - just a string\n"])
    def test_bad_shape_is_an_error(self, tmp_path: Path, text: str) -> None:
        """The file must hold a ``terms`` list of mappings."""
        with pytest.raises(SeriesError, match="terms"):
            load_glossary(_write(tmp_path, text), SERIES)

    @pytest.mark.parametrize("field", ["term", "definition", "see"])
    def test_missing_field_is_named(self, tmp_path: Path, field: str) -> None:
        """A missing required field is an error that names the field."""
        text = (
            (
                "terms:\n"
                + GOOD_TERM.format(term="Key-value pair", definition="A name joined to a value.")
            )
            .replace(f"  - {field}:", "  - other:")
            .replace(f"    {field}:", "    other:")
        )
        with pytest.raises(SeriesError, match=field):
            load_glossary(_write(tmp_path, text), SERIES)

    @pytest.mark.parametrize("field", ["term", "definition"])
    def test_blank_field_is_an_error(self, tmp_path: Path, field: str) -> None:
        """A blank term or definition is as bad as a missing one."""
        with pytest.raises(SeriesError, match=f"empty {field}"):
            load_glossary(_one(tmp_path, **{field: '"  "'}), SERIES)

    def test_long_definition_is_an_error(self, tmp_path: Path) -> None:
        """A definition over the word limit is rejected."""
        long = " ".join(["word"] * (MAX_DEFINITION_WORDS + 1)) + "."
        with pytest.raises(SeriesError, match="over"):
            load_glossary(_one(tmp_path, definition=long), SERIES)

    def test_definition_needs_a_full_stop(self, tmp_path: Path) -> None:
        """A definition is a sentence, so it ends with a full stop."""
        with pytest.raises(SeriesError, match="full stop"):
            load_glossary(_one(tmp_path, definition="A name joined to a value"), SERIES)

    def test_comparison_must_start_with_like(self, tmp_path: Path) -> None:
        """An everyday comparison reads "Like ..."."""
        text = "terms:\n" + GOOD_TERM.format(term="Hash", definition="A fingerprint.")
        text = text.replace("Like a phone book.", "A phone book.")
        with pytest.raises(SeriesError, match="Like"):
            load_glossary(_write(tmp_path, text), SERIES)

    def test_unknown_project_is_an_error(self, tmp_path: Path) -> None:
        """A link to a project that is not in series.yml is rejected."""
        text = _one(tmp_path).read_text(encoding="utf-8").replace("PyKV", "PyNope")
        with pytest.raises(SeriesError, match="PyNope"):
            load_glossary(_write(tmp_path, text), SERIES)

    def test_one_project_is_not_enough(self, tmp_path: Path) -> None:
        """A term must link at least two different projects."""
        text = _one(tmp_path).read_text(encoding="utf-8").replace("Pebble", "PyKV")
        with pytest.raises(SeriesError, match="at least"):
            load_glossary(_write(tmp_path, text), SERIES)

    @pytest.mark.parametrize(
        "page", ["/concepts/basics.md", "concepts/basics", "../x.md", "superpowers/x.md", ""]
    )
    def test_bad_page_path_is_an_error(self, tmp_path: Path, page: str) -> None:
        """A page is a docs-relative ``.md`` path, never absolute, hidden or climbing out."""
        text = _one(tmp_path).read_text(encoding="utf-8")
        text = text.replace("page: concepts/basics.md", f'page: "{page}"')
        with pytest.raises(SeriesError, match="page"):
            load_glossary(_write(tmp_path, text), SERIES)

    def test_see_must_be_a_list_of_mappings(self, tmp_path: Path) -> None:
        """Each link needs a project and a page."""
        text = "terms:\n  - term: Hash\n    definition: A fingerprint.\n    see: [PyKV, PyDB]\n"
        with pytest.raises(SeriesError, match="see"):
            load_glossary(_write(tmp_path, text), SERIES)

    def test_duplicate_terms_are_an_error(self, tmp_path: Path) -> None:
        """Two entries for the same word (or the same anchor) are rejected."""
        entry = GOOD_TERM.format(term="Hash", definition="A fingerprint.")
        twin = GOOD_TERM.format(term="hash", definition="A fingerprint.")
        with pytest.raises(SeriesError, match="more than once"):
            load_glossary(_write(tmp_path, "terms:\n" + entry + twin), SERIES)

    def test_terms_come_back_sorted(self, tmp_path: Path) -> None:
        """Terms load in A to Z order, whatever order the file uses."""
        text = "terms:\n" + "".join(
            GOOD_TERM.format(term=word, definition="A thing.")
            for word in ("zebra", "Apple", "mango")
        )
        terms = load_glossary(_write(tmp_path, text), SERIES)
        assert [t.term for t in terms] == ["Apple", "mango", "zebra"]


class TestUrlsAndAnchors:
    """Links point at the project's built page, and anchors are stable slugs."""

    @pytest.mark.parametrize(
        ("page", "path"),
        [
            ("concepts/ttl.md", "concepts/ttl/"),
            ("tutorial.md", "tutorial/"),
            ("index.md", ""),
            ("concepts/index.md", "concepts/"),
        ],
    )
    def test_page_maps_to_its_site_address(self, page: str, path: str) -> None:
        """``docs/x/y.md`` is served at ``<site_url>x/y/``, and an index at its folder."""
        by_name = {p.name: p for p in SERIES}
        link = SeeLink("PyKV", page)
        assert link.url(by_name) == f"{SITE_ROOT}/pykv/{path}"

    @pytest.mark.parametrize(
        ("term", "anchor"),
        [
            ("Hash", "hash"),
            ("Async and await", "async-and-await"),
            ("Publish/subscribe", "publish-subscribe"),
            ("TTL (time to live)", "ttl-time-to-live"),
            ("XOR", "xor"),
        ],
    )
    def test_anchor_is_a_lowercase_slug(self, term: str, anchor: str) -> None:
        """Anchors are lowercase words joined by hyphens, so other pages can deep-link."""
        assert anchor_for(term) == anchor

    def test_pages_for_lists_one_projects_pages(self) -> None:
        """``pages_for`` gives every page a project's docs must keep, without repeats."""
        pages = pages_for(GLOSSARY, "PyKV")
        assert pages
        assert len(pages) == len(set(pages))
        assert all(page.endswith(".md") for page in pages)
        assert pages_for(GLOSSARY, "PyNope") == []


class TestRenderedPage:
    """The glossary page has front matter, jump links and one anchored entry per term."""

    page = render_glossary_page(GLOSSARY, SERIES)

    def test_front_matter_and_title(self) -> None:
        """The page has a title and description, like every page in the series."""
        assert self.page.startswith('---\ntitle: "Glossary"\ndescription: "')
        assert "\n---\n\n# Glossary\n" in self.page

    def test_every_term_has_an_anchored_heading(self) -> None:
        """Each term is a ``###`` heading with an explicit anchor, in A to Z order."""
        position = 0
        for term in GLOSSARY:
            heading = f"\n### {term.term} {{#{term.anchor}}}\n"
            found = self.page.find(heading, position)
            assert found >= position, f"{term.term} is missing or out of order"
            position = found + len(heading)

    def test_anchors_are_unique(self) -> None:
        """No two headings share an anchor."""
        anchors = re.findall(r"\{#([a-z0-9-]+)\}", self.page)
        assert len(anchors) == len(set(anchors))

    def test_every_term_shows_its_definition_comparison_and_links(self) -> None:
        """Under each heading: the definition, the comparison and every see-link."""
        by_name = {p.name: p for p in SERIES}
        for term in GLOSSARY:
            start = self.page.index(f"### {term.term} {{#")
            end = self.page.find("\n##", start + 1)
            entry = self.page[start : end if end != -1 else None]
            assert term.definition in entry, term.term
            if term.like:
                assert f"*{term.like}*" in entry, term.term
            for link in term.see:
                assert f"[{link.project}]({link.url(by_name)})" in entry, term.term
            assert "Learn more:" in entry, term.term

    def test_jump_links_cover_every_letter_used(self) -> None:
        """The A to Z bar links each letter that has terms, and each letter has a section."""
        letters = sorted({term.term[0].upper() for term in GLOSSARY})
        bar = " · ".join(f"[{letter}](#{letter.lower()})" for letter in letters)
        assert f"\n{bar}\n" in self.page
        for letter in letters:
            assert f"\n## {letter} {{#{letter.lower()}}}\n" in self.page

    def test_page_links_the_property_testing_and_tutorials_pages(self) -> None:
        """The intro points at the hub's own pages for the bigger picture."""
        intro = self.page[: self.page.index("\n## ")]
        assert "(tutorials.md)" in intro
        assert "(property-testing.md)" in intro
