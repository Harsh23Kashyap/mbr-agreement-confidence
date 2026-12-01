# GAP

## Demonstrated
Shi, Fried, Ghazvininejad, Zettlemoyer and Wang (EMNLP 2022, arXiv 2204.11454v2) select one program from a pool of Codex (code-davinci-001) samples by minimum Bayes risk over execution results (MBR-EXEC). Two candidates agree when they return equal values on the test inputs; only inputs are used, never expected outputs. On MBPP (500 test problems, 3 assertions each), Table 2 reports execution accuracy of 58.2 +/- 0.3 for MBR-EXEC over 25 samples at temperature 0.3, against 47.7 +/- 1.5 for a single sample and 47.3 +/- 2.5 for greedy decoding, averaged over 5 draws from a pool of 125 samples per problem. Figure 2a places maximum likelihood (ML) near 50 to 52 and mean log probability (MALL) lower. Assumptions: a frozen model, the first test input of each problem, a 10 s execution limit.

## Reproducible here
The authors released the Codex samples with token log probabilities (mbr-exec-release.zip). The MBPP temperature 0.3 test files (25 seeds by 5 files, 375 members, 44.8 MB compressed) can be pulled with HTTP range reads. Re-executing the released programs in a sandboxed subprocess and re-scoring selection needs no model call and runs on a CPU laptop. This is a released-output replay, not a fresh reproduction of sampling.

## Weakness
MBR-EXEC always returns a program. The paper reports how often the chosen program is right on average, not whether the size of the agreeing group tells a user when to trust a given choice. On MBPP about 4 in 10 selections are wrong, and the method gives no per-problem confidence. Section 4.4.3 also shows that part of the gain comes from picking executable programs, so it is open whether agreement carries information beyond executability and model likelihood.

## Prior work
The paper itself does not report a per-problem confidence from the agreement count. AlphaCode (Li et al. 2022, arXiv 2203.07814), cited in the paper, clusters programs by outputs on generated inputs and submits from the largest clusters; it uses cluster size to rank, not as a calibrated confidence. Jiang et al. 2020 (TACL), also cited, studies calibration of language model answers, not code execution agreement. No search of later work was done at quick depth, so later papers on agreement as confidence may exist.

## Outcomes
Useful: the agreement share of the MBR-EXEC winner ranks correct above wrong selections better than the winner's mean token log probability, by more than the equivalence margin set in PROTOCOL.md. Tie: the paired difference falls inside the margin. Failure: log probability ranks better, or the baseline replay misses the reported ordering (MBR-EXEC above ML above single sample), in which case the extension is not run.
