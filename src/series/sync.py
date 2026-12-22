"""The ``series`` command: sync the standard into every project, and keep the hub fresh.

``apply_to_tree`` brings one checked-out repo onto the standard and
``check_tree`` says what would change. ``main`` is the command line:
``series sync`` clones each project into ``$SERIES_SCRATCH`` (never a local
checkout), applies the standard on a branch, and opens a pull request;
``series hub`` regenerates the hub's own home page, README blocks, CLAUDE.md
standard, mkdocs nav, property-testing page and tutorials page from ``series.yml``
(``check_hub`` says what would change); ``series about`` sets each repo's GitHub description, website
and topics, and turns on deleting head branches when a pull request merges.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import cast

from series.blocks import (
    BlockError,
    put_end_block,
    replace_block,
    upsert_section_block_with_removed,
)
from series.claude_md import split_claude_md
from series.config import (
    COMMON_TOPICS,
    GITHUB_ROOT,
    HUB_DESCRIPTION,
    SERIES_FILE,
    SITE_ROOT,
    Project,
    SeriesError,
    load_series,
)
from series.glossary import GLOSSARY_FILE, Term, load_glossary, pages_for, render_glossary_page
from series.render import (
    LAYOUT_FILE,
    NEXT_HEADING,
    OVERRIDES_MAIN,
    TEMPLATES,
    TUTORIAL_PAGE,
    Rendered,
    apply_mkdocs_blocks,
    layout,
    overrides_main,
    render,
    render_hub,
)
from series.tomledit import apply_standard_toml

BRANCH = "chore/series-standard"
COMMIT_TITLE = "chore: series standard (LICENSE, docs site, tooling, CLAUDE.md)"
COMMIT_TRAILER = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
PR_TRAILER = "🤖 Generated with [Claude Code](https://claude.com/claude-code)"
GITHUB_OWNER = "robcox2910"
SCRATCH_ENV = "SERIES_SCRATCH"
LOCAL_ROOT = Path("/Users/robcox/development/python")
SELECT_ARRAY = re.compile(r"^\s*select\s*=\s*\[(.*?)\]", re.DOTALL | re.MULTILINE)

HUB_ROOT = SERIES_FILE.parent
HUB_FILES = (
    "README.md",
    "CLAUDE.md",
    "mkdocs.yml",
    "docs/index.md",
    "docs/property-testing.md",
    "docs/tutorials.md",
    "docs/glossary.md",
    "docs/robots.txt",
    "docs/sitemap_index.xml",
    OVERRIDES_MAIN,
    LAYOUT_FILE,
)
HUB_REPO = f"{GITHUB_OWNER}.github.io"
ROBOTS_TXT = "docs/robots.txt"
TUTORIALS_PAGE = "docs/tutorials.md"
GLOSSARY_PAGE = "docs/glossary.md"
TUTORIAL_FILE = TUTORIAL_PAGE
STEP_HEADING = re.compile(r"^## Step \d+\b", re.MULTILINE)
SITEMAP_INDEX = "docs/sitemap_index.xml"

# The home page's learning-path groups. Every project in series.yml must be in
# exactly one group: a new project goes here too, or `series hub` fails.
HOME_GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Start Here", ("py-os", "pebble-lang")),
    ("Storage", ("pydb", "pykv", "pydoc-db", "pygraphdb", "pytsdb", "pyvecdb", "pycoldb")),
    (
        "Systems",
        ("pycrypt", "pynet", "pyweb", "pygit", "pysearch", "pymq", "pyllm", "pyscheduler"),
    ),
    ("Putting It Together", ("pycpu", "pystack")),
)


class SyncError(Exception):
    """Raised when a step for one repo fails (a git or gh call, or a leftover clone)."""


@dataclass
class SyncResult:
    """What an apply did: files changed, lines moved or replaced, and a ruff note."""

    changed: list[str] = field(default_factory=lambda: list[str]())
    moved_claude_lines: list[str] = field(default_factory=lambda: list[str]())
    dropped_select_comments: bool = False
    replaced_readme_lines: list[str] = field(default_factory=lambda: list[str]())
    replaced_tutorial_lines: list[str] = field(default_factory=lambda: list[str]())


def _read(path: Path) -> str | None:
    return path.read_text(encoding="utf-8") if path.is_file() else None


def _select_had_comments(pyproject: str) -> bool:
    """Return whether the old ruff ``select`` array contained comments."""
    match = SELECT_ARRAY.search(pyproject)
    return match is not None and "#" in match.group(1)


def _plan(
    repo_root: Path, project: Project, series: list[Project]
) -> tuple[dict[str, str], SyncResult]:
    """Work out every file the standard would write, without writing anything."""
    rendered = render(project, series, repo_root)
    updates: dict[str, str] = dict(rendered.files)
    result = SyncResult()

    readme = _read(repo_root / "README.md")
    text = f"# {project.name}\n" if readme is None else readme
    for pattern, start, end, body in rendered.blocks.get("README.md", []):
        text, removed = upsert_section_block_with_removed(
            text, heading_pattern=pattern or "", start=start, end=end, body=body
        )
        result.replaced_readme_lines += removed
    updates["README.md"] = text

    tutorial = _read(repo_root / TUTORIAL_PAGE)
    if tutorial is not None:
        for _, start, end, body in rendered.blocks[TUTORIAL_PAGE]:
            tutorial, removed = put_end_block(
                tutorial, start=start, end=end, body=body, heading=NEXT_HEADING
            )
            result.replaced_tutorial_lines += removed
        updates[TUTORIAL_PAGE] = tutorial

    mkdocs = _read(repo_root / "mkdocs.yml")
    if mkdocs is not None:
        updates["mkdocs.yml"] = apply_mkdocs_blocks(mkdocs, rendered)

    claude = _read(repo_root / "CLAUDE.md")
    standard = (TEMPLATES / "claude_standard.md").read_text(encoding="utf-8")
    updates["CLAUDE.md"], result.moved_claude_lines = split_claude_md(
        f"# {project.name}\n" if claude is None else claude, standard
    )

    pyproject = _read(repo_root / "pyproject.toml")
    if pyproject is not None:
        updates["pyproject.toml"] = apply_standard_toml(pyproject, project.package)
        result.dropped_select_comments = _select_had_comments(pyproject) and (
            updates["pyproject.toml"] != pyproject
        )

    drift = {path: new for path, new in updates.items() if _read(repo_root / path) != new}
    return drift, result


def check_tree(repo_root: Path, project: Project, series: list[Project]) -> list[str]:
    """Return the paths that ``apply_to_tree`` would change, writing nothing."""
    drift, _ = _plan(repo_root, project, series)
    return list(drift)


def apply_to_tree(repo_root: Path, project: Project, series: list[Project]) -> SyncResult:
    """Bring ``repo_root`` onto the standard, writing only the files that change.

    Steps: render the standard; collect the owned files, the README blocks, the
    "What's Next" block at the end of ``docs/tutorial.md`` (when there is one), the
    mkdocs blocks, the standard CLAUDE.md (moving project-specific lines under
    ``## Project notes``) and the pyproject keys; then write each file whose
    content differs. A second run changes nothing.
    """
    drift, result = _plan(repo_root, project, series)
    for path, content in drift.items():
        target = repo_root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    result.changed = list(drift)
    return result


HOME_PITCH = (
    "**Ever wondered what's really going on inside your computer?** How does it run "
    "lots of programs at once? How does a search box find one word in a million pages? "
    "How does a chatbot write a sentence? Here you build each of those things yourself, "
    "one small step at a time, and find out."
)
HOME_TRY = (
    "[Switch on an operating system in your browser]"
    "(https://robcox2910.github.io/py-os/try/){ .md-button .md-button--primary }\n\n"
    "Nothing to install. Run a program, hide a secret file, then crash the computer "
    "and bring it back."
)
HOME_WHY = (
    (
        "- **It really works.** Every project runs. Switch on your own little operating "
        "system and type commands into it, write a program in your own programming "
        "language, or ask your own database questions."
    ),
    (
        "- **Explained with everyday things.** Databases are explained with trading cards, "
        "search engines with a librarian, and Git with fingerprints and a diary. Grown-ups "
        "who never got to look inside are very welcome too."
    ),
    (
        "- **No magic boxes.** Nothing important is hidden away. Every clever bit is "
        "written out for you to read, change and even break."
    ),
    (
        "- **Small steps.** Each idea builds on the one before, so you're never thrown in "
        "at the deep end."
    ),
)
HOME_START = (
    "Pick **PyOS** (a pretend computer you can switch on and type into) or **Pebble** "
    "(your very own programming language) and have a play. After that, follow whatever "
    "sounds fun: each card says which projects it builds on. **PyStack**, at the very "
    "end, joins everything together.\n\n"
    "Every project also has a build-along tutorial. You write a tiny working version "
    "yourself, in plain Python, one small step at a time. Look for **Build it yourself** "
    "on each card, or see them all on the [Build It Yourself](tutorials.md) page.\n\n"
    "Each card says what you build in everyday words, then gives its proper name, "
    'like "Relational databases", so you know what to look up later. Don\'t worry if '
    "the proper names are new: every project explains them, and the "
    "[Glossary](glossary.md) gives a plain meaning for words that turn up in more "
    "than one project."
)


def _groups(series: list[Project]) -> list[tuple[str, list[Project]]]:
    """Return each ``HOME_GROUPS`` title with its projects, leaving out empty groups.

    Raises ``SeriesError`` when a project is in no group, so a new project can
    never land on a page in the wrong place by default.
    """
    by_repo = {p.repo: p for p in series}
    grouped = {repo for _, repos in HOME_GROUPS for repo in repos}
    ungrouped = [p.repo for p in series if p.repo not in grouped]
    if ungrouped:
        msg = (
            f"no home-page group for {', '.join(ungrouped)}: "
            "add each to HOME_GROUPS in src/series/sync.py"
        )
        raise SeriesError(msg)
    groups = [(title, [by_repo[r] for r in repos if r in by_repo]) for title, repos in HOME_GROUPS]
    return [(title, members) for title, members in groups if members]


def render_home(series: list[Project]) -> str:
    """Return the hub's ``docs/index.md``: the pitch, then a learning path of cards.

    Raises ``SeriesError`` when a project is in no ``HOME_GROUPS`` group.
    """
    groups = _groups(series)
    intro = (
        f"A series of {len(series)} projects that build real things from scratch, "
        "so you can see how they work."
    )
    lines = [
        "---",
        f"description: {json.dumps(HUB_DESCRIPTION)}",
        "---",
        "",
        "# From scratch in Python",
        "",
        HOME_PITCH,
        "",
        (f"{intro} They're all free, and written for curious people aged 12 and up."),
        "",
        HOME_TRY,
        "",
        "## Why Build It Yourself?",
        "",
        *HOME_WHY,
        "",
        "## How to Start",
        "",
        HOME_START,
        "",
    ]
    for title, members in groups:
        lines += [f"## {title}", "", '<div class="grid cards" markdown>', ""]
        for p in members:
            builds = f" Builds on {', '.join(p.builds_on)}." if p.builds_on else ""
            lines += [
                f"- **[{p.name}]({p.site_url})**",
                "",
                (
                    f"    {p.card} *Proper name: {p.teaches}.*{builds} "
                    f"[Build it yourself]({p.site_url}tutorial/) · [Source]({p.github_url})"
                ),
                "",
            ]
        lines += ["</div>", ""]
    lines += [
        "---",
        "",
        (
            f"Made by [Rob Cox]({GITHUB_ROOT}). Found a mistake or have an idea? "
            "Open an issue on any project's repository."
        ),
        "",
    ]
    return "\n".join(lines)


# The opening of the hub's tutorials page, before the list of tutorials.
TUTORIALS_INTRO = """\
---
title: "Build It Yourself"
description: "Build-along tutorials for every project in the series: write a tiny working version of each one in plain Python, one small step at a time."
---

# Build It Yourself

Every project in the series has a **build-along tutorial**. Instead of just
reading about how something works, you build a tiny working version of it
yourself, in one Python file. Each step adds one new idea, explained as you
go, and at the end you have the whole program, ready to run.

All you need is Python 3.10 or newer and a text editor. There's nothing to
install: the tutorials only use what comes with Python. (The full projects,
which you can install and explore afterwards, need Python 3.14.)

You can start with any tutorial you like, because each one stands on its
own. They're listed below in learning order, the same order as the series,
so if you're not sure where to begin, start at the top. "Builds on" says
which earlier projects the full version uses, if you'd like to try those
first. If a word is new, look it up in the [Glossary](glossary.md).

"""


def render_tutorials_page(series: list[Project]) -> str:
    """Return the hub's ``docs/tutorials.md``: what a tutorial is, then one entry per project.

    Entries follow ``series.yml`` order inside the home page's groups. Each
    links to the project's tutorial, says what you'll build and how many steps
    it takes, and links the tutorials of the projects it builds on. Raises
    ``SeriesError`` when a project is in no ``HOME_GROUPS`` group.
    """
    by_name = {p.name: p for p in series}
    lines: list[str] = []
    for title, members in _groups(series):
        lines += [f"## {title}", ""]
        for p in members:
            steps = f"{p.tutorial_steps} step{'' if p.tutorial_steps == 1 else 's'}."
            if p.builds_on:
                links = ", ".join(
                    f"[{name}]({by_name[name].site_url}tutorial/)" for name in p.builds_on
                )
                steps += f" Builds on: {links}."
            lines += [
                f"### [{p.name}]({p.site_url}tutorial/)",
                "",
                f"You'll build {p.tutorial}",
                "",
                steps,
                "",
            ]
    return TUTORIALS_INTRO + "\n".join(lines)


# The opening of the hub's property-testing page: the idea, explained once.
PROPERTY_INTRO = """\
---
title: "Property Testing"
description: "How every project in the series is checked with property-based tests: one rule, tried on lots of inputs, with a property from each project."
---

# Property Testing

Every project in the series is checked with **property-based tests**. Here's
the idea, once, and then a list of where to see it in action.

## The Idea

Imagine you've built a vending machine. The usual way to check it: put in
a pound, press B4, and see a packet of crisps drop out. That's an **example
test**. It's useful, but it only tells you about the one snack you thought
of.

Now imagine a mischievous tester. All night they press every button there is:
coins and no coins, two buttons at once, a snack that's sold out, the same
button forty times. For each go they check a single rule, such as:

> Whatever you press, the money you put in always equals the price of what
> came out plus the change you got back.

That rule is a **property**. It doesn't say which snack comes out. It says
something that must be true *every* time, whatever happens.

When the tester finds something that breaks the rule, they don't just write
"it went wrong after about a hundred presses". They play it again with less
and less -- fewer coins, fewer buttons, smaller numbers -- checking it still
goes wrong each time, until it's as simple as it can be. That boiling-down is
called **shrinking**, and it's the best part: the smallest failing input
usually points straight at the bug.

In Python, the tester is a library (a bundle of ready-made code you can use)
called [Hypothesis](https://hypothesis.readthedocs.io/). Each project has a page
that walks through one of its properties, line by line.

## A Property From Every Project

In learning order, each with the rule its page walks through:

"""


_BLOCK_MARKDOWN = re.compile(r"[#>*+\-|<=~]|\d+[.)]")


def _check_one_liner(project: Project) -> None:
    """Raise ``SeriesError`` unless ``project.property`` is plain one-line prose.

    It is spliced after a list bullet, so a newline would break the list and a
    leading block character (heading, quote, bullet, table, HTML) would change
    what the line means.
    """
    text = project.property
    if not text.strip() or "\n" in text or _BLOCK_MARKDOWN.match(text.lstrip()):
        msg = (
            f"{project.name}: `property` must be one line of plain text that does not "
            f"start with a markdown character, got {text!r}"
        )
        raise SeriesError(msg)


def render_property_page(series: list[Project]) -> str:
    """Return the hub's ``docs/property-testing.md``: the idea, then every project's page.

    Raises ``SeriesError`` for a ``property`` that is not a plain one-liner.
    """
    for project in series:
        _check_one_liner(project)
    lines = [
        f"- **[{p.name}]({SITE_ROOT}/{p.repo}/property-testing/)**: {p.property}" for p in series
    ]
    return PROPERTY_INTRO + "\n".join(lines) + "\n"


def render_robots(series: list[Project]) -> str:
    """Return the site's ``robots.txt``: let every crawler in, and list every sitemap.

    It sits at the root of the hub site, which is the root of the whole
    domain, so it is the one robots file crawlers read for every site in
    the series. It names the sitemap index as well as each sitemap.
    """
    sitemaps = [*_sitemap_urls(series), f"{SITE_ROOT}/sitemap_index.xml"]
    lines = ["User-agent: *", "Allow: /", "", *(f"Sitemap: {url}" for url in sitemaps)]
    return "\n".join(lines) + "\n"


def _sitemap_urls(series: list[Project]) -> list[str]:
    """Return the hub's sitemap address, then each project's, in series order."""
    return [f"{SITE_ROOT}/sitemap.xml", *(f"{p.site_url}sitemap.xml" for p in series)]


def render_sitemap_index(series: list[Project]) -> str:
    """Return a sitemap index that points at every site's sitemap.

    Every project is its own small site under the same domain, each with
    its own ``sitemap.xml``. One index at the root lets Search Console take
    a single submission for all of them.
    """
    entries = [f"  <sitemap>\n    <loc>{url}</loc>\n  </sitemap>" for url in _sitemap_urls(series)]
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(entries)
        + "\n</sitemapindex>\n"
    )


def _plan_hub(root: Path, series: list[Project]) -> dict[str, str]:
    """Return every hub file whose content differs from what ``series.yml`` renders."""
    rendered = render_hub(series)
    updates = {
        "docs/index.md": render_home(series),
        "docs/property-testing.md": render_property_page(series),
        TUTORIALS_PAGE: render_tutorials_page(series),
        GLOSSARY_PAGE: render_glossary_page(load_glossary(GLOSSARY_FILE, series), series),
        ROBOTS_TXT: render_robots(series),
        SITEMAP_INDEX: render_sitemap_index(series),
        OVERRIDES_MAIN: overrides_main(),
        LAYOUT_FILE: layout(),
    }
    readme = _read(root / "README.md") or "# Series home\n"
    for pattern, start, end, body in rendered.blocks["README.md"]:
        readme, _ = upsert_section_block_with_removed(
            readme, heading_pattern=pattern or "", start=start, end=end, body=body
        )
    updates["README.md"] = readme
    mkdocs, claude = _read(root / "mkdocs.yml"), _read(root / "CLAUDE.md")
    if mkdocs is None or claude is None:
        msg = f"the hub at {root} needs both mkdocs.yml and CLAUDE.md"
        raise SeriesError(msg)
    updates["mkdocs.yml"] = apply_mkdocs_blocks(mkdocs, rendered)
    updates["CLAUDE.md"] = _replace_standard(claude, rendered)
    return {path: new for path, new in updates.items() if _read(root / path) != new}


def _replace_standard(text: str, rendered: Rendered) -> str:
    """Refresh the hub's CLAUDE.md standard block, which must already be marked."""
    (_, start, end, body), *_ = rendered.blocks["CLAUDE.md"]
    replaced = replace_block(text, start, end, body)
    if replaced is None:
        msg = f"the hub's CLAUDE.md has no {start} / {end} markers"
        raise BlockError(msg)
    return replaced


def check_hub(root: Path, series: list[Project]) -> list[str]:
    """Return the hub files that ``series hub`` would change, writing nothing."""
    return list(_plan_hub(root, series))


def _run(cmd: list[str], cwd: Path | None = None) -> str:  # pragma: no cover
    """Run a git or gh command and return its output; raise ``SyncError`` on failure."""
    try:
        done = subprocess.run(  # noqa: S603 - fixed argument lists, no shell
            cmd, cwd=cwd, check=True, capture_output=True, text=True
        )
    except subprocess.CalledProcessError as exc:
        msg = f"`{' '.join(cmd[:3])}` failed: {exc.stderr.strip() or exc.stdout.strip()}"
        raise SyncError(msg) from exc
    return done.stdout


def _lock_is_stale(root: Path) -> bool:  # pragma: no cover
    """Return whether ``uv lock --check`` says ``root``'s ``uv.lock`` is out of date."""
    done = subprocess.run(
        ["uv", "lock", "--check"],  # noqa: S607 - uv is looked up on PATH like gh and git
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    if done.returncode not in (0, 1):
        msg = f"`uv lock --check` failed: {done.stderr.strip() or done.stdout.strip()}"
        raise SyncError(msg)
    return done.returncode == 1


def _refresh_lock(clone: Path, result: SyncResult) -> None:
    """Re-lock ``clone`` after its ``pyproject.toml`` changed, so CI's ``--locked`` passes."""
    lock = clone / "uv.lock"
    if "pyproject.toml" in result.changed and lock.is_file():
        before = lock.read_bytes()
        _run(["uv", "lock"], clone)
        if lock.read_bytes() != before:
            result.changed.append("uv.lock")


def _check_lock(clone: Path, drift: list[str]) -> list[str]:
    """Return ``drift`` plus ``uv.lock`` when the lock is, or is about to be, stale."""
    if not (clone / "uv.lock").is_file():
        return drift
    if "pyproject.toml" in drift or _lock_is_stale(clone):
        return [*drift, "uv.lock"]
    return drift


def tutorial_step_count(text: str) -> int:
    """Return how many ``## Step N`` headings a tutorial page has."""
    return len(STEP_HEADING.findall(text))


def _tutorial_drift(clone: Path, project: Project) -> list[str]:
    """Return a note when the clone's tutorial is missing or its step count differs.

    The hub's tutorials page links every tutorial and prints ``tutorial_steps``
    from ``series.yml``; the hub has no copy of the other repos, so this is
    where a stale count shows up.
    """
    text = _read(clone / TUTORIAL_FILE)
    if text is None:
        return [f"{TUTORIAL_FILE} (missing, but the hub's tutorials page links it)"]
    steps = tutorial_step_count(text)
    if steps != project.tutorial_steps:
        note = (
            f"{TUTORIAL_FILE} has {steps} steps, series.yml says {project.tutorial_steps}: "
            "fix tutorial_steps, then run `series hub`"
        )
        return [note]
    return []


def _glossary_drift(clone: Path, project: Project, glossary: list[Term]) -> list[str]:
    """Return a note for each page the hub's glossary links that the clone does not have.

    Like the tutorial check, this is where a renamed or deleted page shows up:
    the hub cannot see the other repos, so its own tests cannot spot it.
    """
    return [
        f"docs/{page} (missing, but the hub's glossary links it)"
        for page in pages_for(glossary, project.name)
        if not (clone / "docs" / page).is_file()
    ]


def _pr_body(result: SyncResult) -> str:
    lines = ["Brings this repo onto the shared series standard.", "", "## Changed files", ""]
    lines += [f"- `{path}`" for path in result.changed]
    lines += ["", "## CLAUDE.md lines moved into `## Project notes`", ""]
    lines += [f"- `{line.strip()}`" for line in result.moved_claude_lines] or ["- none"]
    lines += ["", "## README lines replaced by the series blocks", ""]
    lines += [f"- `{line.strip()}`" for line in result.replaced_readme_lines] or ["- none"]
    lines += ["", "## Tutorial lines replaced by the What's Next block", ""]
    lines += [f"- `{line.strip()}`" for line in result.replaced_tutorial_lines] or ["- none"]
    if result.dropped_select_comments:
        lines += [
            "",
            "## pyproject.toml",
            "",
            (
                "The old ruff `select` array contained comments; they were dropped "
                "because the new `select` is the series standard."
            ),
        ]
    return "\n".join([*lines, "", PR_TRAILER])


def _remote_branch_sha(clone: Path) -> str | None:
    """Return the tip of the remote sync branch, or ``None`` when the remote has none."""
    listing = _run(["git", "ls-remote", "--heads", "origin", BRANCH], clone)
    for line in listing.splitlines():
        sha, _, ref = line.partition("\t")
        if ref.strip() == f"refs/heads/{BRANCH}":
            return sha.strip()
    return None


def _open_pr_urls(project: Project) -> list[str]:
    """Return the URLs of open pull requests from the sync branch (REST, not GraphQL)."""
    query = f"repos/{GITHUB_OWNER}/{project.repo}/pulls?head={GITHUB_OWNER}:{BRANCH}&state=open"
    pulls = cast("list[dict[str, object]]", json.loads(_run(["gh", "api", query]) or "[]"))
    return [str(pr.get("html_url", "")) for pr in pulls]


def _push_branch(project: Project, clone: Path) -> None:
    """Push the sync branch, replacing a leftover one whose pull request is closed.

    A merged sync PR leaves ``chore/series-standard`` on the remote (unless
    GitHub deletes head branches on merge, which ``series about`` turns on),
    and a plain push of the fresh branch is then rejected. With no open PR the
    old branch is stale, so it is force-pushed, leased on the exact tip just
    seen so nothing pushed in between is lost. A branch with an open PR is
    never touched: the repo fails and the PR is named.
    """
    remote_sha = _remote_branch_sha(clone)
    if remote_sha is None:
        _run(["git", "push", "-u", "origin", BRANCH], clone)
        return
    open_prs = _open_pr_urls(project)
    if open_prs:
        msg = (
            f"{BRANCH} already has an open pull request ({', '.join(open_prs)}); "
            "merge or close it, then re-run"
        )
        raise SyncError(msg)
    print(  # noqa: T201
        f"{project.repo}: replacing the leftover {BRANCH} branch (no open pull request)"
    )
    lease = f"--force-with-lease=refs/heads/{BRANCH}:{remote_sha}"
    _run(["git", "push", lease, "-u", "origin", BRANCH], clone)


def _sync_one(
    project: Project,
    series: list[Project],
    scratch: Path,
    *,
    check: bool,
    glossary: list[Term] | None = None,
) -> bool:
    """Sync one project in a fresh clone; return whether it had drift.

    With ``check``, ``glossary`` (the hub's terms) says which of the clone's
    docs pages must exist, because the hub's glossary page links them.
    """
    clone = scratch / project.repo
    if clone.exists():
        msg = f"scratch clone exists ({clone}); remove it to re-run"
        raise SyncError(msg)
    _run(
        [
            "gh", "repo", "clone", f"{GITHUB_OWNER}/{project.repo}", str(clone),
            "--", "--depth", "50",
        ]
    )  # fmt: skip
    if check:
        drift = _check_lock(clone, check_tree(clone, project, series))
        drift += _tutorial_drift(clone, project)
        drift += _glossary_drift(clone, project, glossary or [])
        for path in drift:
            print(f"{project.repo}: drift in {path}")  # noqa: T201
        if not drift:
            print(f"{project.repo}: clean")  # noqa: T201
        return bool(drift)
    _run(["git", "switch", "-c", BRANCH], clone)
    result = apply_to_tree(clone, project, series)
    _refresh_lock(clone, result)
    if not result.changed:
        print(f"{project.repo}: already on the standard")  # noqa: T201
        return False
    _run(["git", "add", "-A"], clone)
    _run(["git", "commit", "-m", f"{COMMIT_TITLE}\n\n{COMMIT_TRAILER}"], clone)
    _push_branch(project, clone)
    url = _run(
        [
            "gh", "pr", "create",
            "--repo", f"{GITHUB_OWNER}/{project.repo}",
            "--base", "main",
            "--head", BRANCH,
            "--title", COMMIT_TITLE,
            "--body", _pr_body(result),
        ],
        clone,
    )  # fmt: skip
    print(f"{project.repo}: {url.strip()}")  # noqa: T201
    return False


@dataclass(frozen=True)
class About:
    """What a repo's GitHub "About" box should say, and its branch clean-up setting.

    ``delete_branch_on_merge`` is GitHub's "Automatically delete head branches":
    on, a merged sync PR takes ``chore/series-standard`` with it, so the next
    ``series sync`` can push a fresh one.
    """

    repo: str
    description: str
    homepage: str
    topics: tuple[str, ...]
    delete_branch_on_merge: bool = True


def about_settings(series: list[Project]) -> list[About]:
    """Return the About settings for the hub and every project, in series order."""
    hub = About(HUB_REPO, HUB_DESCRIPTION, f"{SITE_ROOT}/", COMMON_TOPICS)
    return [
        hub,
        *(About(p.repo, p.description, p.site_url, p.all_topics) for p in series),
    ]


def about_drift(want: About, have: dict[str, object]) -> list[str]:
    """Return which About fields differ from ``have`` (a GitHub repo JSON object)."""
    topics = have.get("topics")
    current = (
        sorted(str(t) for t in cast("list[object]", topics)) if isinstance(topics, list) else []
    )
    fields = [
        ("description", want.description, have.get("description") or ""),
        ("homepage", want.homepage, have.get("homepage") or ""),
        ("topics", sorted(want.topics), current),
        (
            "delete_branch_on_merge",
            want.delete_branch_on_merge,
            have.get("delete_branch_on_merge") is True,
        ),
    ]
    return [name for name, wanted, actual in fields if wanted != actual]


def _about_one(want: About, *, check: bool) -> bool:
    """Check or set one repo's About box; return whether it differed."""
    path = f"repos/{GITHUB_OWNER}/{want.repo}"
    have = json.loads(_run(["gh", "api", path]))
    drift = about_drift(want, have)
    if not drift:
        print(f"{want.repo}: about is up to date")  # noqa: T201
        return False
    print(f"{want.repo}: about differs in {', '.join(drift)}")  # noqa: T201
    if check:
        return True
    _run(
        [
            "gh", "api", "-X", "PATCH", path,
            "-f", f"description={want.description}",
            "-f", f"homepage={want.homepage}",
            "-F", f"delete_branch_on_merge={str(want.delete_branch_on_merge).lower()}",
        ]
    )  # fmt: skip
    _run(
        [
            "gh", "api", "-X", "PUT", f"{path}/topics",
            *(arg for topic in want.topics for arg in ("-f", f"names[]={topic}")),
        ]
    )  # fmt: skip
    return False


def _cmd_about(args: argparse.Namespace) -> int:  # pragma: no cover
    chosen = [a for a in about_settings(load_series()) if args.repo in (None, a.repo)]
    if not chosen:
        print(f"error: no repo {args.repo!r}", file=sys.stderr)  # noqa: T201
        return 2
    drifted: list[bool] = []
    failed = False
    for want in chosen:
        try:
            drifted.append(_about_one(want, check=args.check))
        except SyncError as exc:
            failed = True
            print(f"{want.repo}: {exc}", file=sys.stderr)  # noqa: T201
    if failed:
        return 2
    return 1 if any(drifted) else 0


def _is_local_checkout(scratch: Path, series: list[Project]) -> bool:
    """Return whether ``scratch`` is, or is inside, one of the projects' local folders."""
    resolved = scratch.resolve()
    return any(
        resolved.is_relative_to(LOCAL_ROOT / p.folder)
        or resolved.is_relative_to(LOCAL_ROOT / p.repo)
        for p in series
    )


def _cmd_sync(args: argparse.Namespace) -> int:
    scratch_env = os.environ.get(SCRATCH_ENV)
    if not scratch_env:
        print(f"error: {SCRATCH_ENV} must be set to a scratch folder", file=sys.stderr)  # noqa: T201
        return 2
    series = load_series()
    scratch = Path(scratch_env)
    if _is_local_checkout(scratch, series):
        print(f"error: {SCRATCH_ENV} must not be a local checkout", file=sys.stderr)  # noqa: T201
        return 2
    try:
        # Checked against series.yml itself, so a test's short project list still loads it.
        glossary = load_glossary(GLOSSARY_FILE)
    except SeriesError as exc:
        print(f"error: {exc}", file=sys.stderr)  # noqa: T201
        return 2
    scratch.mkdir(parents=True, exist_ok=True)
    chosen = [p for p in series if args.repo in (None, p.repo)]
    if not chosen:
        print(f"error: no project with repo {args.repo!r}", file=sys.stderr)  # noqa: T201
        return 2
    drifted: list[bool] = []
    failed = False
    for project in chosen:
        try:
            drifted.append(_sync_one(project, series, scratch, check=args.check, glossary=glossary))
        except SyncError as exc:
            failed = True
            print(f"{project.repo}: {exc}", file=sys.stderr)  # noqa: T201
        except Exception as exc:  # noqa: BLE001 - one broken repo must not stop the others
            failed = True
            print(f"{project.repo}: {type(exc).__name__}: {exc}", file=sys.stderr)  # noqa: T201
    if failed:
        return 2
    return 1 if args.check and any(drifted) else 0


def _cmd_hub(args: argparse.Namespace) -> int:
    root = Path(args.root)
    try:
        drift = _plan_hub(root, load_series())
    except (SeriesError, BlockError) as exc:
        print(f"error: {exc}", file=sys.stderr)  # noqa: T201
        return 2
    for path, content in drift.items():
        if args.check:
            print(f"hub: drift in {path}")  # noqa: T201
            continue
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        print(f"wrote {target}")  # noqa: T201
    if not drift:
        print("hub: up to date")  # noqa: T201
    return 1 if args.check and drift else 0


def main(argv: list[str] | None = None) -> int:
    """Run the ``series`` command line."""
    parser = argparse.ArgumentParser(prog="series")
    commands = parser.add_subparsers(dest="command", required=True)
    sync = commands.add_parser("sync", help="apply the standard to every project")
    sync.add_argument("--check", action="store_true", help="report drift, change nothing")
    sync.add_argument("--repo", help="only this GitHub repo name")
    sync.set_defaults(run=_cmd_sync)
    hub = commands.add_parser(
        "hub",
        aliases=["home"],
        help="regenerate the hub's pages, README blocks, CLAUDE.md standard and nav",
    )
    hub.add_argument("--check", action="store_true", help="report drift, change nothing")
    hub.add_argument("--root", default=str(HUB_ROOT), help="the hub checkout (default: this one)")
    hub.set_defaults(run=_cmd_hub)
    about = commands.add_parser(
        "about", help="set each repo's GitHub description, website, topics and branch clean-up"
    )
    about.add_argument("--check", action="store_true", help="report drift, change nothing")
    about.add_argument("--repo", help="only this GitHub repo name")
    about.set_defaults(run=_cmd_about)
    args = parser.parse_args(argv)
    return int(args.run(args))


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
