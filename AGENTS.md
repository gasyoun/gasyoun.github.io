# AGENTS.md — gasyoun.github.io

_Last updated: 2026-12-07_

## Core pointers

- **Site & links**: Public GitHub Pages root-served from `master` (`https://gasyoun.github.io`, static files only). All org HTML links point here, never blob URLs.
- **Landing route**: PR + auto-merge on `master` (H4086 allowlist v2).
- **Generated pages**: `campus/` and `mastery/` render from [`scripts/campus/`](https://github.com/gasyoun/gasyoun.github.io/tree/master/scripts/campus) — **edit generator/data, never the HTML**. Canonical mastery page = `mastery_map_build.py`; stats variant = `mastery_build.py`.
- **Memory store**: [`.claude/projects/gasyoun.github.io/memory/`](https://github.com/gasyoun/gasyoun.github.io/tree/master/.claude/projects/gasyoun.github.io/memory) — write durable/dangerous facts there and index in `MEMORY.md` (H4547).
- **Invariants**: `pytest tests/test_repo_invariants.py`.

## Domain hazards

- **`master` is the ONLY truth**: Default branch and GitHub Pages source; hourly refresh lanes (`cpu-page`, `handoff-status`, `estate-site`) push directly to `master`.
- **Do NOT use or recreate `main`**: `main` was a retired decoy branch (`archive/main-diverged-19-11`, 1450-pick rebase wall). Always target `origin/master` for PRs, rebases, and push-loops.

_Dr. Mārcis Gasūns_
