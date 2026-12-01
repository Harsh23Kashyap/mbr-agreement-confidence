# IDEAS

## Candidates
1. Agreement share as confidence. Use the fraction of the 25 candidates whose first-input output equals the MBR-EXEC winner's output to predict whether the winner passes all 3 assertions. Compared against the winner's mean token log probability. Runs on released outputs only.
2. Test-input budget. Measure how MBR-EXEC accuracy changes when the first input is replaced by the second or third assertion's input, per problem. The paper reports 2 or 3 inputs give no significant change (Section 4.4.4, Figure 6), so the expected gain is small.
3. Executable-only ML. Restrict ML to candidates that run without error on the first input and compare against MBR-EXEC on the same draws. The paper already reports this (Section 4.4.3, Figure 5), so it is a replication check, not a new question.
4. Pool size for confidence. Measure whether the agreement-share signal from candidate 1 holds at 5 and 10 samples, which is what a cheaper user would run.

## Novelty check
Not searched (quick depth). The closest paper met in the reading is AlphaCode (Li et al. 2022, https://arxiv.org/abs/2203.07814), which ranks programs by output-cluster size but does not report cluster size as a per-problem confidence on MBPP. Candidates 2 and 3 are already covered in the chosen paper itself.

## Chosen hypothesis
Candidate 1. Mechanism: MBR-EXEC picks the output value shared by the most samples. If sampled programs that are wrong tend to be wrong in different ways, a large agreeing group means more of the model's sampled mass lands on one behavior, and that behavior is more often correct. The selected program's mean token log probability measures fluency of one string and does not see the other 24 samples. Prediction: on held-out MBPP test problems, AUROC of the agreement share for predicting a pass of the MBR-EXEC winner exceeds the AUROC of its mean log probability. The outcomes are told apart by the paired AUROC difference against the equivalence margin in PROTOCOL.md: above the margin supports the hypothesis, inside it is a tie, below it refutes it.
