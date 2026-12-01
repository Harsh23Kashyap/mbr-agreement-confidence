# SUBSTANCE

## What an expert learns
On 450 MBPP problems with released Codex samples, the share of the 25 samples that agree with the MBR-EXEC winner ranks its correct selections above wrong ones better than the winner's own mean log probability (AUROC 0.759 against 0.668, difference 0.091, 95% interval 0.040 to 0.143), so the execution agreement the method already computes also works as a per-problem confidence signal.

## Strongest objection
Agreement share may mostly detect easy problems and executable programs rather than add information a user could not get otherwise: 15 of 2,250 records have share 0 because the winner fails on the first input, and the comparison is against log probability only, not against a simple executability or problem-difficulty baseline. AUROC also says nothing about calibration, and the result covers one dataset, one model and one temperature.

## Auditor verdict
Accept. All 9 of 9 claims in claims.json resolve to existing evidence files and pointers, and the values at those pointers round to the displayed numbers. The primary claim states the result, the control beside it, and that the clean rerun did not match (3 of 450 problems differ; with those removed both runs give 0.090, interval 0.037 to 0.141). The strongest objection above is real and is stated on the site as a limit, not hidden. Thin points kept as limits, not reasons to park: one dataset, one model, one temperature; no executability or difficulty baseline; selective accuracy at 50% coverage unrun.
