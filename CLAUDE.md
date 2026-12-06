# Claude Code Instructions

<!-- standard:start -->
## Code Style

- All public functions, methods, classes, and modules **must** have a docstring
- Use imperative mood: "Return the result." not "Returns the result."
- One-line docstrings for simple functions; multi-line with summary + details for complex ones
- Follow the Google docstring convention (D211, D212 selected via ruff)

## Linting

- Ruff enforces a comprehensive rule set -- run `uv run ruff check .` before committing
- Pyright runs in strict mode -- run `uv run pyright src tests` before committing
- All violations must be fixed, not ignored. Exceptions are the repo-owned `ignore` and `per-file-ignores` lists in `pyproject.toml`, which belong to this repo; the series sync never edits them

## Testing

- TDD workflow: Red-Green-Refactor
- Coverage is enforced by pytest-cov; the floor in `pyproject.toml` is repo-owned
- Test classes and methods also require docstrings
- Use named constants instead of magic values (PLR2004)
- Run `uv run pytest` before committing
- Property-based tests (Hypothesis) live in `tests/test_properties.py` and `tests/test_model.py`; the shared profiles are in the root `conftest.py` (owned by `series sync`). Run `uv run pytest --hypothesis-profile=thorough` before a release.

## Commits

- Use conventional commits: `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `ci:`, `chore:`
- All changes go via PR from a feature branch (main is protected); merge when CI is green

## Dependencies

- Package manager: uv
- Run `uv sync --all-extras` after modifying dependencies
- `uv.lock` is committed; CI and pre-commit audit it with pip-audit through `uvx`, so pip-audit is not a project dependency
- Sibling projects, where used, are their PyPI releases (`fromscratch-<name>>=X.Y.Z`); never use `path` or git sources

## Releasing

- A release is a `vX.Y.Z` tag on main after the PR is merged
- Docs-only and tooling-only changes do not get a release tag
- Docs are built with `mkdocs build --strict` and deployed to GitHub Pages by the docs workflow
<!-- standard:end -->

This repo is the series home: `series.yml` lists the projects, `src/series` loads it.

## series.yml

- Order is learning order; `builds_on` may only name projects listed earlier

## Maintaining the series

- Full runbook: "Maintaining the series" in `README.md`
- `uv run series hub` regenerates this repo's `docs/index.md`, `docs/property-testing.md`, `docs/tutorials.md`, `docs/glossary.md` (from `glossary.yml`), `docs/robots.txt` (every sitemap), README series/docs blocks, CLAUDE.md standard block and mkdocs series nav from `series.yml`; `tests/test_hub.py` fails when any of them drift, so re-run it after every `series.yml` or template edit
- Add a project: copy a repo, then fix its mkdocs `site_name`/`site_url`/`repo_url`/`repo_name` (the sync doesn't own them); add it to `series.yml` (with its `property` one-liner, a plain-English `card` line of at most 20 words for the home page, a `tutorial` line of at most 20 words finishing "You'll build ..." from what its `docs/tutorial.md` really builds, and `tutorial_steps`, the number of `## Step N` headings in that tutorial) and to `HOME_GROUPS` in `src/series/sync.py` (an ungrouped project is an error); enable Pages with `gh api -X POST repos/robcox2910/<repo>/pages -f build_type=workflow`; `series sync --repo <repo>`; full `series sync`; `series hub`
- `series sync` and `series sync --check` need a fresh, empty `SERIES_SCRATCH` each run (an existing clone is refused); `--check` exits 0 clean, 1 drift (a stale `uv.lock`, or a `docs/tutorial.md` that is missing or has a different step count from `tutorial_steps`, or a page `glossary.yml` links that the repo lacks, counts), 2 a repo failed; when a sync changes a repo's `pyproject.toml` it runs `uv lock` there and commits the lock
- The sync also owns the `## What's Next` block (`<!-- series:next-tutorial:start/end -->`) that ends every project's `docs/tutorial.md`: docs home, next tutorial in `series.yml` order, the hub's tutorials page (the last project gets an end-of-series message); it replaces a hand-written `## What's Next`, so project-specific pointers belong in `## Make It Better`
- `v1` policy: test a workflow change by pointing one project PR's caller at the branch commit SHA before moving `v1`; consider immutable `v1.0.x` tags alongside; a breaking change gets `v2`, a template change and one sync
- `uv run series about` sets each repo's GitHub description, website and topics from `series.yml` and turns on `delete_branch_on_merge` (hub included), REST calls only; `series sync` replaces a leftover `chore/series-standard` with no open PR (`--force-with-lease`) and fails the repo, naming the PR, when one is open; the sync also owns `site_description` in every `mkdocs.yml`, the `plugins` key (inside the theme block, carrying each project's `card` line for its social card), `layouts/series.yml` (the social card design, from `templates/layouts_series.yml`) and `overrides/main.html` (the shared accessibility fixes from `templates/overrides_accessibility.html`, then GoatCounter from `GOATCOUNTER_CODE` in `src/series/config.py`)
- PyPI: each project publishes as `fromscratch-<name>` (`package` in `series.yml`, written into `[project] name` by the sync); the sync also owns `.github/workflows/release.yml` (tag `vX.Y.Z` -> build, GitHub release, PyPI trusted publishing with environment `pypi`). See "Publishing to PyPI" in `README.md`
- This repo's site deploys via `.github/workflows/site.yml` (which calls the local `docs.yml`), so "the docs workflow" in the standard above means `site.yml` here; the hub keeps its own `ci.yml`/`site.yml` and never gets the `@v1` caller files

## glossary.yml

- Terms used in at least two projects; each `see` link is a page inside that project's `docs/` on main (read it first, never invent one); runbook: "Add a Glossary Term" in `README.md`

## Project notes

- Docstrings are kid-friendly as well as Google-style
- Coverage must stay at or above 90%
- Always use `uv run` (system python3 is too old)
