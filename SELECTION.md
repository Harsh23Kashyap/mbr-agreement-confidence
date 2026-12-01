# SELECTION

Quick depth (Harsh, 1 Dec): two candidates shortlisted, the first that passes the gate is taken. No survey of the full publication list.

Gate: Daniel Fried is a verified author; open-access paper; code with a license file; public data; primary experiment re-scorable on a CPU-only Apple laptop with free pip tools in about 15 minutes per run (30 minutes with the clean rerun), with no model inference.

An automated author match pointed to a different person and was not used.

## Candidate 1: Natural Language to Code Translation with Execution (MBR-EXEC)

- Venue and year: EMNLP 2022; arXiv 2204.11454v2 (1 Nov 2022), https://arxiv.org/abs/2204.11454
- Authors: Freda Shi (Meta AI, TTIC), Daniel Fried (Meta AI, Carnegie Mellon University), Marjan Ghazvininejad (Meta AI), Luke Zettlemoyer (Meta AI, University of Washington), Sida I. Wang (Meta AI). Fried is second of 5 authors; the paper's first page lists his CMU address.
- Code: https://github.com/facebookresearch/mbr-exec, commit a6dd31183661f94d30021066e568e03759a788ae. LICENSE file read: MIT, "Copyright (c) 2022 Freda Shi".
- Released outputs: https://dl.fbaipublicfiles.com/mbr-exec/mbr-exec-release.zip (2,175,964,552 bytes, HTTP 200 on 2026-12-01). The central directory lists 17,981 entries; one MBPP seed folder (for example mbr-exec-release/mbpp/seed-0/3-shot, 238 files) is about 20 MB compressed and can be pulled alone with HTTP range reads, so the 2.2 GB archive never needs to land on disk. The archive has no license file of its own; the repository README offers it as "our collected Codex data" under the MIT repository. Treat it as released research outputs and keep it in private/ or cache/.
- Data: MBPP (Austin et al. 2021), https://github.com/google-research/google-research/tree/master/mbpp, license not yet read from a LICENSE file; to confirm in the design stage before any copy into public files.
- Feasibility gate: PASS.
  - Authorship: verified on the paper's first page.
  - Access: open arXiv PDF.
  - Artifact: MIT code; released Codex samples with log probabilities.
  - Compute fit: the primary MBPP result re-executes released Python programs (500 test problems, 25 samples each at temperature 0.3, so 12,500 short executions with a 10 s cap) and re-scores selection methods. No model call. Estimated well under 15 minutes on a laptop with a process pool; this is an estimate, unrun.
  - Scale: the effect (MBR-EXEC 58.2 vs sampling 47.7 execution accuracy on MBPP, Table 2) is visible at 25 samples per problem, the paper's own setting.
  - Risk noted: the release ships .exec.pkl pickles. Loading third-party pickles runs code, so the reproduction re-executes the jsonl programs in a sandboxed subprocess with no network instead of unpickling.
- Substance scores: scientific value 22/30 (a selection rule that needs test inputs but no test outputs, tested on three languages), centrality 18/25 (code generation is a core group theme; Fried is not first author), headroom 15/20 (a test-input budget or semantic-equivalence variant can be measured on the same outputs), scale invariance 13/15, application and fit 8/10. Total 76/100.

## Candidate 2: Coder Reviewer Reranking for Code Generation

- Venue and year: arXiv 2211.16490v1, https://arxiv.org/abs/2211.16490 (venue not checked)
- Authors (arXiv API, v1): Tianyi Zhang, Tao Yu, Tatsunori B. Hashimoto, Mike Lewis, Wen-tau Yih, Daniel Fried, Sida I. Wang. Fried is sixth of 7. Affiliations not checked because candidate 1 passed first.
- Code: https://github.com/facebookresearch/coder_reviewer_reranking, LICENSE file read: Creative Commons Attribution-NonCommercial 4.0 International.
- Released outputs: samples.zip, 3,592,845,455 bytes; dataset.zip, 254,556,257 bytes.
- Feasibility gate: not evaluated to completion. The README requires pyminifier installed from source with setuptools 57.5.0 and torch 1.12.1 on Python 3.8.13, and the sample archive is 3.6 GB. Candidate 1 passed first, so this one was not pursued.
- Substance scores: not scored.

## Chosen paper

Chosen paper: Natural Language to Code Translation with Execution (Shi, Fried, Ghazvininejad, Zettlemoyer, Wang; EMNLP 2022). It passed the gate first, has MIT code, and its primary MBPP result is a re-execution and re-scoring of released Codex outputs with no model inference.
