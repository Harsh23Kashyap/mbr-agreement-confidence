# Execution agreement as a confidence score for MBR-EXEC on MBPP

A local study of one paper: Shi, Fried, Ghazvininejad, Zettlemoyer and Wang, Natural Language to Code Translation with Execution (EMNLP 2022, arXiv 2204.11454v2). It replays the authors' released Codex (code-davinci-001) samples on MBPP, checks the paper's baseline, and measures one new quantity. No model was sampled; every number comes from re-executing and re-scoring released programs on one laptop.

## Question
MBR-EXEC picks, from 25 sampled programs, the one whose outputs agree with the most other samples. Does the share of samples that agree with the winner on the first test input tell correct selections from wrong ones better than the winner's mean token log probability?

## Finding
On 450 held-out MBPP test problems by 5 draws of 25 samples (2,250 selections), agreement share has an AUROC of 0.759 for predicting that the winner passes all 3 assertions. The control, the winner's mean token log probability on the same 2,250 records, has an AUROC of 0.668. The difference is 0.091, 95% problem-level bootstrap interval 0.040 to 0.143 (2,000 of 2,000 resamples kept). The sealed rule (lower bound above 0) calls this supported. The clean rerun did not match exactly: 7 record fields on 3 of 450 problems differ, its difference is 0.091 with interval 0.041 to 0.143, and the verdict is the same.

## What was reproduced, extended and built
- Reproduced (released-output replay, actual local execution): mean execution accuracy over 5 draws on the 450 problems is MBR-EXEC 58.0, MALL 50.4, ML 50.3, single sample 47.8. The paper's Table 2 reports MBR-EXEC 58.2 +/- 0.3 and single sample 47.7 +/- 1.5 over all 500 test problems. On a 50-problem development slice our pass labels matched the released labels on 6,250 of 6,250 candidate slots.
- Extended and measured: agreement share against mean log probability, as above, plus a mechanism check (share AUROC interval 0.718 to 0.802, lower bound above 0.5). Full write-up in FINDINGS.md and CLAIMS.md.
- Validated: validate/validate_extension.py imports nothing from the run code and recomputes the result from saved records: 32 of 32 checks pass and 6 of 6 planted corruptions are rejected.
- Application: website/ is a one-page draw bench. Pick a task and draw for two cases, read each case's tally of agreeing samples, compare them, step through the selection, and export a case card that website/tools/check_export.py checks against the records.

## Install and run
Requires macOS (the executor uses /usr/bin/sandbox-exec), uv and Python 3.12.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python scripts/fetch_data.py <cache>/datasets/mbr-exec-mbpp-sample0.3 64170b92c64837f51cec8bae8ac48bf6da8e6b54
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/run_extension.py <cache>/datasets/mbr-exec-mbpp-sample0.3 results/<new-run-dir>
python3 validate/validate_extension.py results/extension-run1 <out.json>
python3 validate/compare_rerun.py results/extension-run1 results/extension-rerun1 <out.json> "<rerun command>"
```

The fetch pulls about 215 MB by HTTP range reads, not the full 2.2 GB archive. One extension run took 2,232 s on the laptop used.

Site:
```
cd website && npm ci && npm run build && npm run check && npm run preview
```

## Evidence labels
`released-output replay` (the authors' released programs, re-executed), `actual local execution`, `separately implemented local validation`, `clean rerun`, `unrun`. No result here is labelled fresh reproduced.

## Limits
- One dataset (MBPP), one model, one temperature (0.3), the first test input only.
- AUROC measures ranking, not calibration; no accept-rate threshold was measured.
- The difference of 0.091 is close to the projected minimum detectable difference (about 0.08), so its size is uncertain even though its sign is resolved.
- The clean rerun differed on 3 of 450 problems (170, 473, 496); the cause is not established.
- 15 of 2,250 records have agreement share 0, because a winner that fails on the first input matches nothing.
- Novelty was not searched in depth. AlphaCode (arXiv 2203.07814) ranks by cluster size.

## Licenses and credits
Our code is MIT (LICENSE). The method follows facebookresearch/mbr-exec (MIT, commit a6dd311), read and reimplemented, not copied. MBPP comes from google-research (Apache 2.0). Released samples stay out of this repository. Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Written by Harsh Kashyap with AI assistance. Not affiliated with or endorsed by the paper's authors or their institutions.
