# Data and licenses

| Item | Source | Revision | License | Where it lives |
|---|---|---|---|---|
| Study code (src/, scripts/, tests/, validate/, website/) | written for this study | this repository | MIT (LICENSE) | here |
| mbr-exec reference code | github.com/facebookresearch/mbr-exec | a6dd31183661f94d30021066e568e03759a788ae | MIT, Copyright (c) 2022 Freda Shi | read only; not copied into public files |
| Released Codex samples, MBPP, temperature 0.3, test split, 25 seeds, plus configs.pkl (400 archive members) | dl.fbaipublicfiles.com/mbr-exec/mbr-exec-release.zip | archive as fetched 2026-12-01 | no license file of its own | shared cache, not in this repository |
| MBPP | github.com/google-research/google-research, mbpp folder | 64170b92c64837f51cec8bae8ac48bf6da8e6b54 | repository license Apache 2.0; the mbpp README names no separate license | shared cache, not in this repository |
| Paper | arXiv 2204.11454v2 | v2 | arXiv distribution license | not in this repository |

`scripts/fetch_data.py` writes MANIFEST.json with per-file hashes beside the data; FEASIBILITY.md records that manifest's sha256 (00f7aed562a58050c363c9f23dc19fe97d88af2e6fa53500682fabc23b6f6356) and the MBPP file hash. Saved results in results/ are our own outputs; records.jsonl holds per-selection scores and pass labels, not the released program text.

Release `.pkl` files are only read with an unpickler that refuses every class reference.
