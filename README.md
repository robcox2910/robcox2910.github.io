# Series Home

This repo builds the home page of the series and keeps the rules every project
shares, made by [Rob Cox](https://github.com/robcox2910).

Part of the [From scratch in Python](https://robcox2910.github.io/) series.

The list of projects lives in `series.yml`.

```bash
uv sync
uv run pytest
uv run series hub   # regenerate this repo's pages from series.yml
```

## Maintaining the series

`series.yml` is the single source of truth, and `templates/` holds the shared
standard. `series sync` writes them into every project (LICENSE, workflows,
pre-commit config, the README series and docs blocks, the CLAUDE.md standard,
the mkdocs theme and series nav, and the "What's Next" block at the end of
each `docs/tutorial.md`).

The "What's Next" block sits between `<!-- series:next-tutorial:start -->` and
`<!-- series:next-tutorial:end -->` and is always the last thing on the
tutorial page. It points at the project's own docs, then at the next
project's tutorial in `series.yml` order (using that project's `tutorial`
line), then at the hub's tutorials page; the last project in `series.yml`
gets an "end of the series" message instead. A hand-written
`## What's Next` section in a tutorial is replaced by the block (the PR
lists the lines it replaced), so put anything project-specific in
`## Make It Better` instead. The sync never creates a missing tutorial. When a sync changes a repo's
`pyproject.toml` it also runs `uv lock` there, so the PR carries a fresh
`uv.lock` (CI installs with `--locked`). `series hub` does the same for this repo:
the home page (`docs/index.md`), the property-testing page
(`docs/property-testing.md`), the tutorials page (`docs/tutorials.md`), the
glossary (`docs/glossary.md`, from `glossary.yml`), the README blocks, the CLAUDE.md standard and the
mkdocs series nav. Never edit a marked block by hand; edit the source and
re-run.

Each sync PR comes from the `chore/series-standard` branch. `series about`
turns on GitHub's "Automatically delete head branches", so merging the PR
removes the branch. If an old one is still on GitHub anyway, the sync checks
for an open pull request from it: with none, it replaces the leftover branch
(a `--force-with-lease` push against the tip it just saw); with one, it leaves
the branch alone and fails that repo, naming the open PR, so merge or close it
and run again.

### Add a Project

1. Start the new repo as a copy of an existing project. Then fix its
   `mkdocs.yml` `site_name`, `site_url`, `repo_url` and `repo_name` by hand: the
   sync owns only the theme and series-nav blocks in that file, not those keys.
2. Add the project to `series.yml` (learning order; `builds_on` may only name
   earlier projects; `teaches` is the short subject name for the README
   tables; `card` is one friendly sentence, 20 words at most, for its
   home-page card; `tutorial` finishes the sentence "You'll build ..." in 20
   words at most, for the tutorials page, and must describe what the
   project's `docs/tutorial.md` really builds; `tutorial_steps` is how many
   `## Step N` headings that tutorial has; `property` is the one-line rule its
   `docs/property-testing.md` walks through) and put its repo in one of the
   `HOME_GROUPS` in `src/series/sync.py`. `series hub` stops with an error
   until you do.
3. Turn on GitHub Pages with workflow builds:
   `gh api -X POST repos/robcox2910/<repo>/pages -f build_type=workflow`.
4. Sync the new repo, then every other repo (so their tables and navs list
   it), and merge each PR on green CI:
   `SERIES_SCRATCH=$(mktemp -d) uv run series sync --repo <repo>`, then
   `SERIES_SCRATCH=$(mktemp -d) uv run series sync`.
5. Regenerate the hub with `uv run series hub` and commit the result. The
   hub's tests fail while `docs/index.md`, `docs/property-testing.md`,
   `docs/tutorials.md`, `docs/glossary.md`, the README blocks, the CLAUDE.md
   standard or the mkdocs series nav differ from what `series.yml` and
   `glossary.yml` render.

To change the standard or the series list, edit `templates/` or `series.yml`,
then run step 4's full sync and step 5.

### Add a Glossary Term

`glossary.yml` holds the words that turn up in at least two projects, and
`series hub` renders them as `docs/glossary.md`, A to Z, each under a `###`
heading with its own anchor (`glossary.md#hash`), so other pages can link
straight to a word. Each entry needs a `term`, a `definition` (one sentence,
30 words at most, British spelling, true to how the series uses the word), an
optional `like` comparison ("Like ...", 20 words at most) and `see`: at least
two projects, one page each, given as the path inside that project's `docs/`
folder on main. Read the pages before you link them, and don't invent one:
the loader checks the project names and paths, and `series sync --check`
checks each page really exists.

### Check for Drift

`SERIES_SCRATCH=$(mktemp -d) uv run series sync --check` clones every project
and lists what would change (a stale `uv.lock` counts as drift, and so does a
`docs/tutorial.md` that is missing or whose `## Step N` count differs from
`tutorial_steps`: the hub can't see the other repos, so this is where a stale
count shows up; fix `series.yml` and re-run `series hub`; so does a page that
`glossary.yml` links but the project no longer has: point the link at the
page that explains the word now, or drop it, then re-run `series hub`). It exits 0
when all are clean, 1 on drift and 2 when a repo failed (each failure is named,
and the other repos still run). Use a fresh, empty `SERIES_SCRATCH` for every
run: an existing clone is refused, never reused. `uv run series hub --check`
does the same for this repo.

### Discoverability: Descriptions, Topics, Analytics and Social Cards

- Each project's `description` in `series.yml` becomes its docs site's
  `site_description` (the snippet search engines and link previews show) and
  its GitHub About text. The sync owns `site_description`.
- `uv run series about` sets every repo's GitHub description, website (its
  docs site) and topics (`COMMON_TOPICS` in `src/series/config.py`, then the
  project's own `topics`), and turns on "Automatically delete head branches"
  (`delete_branch_on_merge`), so a merged sync PR doesn't leave its branch
  behind. `--check` reports drift and changes nothing (a setting that is off
  counts); `--repo <repo>` limits it to one repo. It uses only `gh api` REST
  calls and needs a `gh` login with admin rights on the repos. The hub repo is
  included, so its merged feature branches are tidied away too.
- Analytics: `GOATCOUNTER_CODE` in `src/series/config.py` adds the GoatCounter
  script through `overrides/main.html` (the theme's `custom_dir`), which the
  sync writes into every project. One GoatCounter site counts every site in the series;
  pages are told apart by path. Clear the code to remove the script.
- Social cards: the theme block turns on Material's `social` plugin only when
  `SOCIAL_CARDS` is set, so local `mkdocs serve` needs no cairo. The shared
  `docs.yml` installs cairo and sets it, so cards appear once `v1` points at a
  commit with that change. Because the theme block now holds `plugins:`, a
  project must not add its own `plugins` key; add the plugin to the template.
- The card design is `layouts/series.yml`, which the sync owns in every repo
  (the hub's copy is kept fresh by `series hub`); edit
  `templates/layouts_series.yml`, never a repo's copy. The theme block passes
  each project's `card` line from `series.yml` to the layout, so a project's
  home card shows its name and that line; the hub's card shows
  `HUB_CARD_LABEL` from `src/series/config.py` above the series name. Custom
  layouts need Material 9.7 or later (`docs.yml` pins `MATERIAL_VERSION`).
- The card fonts are downloaded from Google Fonts on the first build, then
  cached in `.cache/plugin/social` (the workflow caches it, keyed on the
  Material version and the layout file). To try the cards locally, install
  cairo and run `SOCIAL_CARDS=true uvx --from mkdocs==1.6.1 --with
  "mkdocs-material[imaging]==9.8.*" mkdocs build --strict`; add `.cache/` to
  that repo's `.gitignore` (the sync doesn't own `.gitignore`).

### Accessibility

Every site shares one set of accessibility fixes for the Material theme, in
`templates/overrides_accessibility.html`. The sync writes them into each
project's `overrides/main.html` (the same file that carries GoatCounter), so
edit the template, never a repo's copy, and run the full sync. They:

- darken the grey used for code comments and operators in light mode, and
  lighten the number and built-in name colours in dark mode, so all code text
  reaches the 4.5:1 contrast WCAG asks for (`tests/test_accessibility.py`
  checks every colour against Material's code backgrounds);
- underline links in page text, so a link is not marked by colour alone;
- show the version and star count in the header, and the footer's "Made with"
  line, in colours that pass 4.5:1;
- give the search box's dialog a name ("Search"), which screen readers need.

Material itself labels every code block's copy button with an unnamed `<nav>`,
which axe reports as `landmark-unique`; that needs a change in Material, so it
is left alone here. Pages that use Mermaid diagrams should give each one an
`accTitle` and `accDescr`, and a diagram drawn in a code block should have a
sentence beside it that says the same thing in words.

### Publishing to PyPI

- Every project publishes as `fromscratch-<name>` (the `package` field in
  `series.yml`); the sync writes it into `[project] name`, so the two never
  drift. Import names and commands are unchanged (`import pydb`, `pyos`).
- The sync owns `.github/workflows/release.yml`: a `vX.Y.Z` tag builds the
  wheel and sdist, attaches them to a GitHub release and publishes to PyPI
  with trusted publishing (no tokens stored). It lives in each repo rather
  than behind `@v1` because PyPI trusted publishing does not accept a
  reusable workflow as the publisher.
- PyPI needs a trusted publisher per project, set up once on pypi.org:
  owner `robcox2910`, the repo name, workflow `release.yml`, environment
  `pypi`. A "pending" publisher works before the first upload.
- PyPI allows only three pending publishers at a time; a slot frees as
  soon as that project's first release publishes.
- Siblings depend on each other through PyPI (`fromscratch-<name>>=X.Y.Z`
  in `[project] dependencies`, no `[tool.uv.sources]`), so a wheel installs
  with plain pip. Release a sibling before anything that needs its new
  version, then raise the floor and `uv lock --upgrade-package` downstream.
- Install the whole series with `pip install fromscratch-pystack`.

### The `v1` Workflows

Projects call `python-ci.yml@v1` and `docs.yml@v1` from this repo, and `v1` is
a moving tag, so a change reaches every project at once.

- Test a workflow change before moving `v1`: push it on a branch, point one
  project's caller at that commit
  (`uses: robcox2910/robcox2910.github.io/.github/workflows/python-ci.yml@<sha>`)
  in a throwaway PR, and check its CI is green. Then move the tag:
  `git tag -fa v1 -m v1 <sha> && git push -f origin v1`.
- Consider tagging an immutable `v1.0.x` alongside each move, so a bad move
  can be undone by pointing `v1` back at the previous one.
- A breaking change (a new required input, or removed behaviour) gets a new
  `v2` tag, a template change to `@v2`, and one sync.
- This repo calls its own workflows locally (`ci.yml`, and `site.yml` for the
  home page) and never gets the `@v1` caller files.

<!-- series:start -->
## Related Projects

This project is one of a series that builds real systems "from scratch in Python" to teach how they work. See the [series home](https://robcox2910.github.io/) for the full story.

| Project | What it teaches | Repository | Docs | PyPI |
| --- | --- | --- | --- | --- |
| PyOS | Operating systems | [py-os](https://github.com/robcox2910/py-os) | [Docs](https://robcox2910.github.io/py-os/) | [fromscratch-pyos](https://pypi.org/project/fromscratch-pyos/) |
| Pebble | Compilers and programming languages | [pebble-lang](https://github.com/robcox2910/pebble-lang) | [Docs](https://robcox2910.github.io/pebble-lang/) | [fromscratch-pebble](https://pypi.org/project/fromscratch-pebble/) |
| PyDB | Relational databases | [pydb](https://github.com/robcox2910/pydb) | [Docs](https://robcox2910.github.io/pydb/) | [fromscratch-pydb](https://pypi.org/project/fromscratch-pydb/) |
| PyKV | Key-value stores | [pykv](https://github.com/robcox2910/pykv) | [Docs](https://robcox2910.github.io/pykv/) | [fromscratch-pykv](https://pypi.org/project/fromscratch-pykv/) |
| PyDocDB | Document databases | [pydoc-db](https://github.com/robcox2910/pydoc-db) | [Docs](https://robcox2910.github.io/pydoc-db/) | [fromscratch-pydocdb](https://pypi.org/project/fromscratch-pydocdb/) |
| PyGraphDB | Graph databases | [pygraphdb](https://github.com/robcox2910/pygraphdb) | [Docs](https://robcox2910.github.io/pygraphdb/) | [fromscratch-pygraphdb](https://pypi.org/project/fromscratch-pygraphdb/) |
| PyTSDB | Time-series databases | [pytsdb](https://github.com/robcox2910/pytsdb) | [Docs](https://robcox2910.github.io/pytsdb/) | [fromscratch-pytsdb](https://pypi.org/project/fromscratch-pytsdb/) |
| PyVecDB | Vector databases | [pyvecdb](https://github.com/robcox2910/pyvecdb) | [Docs](https://robcox2910.github.io/pyvecdb/) | [fromscratch-pyvecdb](https://pypi.org/project/fromscratch-pyvecdb/) |
| PyColDB | Column-family databases | [pycoldb](https://github.com/robcox2910/pycoldb) | [Docs](https://robcox2910.github.io/pycoldb/) | [fromscratch-pycoldb](https://pypi.org/project/fromscratch-pycoldb/) |
| PyCrypt | Cryptography | [pycrypt](https://github.com/robcox2910/pycrypt) | [Docs](https://robcox2910.github.io/pycrypt/) | [fromscratch-pycrypt](https://pypi.org/project/fromscratch-pycrypt/) |
| PyNet | Computer networking | [pynet](https://github.com/robcox2910/pynet) | [Docs](https://robcox2910.github.io/pynet/) | [fromscratch-pynet](https://pypi.org/project/fromscratch-pynet/) |
| PyWeb | HTTP web servers | [pyweb](https://github.com/robcox2910/pyweb) | [Docs](https://robcox2910.github.io/pyweb/) | [fromscratch-pyweb](https://pypi.org/project/fromscratch-pyweb/) |
| PyGit | Version control | [pygit](https://github.com/robcox2910/pygit) | [Docs](https://robcox2910.github.io/pygit/) | [fromscratch-pygit](https://pypi.org/project/fromscratch-pygit/) |
| PySearch | Search engines | [pysearch](https://github.com/robcox2910/pysearch) | [Docs](https://robcox2910.github.io/pysearch/) | [fromscratch-pysearch](https://pypi.org/project/fromscratch-pysearch/) |
| PyMQ | Message queues | [pymq](https://github.com/robcox2910/pymq) | [Docs](https://robcox2910.github.io/pymq/) | [fromscratch-pymq](https://pypi.org/project/fromscratch-pymq/) |
| PyLLM | Language models (the brain) | [pyllm](https://github.com/robcox2910/pyllm) | [Docs](https://robcox2910.github.io/pyllm/) | [fromscratch-pyllm](https://pypi.org/project/fromscratch-pyllm/) |
| PyScheduler | Job scheduling | [pyscheduler](https://github.com/robcox2910/pyscheduler) | [Docs](https://robcox2910.github.io/pyscheduler/) | [fromscratch-pyscheduler](https://pypi.org/project/fromscratch-pyscheduler/) |
| PyCPU | Computers from logic gates | [pycpu](https://github.com/robcox2910/pycpu) | [Docs](https://robcox2910.github.io/pycpu/) | [fromscratch-pycpu](https://pypi.org/project/fromscratch-pycpu/) |
| PyStack | Full-stack integration | [pystack](https://github.com/robcox2910/pystack) | [Docs](https://robcox2910.github.io/pystack/) | [fromscratch-pystack](https://pypi.org/project/fromscratch-pystack/) |
<!-- series:end -->

<!-- docs:start -->
## Documentation

Full docs (with kid-friendly explanations of every idea): https://robcox2910.github.io/

## Install

Every project is on PyPI as `fromscratch-<name>`. Get the whole series at once:

```bash
pip install fromscratch-pystack
```
<!-- docs:end -->
