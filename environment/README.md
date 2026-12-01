# Environment

Fresh macOS machine (Apple silicon, macOS 26.7.3 used here):

1. Install uv (0.11.31 used here) and Python 3.12 (`uv python install 3.12`).
2. `cd environment && uv sync --frozen` creates `.venv` from `uv.lock`. The code uses only the standard library; pytest 8.4.2 is the one locked dependency.
3. Fetch inputs into the shared cache (about 215 MB, no full 2.2 GB archive):
   `.venv/bin/python ../scripts/fetch_data.py <cache>/datasets/mbr-exec-mbpp-sample0.3 64170b92c64837f51cec8bae8ac48bf6da8e6b54`
   then compare `MANIFEST.json` in that folder with the hashes listed in FEASIBILITY.md.
4. Tests: `.venv/bin/python -m pytest -q ../tests`.
5. Generated programs run under `/usr/bin/sandbox-exec` (macOS only) with network denied and writes limited to a temp dir. On Linux the executor needs a different sandbox; that path is not written.

Release `.pkl` files are only read with an unpickler that refuses every class reference, or walked as opcodes.
