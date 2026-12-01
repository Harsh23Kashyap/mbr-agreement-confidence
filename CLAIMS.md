# CLAIMS

Every sentence and number for the site or the email. Evidence paths are relative to the package.

## primary-endpoint-auroc-difference
On 450 held-out MBPP problems by 5 draws (2,250 selections), the agreement share of the MBR-EXEC winner has an AUROC of 0.759 for predicting a correct selection, against 0.668 for the winner's mean token log probability: a difference of 0.091, 95% interval 0.040 to 0.143. The clean rerun did not match exactly (difference 0.091, interval 0.041 to 0.143).

- Label: released-output replay, actual local execution
- Evidence: results/extension-run1/summary.json#/auroc_share; results/extension-run1/summary.json#/auroc_avg_logprob; results/extension-run1/summary.json#/diff; results/extension-run1/summary.json#/ci95; results/extension-rerun1/summary.json#/diff; results/extension-rerun1/summary.json#/ci95; results/rerun.json#/matched
- Display values: 450, 5, 2,250, 0.759, 0.668, 0.091, 95%, 0.040, 0.143, 0.041

## C-control-logprob
The control, mean token log probability of the same winner, has an AUROC of 0.668 in both the first run and the clean rerun.

- Label: released-output replay, actual local execution, clean rerun
- Evidence: results/extension-run1/summary.json#/auroc_avg_logprob; results/extension-rerun1/summary.json#/auroc_avg_logprob
- Display values: 0.668

## mechanism-check-share-auroc
Agreement share alone has an AUROC interval of 0.718 to 0.802, above 0.5; the clean rerun did not match exactly but gives the same rounded interval.

- Label: released-output replay, actual local execution
- Evidence: results/extension-run1/summary.json#/mechanism_share_auroc_ci95; results/extension-rerun1/summary.json#/mechanism_share_auroc_ci95
- Display values: 0.718, 0.802, 0.5

## C-validator
A separately written validator recomputed the result from the saved records: 32 of 32 checks pass and 6 of 6 planted corruptions are rejected.

- Label: separately implemented local validation
- Evidence: results/extension-run1-validation.json#/passed; results/extension-run1-validation.json#/checks; results/extension-run1-validation.json#/corruption_tests
- Display values: 32, 32, 6, 6

## C-baseline
Mean execution accuracy over 5 draws on the 450 problems: MBR-EXEC 58.0, MALL 50.4, ML 50.3; the paper reports MBR-EXEC 58.2 on 500 problems.

- Label: released-output replay, actual local execution, clean rerun
- Evidence: results/extension-run1/summary.json#/mean/mbr_exec; results/extension-run1/summary.json#/mean/mall; results/extension-run1/summary.json#/mean/ml; results/extension-rerun1/summary.json#/mean; BASELINE_FIDELITY.md
- Display values: 5, 450, 58.0, 50.4, 50.3, 58.2, 500

## secondary-single-sample-accuracy
Single-sample accuracy is 47.8 against 47.7 in the paper; the clean rerun did not match exactly (47.80 against 47.81).

- Label: released-output replay, actual local execution
- Evidence: results/extension-run1/summary.json#/mean/sample; results/extension-rerun1/summary.json#/mean/sample; BASELINE_FIDELITY.md
- Display values: 47.8, 47.7, 47.80, 47.81

## C-label-agreement
On the 50-problem development slice, our pass label matched the released label on 6,250 of 6,250 candidate slots.

- Label: released-output replay, actual local execution
- Evidence: BASELINE_FIDELITY.md; results/baseline-dev/fidelity-diffs.json
- Display values: 50, 6,250

## C-rerun-nonmatch
The clean rerun did not match: 7 record fields on 3 of 450 problems differ, and with those 3 removed both runs give the identical difference 0.090, interval 0.037 to 0.141.

- Label: clean rerun
- Evidence: results/rerun.json#/problems_with_outcome_flips; results/rerun-disposition.json#/summary; results/rerun-sensitivity.json#/run/diff; results/rerun-sensitivity.json#/rerun/ci95
- Display values: 7, 3, 450, 0.090, 0.037, 0.141

## C-unrun
Selective accuracy at 50% coverage, other datasets and other temperatures are unrun.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 50%
