# validate

Written separately from the run code; none of these import from src/ or scripts/.

- validate_extension.py: recomputes the primary result from records.jsonl and checks it against summary.json, then confirms 6 planted corruptions are rejected. Usage: `validate_extension.py <run_dir> <out_json>`.
- compare_rerun.py: compares the clean rerun with the first run under the PROTOCOL.md tolerance. Usage: `compare_rerun.py <run_dir> <rerun_dir> <out_json> <rerun command>`.
- rerun_sensitivity.py: repeats the primary analysis with the outcome-flip problems removed. Usage: `rerun_sensitivity.py <run_dir> <rerun_dir> <rerun_json> <out_json>`.
