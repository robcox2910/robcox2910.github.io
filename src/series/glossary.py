"""Load the series glossary from ``glossary.yml`` and render the hub's glossary page.

Think of the glossary as the word list at the back of a textbook: each tricky
word gets one plain sentence, an everyday comparison, and pointers to the
pages that explain it properly. Every word in it turns up in at least two
projects, so the list helps you join the projects together.

``glossary.yml`` is its own file rather than a section of ``series.yml``:
``series.yml`` lists projects, one entry each, while the glossary lists words
that each point at several projects. The loader checks the words against the
projects, so the two files can never disagree about a project's name.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import yaml

from series.config import SERIES_FILE, Project, SeriesError, load_series

GLOSSARY_FILE = SERIES_FILE.parent / "glossary.yml"

# A definition is one short sentence a 12-year-old can read in one go.
MAX_DEFINITION_WORDS = 30
# So is the everyday comparison.
MAX_LIKE_WORDS = 20
# A glossary word is one that turns up in more than one project.
MIN_SEE_PROJECTS = 2

REQUIRED_FIELDS = ("term", "definition", "see")
HIDDEN_DOCS_DIR = "superpowers"
PAGE = re.compile(r"[a-z0-9_-]+(/[a-z0-9_-]+)*\.md")
NOT_SLUG = re.compile(r"[^a-z0-9]+")

GLOSSARY_INTRO = """\
---
title: "Glossary"
description: "Plain-English meanings of the words that turn up across the series, from atomic to XOR, each with links to the pages that explain it properly."
---

# Glossary

Some words turn up again and again across the series: a *queue* in the
operating system and in the message queue, a *hash* in the cryptography
toolkit and in Git, a *token* in the compiler, the search engine and the
language model. This page gives each of those words one plain sentence and an
everyday comparison, then links to the pages that explain it properly.

You don't need to learn these before you start. Dip in whenever a word is new,
then jump back to whatever you were building: a
[build-along tutorial](tutorials.md), say, or one of the
[property tests](property-testing.md).

"""


@dataclass(frozen=True)
class SeeLink:
    """One "Learn more" link: a page in a project's docs.

    Attributes:
        project: The project's name in ``series.yml``, such as ``PyKV``.
        page: The page's path inside the project's ``docs/`` folder, such as
            ``concepts/ttl.md``.

    """

    project: str
    page: str

    def url(self, by_name: dict[str, Project]) -> str:
        """Return the page's address on the project's site.

        MkDocs serves ``docs/x/y.md`` at ``x/y/`` and ``docs/x/index.md`` at
        ``x/``, a bit like a house number that leaves off the word "house".
        """
        path = self.page.removesuffix(".md")
        path = "" if path == "index" else path.removesuffix("/index") + "/"
        return f"{by_name[self.project].site_url}{path}"


@dataclass(frozen=True)
class Term:
    """One word in the glossary.

    Attributes:
        term: The word or phrase, as it appears in the heading.
        definition: One plain-English sentence saying what it means.
        like: An everyday comparison starting "Like ...", or empty.
        see: The pages that explain it properly, at least two projects' worth.

    """

    term: str
    definition: str
    like: str
    see: tuple[SeeLink, ...]

    @property
    def anchor(self) -> str:
        """Return the heading's anchor, so other pages can link straight to it."""
        return anchor_for(self.term)


def anchor_for(term: str) -> str:
    """Return ``term`` as a lowercase slug, such as ``publish-subscribe``."""
    return NOT_SLUG.sub("-", term.lower()).strip("-")


def _line(label: str, name: str, value: object, max_words: int) -> str:
    """Return a one-line field, or raise ``SeriesError`` if it is blank, long or unfinished."""
    text = " ".join(str(value or "").split())
    if not text:
        msg = f"glossary term {label} has an empty {name}"
        raise SeriesError(msg)
    if len(text.split()) > max_words:
        msg = f"glossary term {label} has a {name} over {max_words} words"
        raise SeriesError(msg)
    if not text.endswith("."):
        msg = f"glossary term {label} needs its {name} to end with a full stop"
        raise SeriesError(msg)
    return text


def _parse_link(label: str, entry: object, names: set[str]) -> SeeLink:
    """Turn one ``see`` entry into a ``SeeLink``, or raise ``SeriesError``."""
    if not isinstance(entry, dict) or {"project", "page"} - set(cast("dict[str, Any]", entry)):
        msg = f"glossary term {label}: each see link needs a project and a page"
        raise SeriesError(msg)
    fields = cast("dict[str, Any]", entry)
    project, page = str(fields["project"]), str(fields["page"])
    if project not in names:
        msg = f"glossary term {label} links unknown project {project}"
        raise SeriesError(msg)
    if not PAGE.fullmatch(page) or page.split("/", maxsplit=1)[0] == HIDDEN_DOCS_DIR:
        msg = f"glossary term {label} has a bad page {page!r} (a docs-relative .md path)"
        raise SeriesError(msg)
    return SeeLink(project, page)


def _parse_term(entry: object, names: set[str]) -> Term:
    """Turn one YAML entry into a ``Term``, or raise ``SeriesError``."""
    if not isinstance(entry, dict):
        msg = f"each glossary entry in terms must be a mapping, got {entry!r}"
        raise SeriesError(msg)
    fields = cast("dict[str, Any]", entry)
    label = str(fields.get("term", "?"))
    missing = [field for field in REQUIRED_FIELDS if field not in fields]
    if missing:
        msg = f"glossary term {label} is missing: {', '.join(missing)}"
        raise SeriesError(msg)
    term = " ".join(str(fields["term"] or "").split())
    if not term:
        msg = "a glossary entry has an empty term"
        raise SeriesError(msg)
    definition = _line(term, "definition", fields["definition"], MAX_DEFINITION_WORDS)
    like = ""
    if fields.get("like"):
        like = _line(term, "comparison", fields["like"], MAX_LIKE_WORDS)
        if not like.startswith("Like "):
            msg = f'glossary term {term} needs its comparison to start with "Like "'
            raise SeriesError(msg)
    links = fields["see"]
    if not isinstance(links, list):
        msg = f"glossary term {term}: see must be a list of links"
        raise SeriesError(msg)
    see = tuple(_parse_link(term, link, names) for link in cast("list[object]", links))
    projects = {link.project for link in see}
    if len(projects) < MIN_SEE_PROJECTS or len(projects) != len(see):
        msg = (
            f"glossary term {term} must link at least {MIN_SEE_PROJECTS} different "
            "projects, one page each"
        )
        raise SeriesError(msg)
    return Term(term=term, definition=definition, like=like, see=see)


def load_glossary(path: Path = GLOSSARY_FILE, series: list[Project] | None = None) -> list[Term]:
    """Read and check the glossary, returning its terms in A to Z order.

    ``series`` is the project list every link is checked against; leave it out
    to load ``series.yml`` itself.
    """
    if series is None:
        series = load_series()
    names = {project.name for project in series}
    data: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    entries = cast("dict[str, Any]", data).get("terms") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        msg = f"{path} must contain a 'terms' list"
        raise SeriesError(msg)
    terms = [_parse_term(entry, names) for entry in cast("list[object]", entries)]
    anchors: set[str] = set()
    for term in terms:
        if term.anchor in anchors:
            msg = f"glossary term {term.term} appears more than once"
            raise SeriesError(msg)
        anchors.add(term.anchor)
    return sorted(terms, key=lambda term: term.term.casefold())


def pages_for(glossary: list[Term], project: str) -> list[str]:
    """Return every docs page of ``project`` that the glossary links, without repeats."""
    pages = (link.page for term in glossary for link in term.see if link.project == project)
    return list(dict.fromkeys(pages))


def render_glossary_page(glossary: list[Term], series: list[Project]) -> str:
    """Return the hub's ``docs/glossary.md``: an intro, A to Z jump links, then every term.

    Terms sit under one ``##`` heading per first letter. Each term is a ``###``
    heading with an explicit anchor (``{#hash}``), so other pages can link to
    ``glossary.md#hash`` and the link keeps working even if the wording around
    it changes.
    """
    by_name = {project.name: project for project in series}
    letters: dict[str, list[Term]] = {}
    for term in sorted(glossary, key=lambda term: term.term.casefold()):
        letters.setdefault(term.term[0].upper(), []).append(term)
    jump = " · ".join(f"[{letter}](#{letter.lower()})" for letter in letters)
    lines = [jump, ""]
    for letter, terms in letters.items():
        lines += [f"## {letter} {{#{letter.lower()}}}", ""]
        for term in terms:
            links = ", ".join(f"[{link.project}]({link.url(by_name)})" for link in term.see)
            lines += [f"### {term.term} {{#{term.anchor}}}", "", term.definition, ""]
            if term.like:
                lines += [f"*{term.like}*", ""]
            lines += [f"Learn more: {links}.", ""]
    return GLOSSARY_INTRO + "\n".join(lines)
