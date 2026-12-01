# scripts

- fetch_data.py: pulls the MBPP temperature 0.3 test members of the release archive by HTTP range reads, plus MBPP at a pinned commit, and writes MANIFEST.json with hashes. Usage: `fetch_data.py <data_dir> [mbpp_commit]`.
- run_baseline.py: label agreement and baseline accuracies on the first n test problems (default 50). Usage: `run_baseline.py <data_dir> <out_dir> [n_problems]`.
- run_extension.py: the sealed extension run on 450 held-out problems by 5 draws; writes records.jsonl and summary.json. Usage: `run_extension.py <data_dir> <out_dir>`. About 35 minutes on the laptop used.
