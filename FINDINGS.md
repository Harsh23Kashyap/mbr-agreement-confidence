# Findings

Paper: Shi, Fried, Ghazvininejad, Zettlemoyer and Wang, Natural Language to Code Translation with Execution (EMNLP 2022, arXiv 2204.11454v2). Code: facebookresearch/mbr-exec at a6dd311 (MIT). Label for every number below: released-output replay, actual local execution. The released Codex (code-davinci-001) programs and log probabilities were re-executed and re-scored on a laptop; no model was sampled.

## Primary result
Question: on MBPP, does the share of the 25 sampled programs that agree with the MBR-EXEC winner on the first test input tell correct selections from wrong ones better than the winner's mean token log probability?

On 450 held-out MBPP test problems by 5 draws of 25 samples (2,250 selections), agreement share has an AUROC of 0.759 for predicting that the MBR-EXEC winner passes all 3 assertions. The control, the same winner's mean token log probability, has an AUROC of 0.668 on the identical 2,250 records. The difference is 0.091, with a 95% problem-level bootstrap interval of 0.040 to 0.143 (2,000 of 2,000 resamples kept). The sealed rule called the result supported if the lower bound was above 0, so it is supported. The clean rerun did not match exactly (see below); its difference is 0.091 with interval 0.041 to 0.143, and the verdict is the same.

Mechanism check: agreement share alone has an AUROC interval of 0.718 to 0.802, lower bound above 0.5, so it passes. The clean rerun did not match exactly for this value either; the rerun interval is 0.718 to 0.802.

A separately written validator with no imports from the run code recomputed the primary result from the saved records: 32 of 32 checks pass, values match to 1e-9, and 6 of 6 planted corruptions are rejected.

## Baseline beside it
On the same 450 problems, mean execution accuracy over 5 draws: MBR-EXEC 58.0, mean log probability selection (MALL) 50.4, maximum likelihood (ML) 50.3, single sample 47.8. The paper's Table 2 reports MBR-EXEC 58.2 +/- 0.3 and single sample 47.7 +/- 1.5 over all 500 test problems. On the 50-problem development slice, our pass label matched the released label on 6,250 of 6,250 candidate slots. The single-sample value is also one the clean rerun did not match exactly (47.80 against 47.81). MBR-EXEC, ML and MALL labels were identical in both runs.

One difference in setup: the paper's Figure 2a shows MALL below ML at 25 samples; here they are 50.4 and 50.3, a gap of 0.1 points that is smaller than the ML spread over draws (sd 1.3). Our draws of 25 from the 125-sample pool were written fresh and were not checked against the authors' draws, and our Python version (3.12.13) may differ from theirs.

## What failed
The clean rerun did not match under the exact rule set before the run. 7 record fields on 3 of 450 problems (170, 473, 496) differ: 6 agreement shares by 1/25 and 1 single-sample accuracy by 2/25. The cause is not established; a program whose outcome changes between runs, such as a timeout near the 10 s limit while other jobs shared the machine, is the suspect and is unverified. With those 3 problems removed, both runs give the identical difference 0.090, interval 0.037 to 0.141. The affected results are the primary difference, the mechanism interval and single-sample accuracy.

15 of 2,250 records (4 problems) have agreement share 0 rather than at least 1/25, because a winner whose run on the first input fails matches nothing, itself included. All 15 have 0 of 25 samples passing.

## Limits
- One dataset (MBPP), one model (code-davinci-001), one temperature (0.3), the first test input only. No other dataset was tested.
- AUROC measures ranking, not calibration. Whether a share threshold gives a usable accept rate was not measured.
- The difference of 0.091 is close to the minimum detectable difference the power check projected (about 0.08), so the size is uncertain even though the sign is resolved.
- Novelty was not searched at quick depth. AlphaCode (arXiv 2203.07814) ranks by cluster size; later work on agreement as confidence may exist.

## Unrun
- Selective accuracy at 50% coverage for each score (secondary, not coded).
- A per-candidate execution diff to name the programs that flipped between runs. The runs do not save per-candidate outputs, so this needs a third execution of problems 170, 473 and 496: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py <workspace>/cache/datasets/mbr-exec-mbpp-sample0.3 ./results/extension-rerun2` (full cohort; the script has no per-problem filter and saves no per-candidate outputs, so it would need a change first).
- Any other dataset or temperature from the paper; none was fetched.
