# BASELINE_FIDELITY

Written 2026-12-01 before the baseline ran. Verdict appended after.

## Reported
Shi et al. 2022 (arXiv 2204.11454v2), Table 2, MBPP test split, execution accuracy (all 3 assertions pass), 25 samples at temperature 0.3, mean over 5 draws from a 125-sample pool: MBR-EXEC 58.2 +/- 0.3, single sample 47.7 +/- 1.5. Figure 2a (read from the plot, approximate): ML about 50 to 52, MALL lower than ML at 25 samples. Reported ordering: MBR-EXEC above ML above single sample.

## Ours
- Released-output replay: the released Codex programs and log probabilities are re-executed and re-scored; no model is sampled.
- Development slice only: MBPP test problems at index 0 to 49 (task_id 11 to 60), 50 of 500.
- Pool: 25 seeds by 5 files = 125 candidates per problem; 5 draws of 25 with Python random.seed(0..4) and random.sample over the pool keys in sorted-path order, written fresh after the reference code's pattern. Whether these draws match the authors' draws is not checked.
- Execution: Python 3.12.13 (the paper does not state its version), macOS sandbox-exec with network and writes outside a temp dir denied, 10 s timeout, stripped environment. The paper reports 10 s and 128 GB on a Xeon core.
- Pass labels: our full-assertion pass for each candidate is compared with the released execfullpass.pkl label, read with an unpickler that refuses every class reference.

## Tolerance
Set before running:
1. Label agreement: our pass label equals the released label on at least 97% of the 6,250 (125 by 50) candidate slots that have a readable released label.
2. Ordering: on the 50-problem slice, mean over 5 draws, MBR-EXEC accuracy is above ML and above the single-sample mean.
3. Level: MBR-EXEC mean within 10 points of 58.2 and single-sample mean within 10 points of 47.7. The 10-point band is wide because 50 problems give a binomial standard error near 7 points.
If 1 fails, the pipeline is fixed before anything else. If 2 fails with 1 passing, the slice is reported as not showing the ordering and the extension is not sealed without a recorded reason.

## Verdict
Run 2026-12-01, label: released-output replay, actual local execution. Output in results/baseline-dev/ (summary.json, records.jsonl, exec.jsonl, fidelity-diffs.json, progress.jsonl); receipt results/receipts/baseline-dev.json.gz. 4,143 distinct programs executed in 232.7 s with 8 threads.

| Measure (50 problems, 5 draws of 25) | Ours: mean (sd over draws) | Reported (500 problems) |
|---|---|---|
| MBR-EXEC | 58.0 (1.4) | 58.2 +/- 0.3 |
| ML | 45.2 (2.3) | about 50 to 52 (Figure 2a) |
| MALL | 50.0 (3.7) | below ML (Figure 2a) |
| Single sample | 44.4 (0.8) | 47.7 +/- 1.5 |

1. Label agreement: 6,250 of 6,250 candidate slots match the released full-pass labels (0 unreadable). Within tolerance.
2. Ordering: MBR-EXEC 58.0 above ML 45.2 above single sample 44.4. Within tolerance.
3. Level: MBR-EXEC 0.2 points and single sample 3.3 points from the reported values. Within tolerance.

Verdict: within tolerance on all three checks. One difference outside the stated checks: on this 50-problem slice MALL (50.0) is above ML (45.2), while Figure 2a shows MALL below ML at 25 samples. With 50 problems and draw sd of 2.3 to 3.7 this gap is not resolved and is not used for any decision.
