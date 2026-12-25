# V2 archive update (25 December 2026)

This is an additive integration of the author-supplied V2 GitHub archive, preserving the earlier audited analysis, protocol, figures, tests, data notice, and coder-review documents. No new model calls or human annotations were made as part of this integration.

## Restored files

- Six raw C3 K=5 sample files under `outputs/c3_semantic_entropy_raw/`. Each contains all 750 primary UIDs and five samples per UID, totaling 22,500 generations. Every file is preserved byte-for-byte; SHA-256 values are recorded in `results/recomputed/v2_archive_validation.json`.
- Four author-supplied tables under `results/`: `calibration_tie_aware.csv`, `calibration_paired_CI.json`, `within_source_c2.csv`, and `verbal_confidence_inversion.csv`. The two former are exact aliases of the existing recomputed calibration and interval files.
- New `scripts/verify_v2_additions.py` verifies the restored raw records and checks the supplementary tables. Its outputs are `results/recomputed/v2_archive_validation.json` and `results/recomputed/verbal_confidence_inversion.csv`.

Run from the repository root after installing the existing analysis requirements:

```bash
python scripts/verify_v2_additions.py
```

## Verification scope and findings

The six raw archives contain 4,500 unique claim/configuration records; all UIDs, evidence strata and designated gold verdicts align with the frozen primary split and entropy summaries. Each item has sample indices 0–4. Every stored verdict-frequency distribution, maximal-frequency majority label (ties permitted), and computed categorical verdict entropy agrees with the archived summary. All stored raw text fields are nonempty. There are 110 invalid samples; some draws have identical response text, which is expected for stochastic sampling and is not deduplicated. The check does not authenticate initial inference provenance, original NLI equivalence assignments, or actual executed request payloads. Raw availability makes future NLI clustering replay possible, but the original implementation and equivalence assignments have not been independently reproduced.

The within-source C2 table matches the archived predictions for all six comparisons (three model pairs × AVeriTeC and HealthVer). It is an exploratory, post-collection comparison, not an isolated causal estimate of evidence state. Balanced accuracy here is the average of strong-state non-abstention and insufficient-state abstention; it is not three-way verdict accuracy. Exact p-values are unadjusted for multiplicity. SciFact-Open and FreshQA are not covered by this supplied table.

The supplied confidence-inversion table is retained unchanged for provenance. Its `mean_conf_err_decide` column appears to include invalid responses at zero confidence, so it is not a mean restricted to valid erroneous definitive decisions. Two entries differ slightly even under that convention: Qwen2.5-7B 0.8532 versus 0.8531, R1-Distill-Llama-8B 0.8027 versus 0.8026, recomputed and rounded to four decimal places. The new recomputed table distinguishes both populations explicitly. These small descriptive differences do not alter the previously verified primary, calibration or robustness results.

## Preservation and submission implications

- Keep `results/recomputed/` and the revised main scripts as the canonical manuscript analysis. The original master summary, archived legacy scripts, and frozen inputs remain unmodified.
- The manuscript should now say that all raw C3 samples are archived and verified for UID alignment and categorical verdict entropy; it should not continue to say that raw C3 files are missing. Do not claim independent NLI replay, complete execution provenance, human validation or public preregistration on the basis of this update.
- Visibility and upstream data rights are separate issues. See the data notice; the owner decides repository visibility and must confirm permissions for a final shareable release.
