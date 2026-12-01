# FEASIBILITY

## Tools
- macOS 26.7.3, Apple silicon, CPU only.
- uv 0.11.31; Python 3.12.13 in environment/.venv (uv-managed CPython); pytest 8.4.2, the one locked dependency (environment/uv.lock). Everything else is the standard library.
- /usr/bin/sandbox-exec for running generated programs with network denied.

## Install commands used
- `cd environment && uv sync` (venv and uv.lock already present from the design stage; `uv sync --frozen` reproduces it).
- Fetch: `python3 -m prt heavy -- python3 scripts/fetch_data.py <cache>/datasets/mbr-exec-mbpp-sample0.3 64170b92c64837f51cec8bae8ac48bf6da8e6b54`, run 2026-12-01, exit 0.

## Pinned inputs
| Input | Source | Revision | sha256 |
|---|---|---|---|
| Released Codex samples, MBPP, temperature 0.3, test split, 25 seeds by 5 files, plus configs.pkl per seed (400 members, 206 MB on disk) | https://dl.fbaipublicfiles.com/mbr-exec/mbr-exec-release.zip via HTTP range reads | archive of 2,175,964,552 bytes, Last-Modified 20 Oct 2022 | per file in cache/datasets/mbr-exec-mbpp-sample0.3/MANIFEST.json; that manifest's own sha256 is 00f7aed562a58050c363c9f23dc19fe97d88af2e6fa53500682fabc23b6f6356 |
| MBPP (974 problems) | https://github.com/google-research/google-research/tree/master/mbpp | commit 64170b92c64837f51cec8bae8ac48bf6da8e6b54 | ccf64ceae9c5403bf50a044cb6d505bfd2a2963ee58338ba268fd65beab92a9f |
| mbr-exec reference code (read, not run) | https://github.com/facebookresearch/mbr-exec | a6dd31183661f94d30021066e568e03759a788ae | MIT |

Licenses: the google-research repository LICENSE at that commit is Apache 2.0; the mbpp/README.md at that commit names no separate license. The release archive has no license file of its own. Inputs stay in the shared cache and are not copied into public files.

## Preflight
- Tests: 9 of 9 pass (`.venv/bin/python -m pytest -q ../tests`), including a sandbox check that a program opening a socket does not return normally.
- Baseline on 50 test problems: 232.7 s for 4,143 distinct programs. Projected cost of the 450-problem evaluation cohort: about 9 times that, near 35 minutes with 8 threads. Projection, unrun.
- Disk: 206 MB in the shared cache; the package holds only results.
