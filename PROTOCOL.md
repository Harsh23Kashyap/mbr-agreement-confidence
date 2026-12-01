# PROTOCOL

## Status at registration
UNRUN; locally frozen on 2026-12-01 by the seal in results/freeze.json. Only test indices 0 to 49 have been executed or scored (results/exposure-ledger.md).

## Question
On MBPP, does the share of sampled programs that agree with the MBR-EXEC winner on the first test input tell correct selections from wrong ones better than the winner's mean token log probability?

## Hypothesis
Agreement share has a higher AUROC than mean token log probability for predicting that the MBR-EXEC winner passes all 3 assertions. Mechanism: wrong programs tend to disagree with each other, so a large agreeing group concentrates sampled mass on one behavior; the winner's own log probability does not see the other 24 samples.

## Data
Released Codex (code-davinci-001) samples from Shi et al. 2022, MBPP test split, temperature 0.3, 3-shot, 25 seeds by 5 files (125 candidates per problem), and MBPP at google-research commit 64170b92c64837f51cec8bae8ac48bf6da8e6b54. Hashes in FEASIBILITY.md. Released-output replay; no model is sampled.

## Evaluation cohort
Rule fixed now: MBPP test indices 50 to 499 (task_id 61 to 510), all 450 problems not used in development. Development slice: indices 0 to 49, used for the baseline and the power check before the seal and excluded from the cohort. 450 is the smallest cohort that reaches the precision floor (projected 95% half width 0.059 on the AUROC difference, floor 0.06); 350 problems project to 0.067 and miss it.

## Methods
For each problem and each of 5 draws (random.seed 0 to 4, 25 of the 125 candidates): execute every candidate in the sandbox (10 s limit), select the MBR-EXEC winner (most first-input matches, ties to higher sum log probability), and record whether it passes all 3 assertions, its agreement share (matches over 25, the winner counted), and its mean token log probability up to the stop string. Code: src/mbr.py and scripts/run_extension.py.

## Control
The same winner's mean token log probability (MALL score), which is the strongest confidence available to a user from the same 25 samples without execution agreement. Both scores are computed on the identical records.

## Primary endpoint
AUROC(agreement share) minus AUROC(mean log probability) for predicting a pass of the MBR-EXEC winner, over the 2,250 records (450 problems by 5 draws). Numerical target: 95% interval lower bound above 0.

## Analysis plan
- Independent unit: problem. The 5 draws of one problem are clustered and resampled together.
- Method: AUROC by Mann-Whitney with ties counted as one half; 2,000 problem-level bootstrap resamples with Python random.Random(20261201); percentile 95% interval.
- Decision: supported if the lower bound is above 0; refuted if the upper bound is below 0; tie if the interval lies within plus or minus 0.06 (equivalence margin); otherwise inconclusive.
- Power: the development slice (50 problems) gave a difference of 0.028 with interval -0.153 to 0.200. Scaled by the square root of 50 over 450, the half width is about 0.059, so the minimum detectable difference at 80% power is about 0.08 (2.8 standard errors of about 0.03). The development estimate is below that, so inconclusive is a likely outcome and will be reported as such.
- Design change before the seal: the first draft used a 0.03 margin and required the lower bound above 0.03. The power check showed no cohort of at most 450 problems could resolve that, so the margin was widened to 0.06 and superiority was set against 0. Recorded here and in CONTINUATION.md.
- Mechanism check: AUROC of agreement share alone, 95% interval lower bound above 0.5. If it fails, the mechanism does not hold on this data and the primary result is not interpreted as support.
- Inconclusive: an interval crossing 0 and extending past the margin.

## Secondary measures
Per-method execution accuracy on the cohort (MBR-EXEC, ML, MALL, single sample), compared with Table 2. Selective accuracy at 50% coverage for each confidence score, descriptive only.

## Costs
Dev slice: 50 problems, 4,143 distinct programs, 232.7 s with 8 threads. Cohort: projected about 35 minutes of CPU on 8 threads, one run plus one clean rerun. No paid service, no model inference.

## Rerun tolerance
A clean rerun into a new directory must reproduce every pass label and agreement share exactly; execution accuracy and AUROC values must match to 1e-9. Any program whose outcome flips between runs (for example a timeout near 10 s) is listed, and the analysis is repeated with those problems removed.

## Failure handling
Runs refuse to start on a broken seal or an existing output directory. A crashed run is kept with its progress log and receipt; the retry goes to a new directory with AMENDMENT-1.md stating why. If the baseline ordering fails on the cohort (MBR-EXEC not above ML and single sample), the primary endpoint is still reported but flagged.

## Validation scope
Validated: label agreement with the released full-pass labels on 6,250 of 6,250 dev candidate slots; 9 unit tests on matching, selection, AUROC, safe pickle loading, sandboxed execution and runner refusals. Not validated: the authors' exact 25-of-125 draws, Python version effects on program behavior, any dataset other than MBPP, any model other than code-davinci-001.

## Unrun
- Extension on the cohort: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py <workspace>/cache/datasets/mbr-exec-mbpp-sample0.3 ./results/extension-run1`
- Clean rerun: the same command with output directory results/extension-rerun1.
- Selective accuracy at 50% coverage is described above but not yet coded; it will be added as a separate analysis script after the primary run, labelled secondary.
