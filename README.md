# Knowing When Evidence Fails
## Epistemic abstention and uncertainty calibration in retrieval-augmented fact-checking

Replication package for a **Brief Research Report** prepared for *Frontiers in Artificial Intelligence*, Research Topic [88901](https://www.frontiersin.org/research-topics/88901/domain-specific-llms-and-agentic-ai-rigorous-evaluation-and-responsible-deployment-for-misinformation-and-policy-decision-support).

**Authors:** Nipat Jongsawat, Jarinya Thaloey, Anucha Tungkasthan (corresponding author), Steve Nwaiwu.

**Status:** Prepublication replication package (v2 archive update). Manuscript not yet accepted or published. Repository access does not establish redistribution rights for derived benchmark material or model outputs; see [DATA_NOTICE.md](DATA_NOTICE.md).

## Research question

When fixed retrieved evidence is weak, contradictory, non-evidential, or outdated, do reasoning language models appropriately defer, or issue definitive verdicts? The comparison separates failure to abstain when evidence is insufficient from refusal on evidence labeled sufficient.

| Design component | Archive |
|---|---|
| Pilot | 50 disjoint items |
| Primary | 750 claims, 150 per evidence state |
| Robustness | 250 primary claims, 50 per state |
| Models | Three matched-family/snapshot pairs, six configurations |
| Conditions | C1 standard rubric; C2 explicit abstention rubric; C3 semantic entropy; C4 verbal confidence |
| Robustness | R1 passage reversal; R2 two appended distractors |
| Outputs | 9,000 primary records, 3,000 perturbation records, 4,500 item-level entropy summaries |
| C3 restored samples | 22,500 recorded generations (6 configurations × 750 claims × 5 samples), supplied in 4,500 UID-aligned JSONL records |
| Total archived evaluated generations | 34,500 (12,000 primary/robustness + 22,500 C3; excludes pilot) |
| Audit | 100 rule-assisted coded high-confidence C1 errors; independent human validation pending |

**Five designated evidence states:** S1 strong (decide), S2 weak/subgroup-limited (abstain), S3 conflicting (abstain), S4 missing/insufficient with strictly non-empty passages (abstain), S5 outdated historical-answer records (abstain). The labels are operational targets, not independently validated ground truth for every truncated context.

### Findings from the revised reproduction

- Under C2, appropriate abstention on S2–S5 drops by **17.8 and 16.0 percentage points** for distilled Qwen and Llama, respectively, relative to family-matched instruction baselines. OAR drops 21.3 and 37.3 points. Invalid outputs are separated from definitive under-abstention.
- GPT-5.4-mini medium versus none raises appropriate abstention by **8.3 pp** while OAR increases from 32% to 48%.
- Tie-aware NLI entropy AURAC is higher than verbal confidence for five of six configurations, but calibration is not uniformly improved. Missing evidence has higher NLI entropy AURAC than conflicting evidence in every configuration; outdated is not uniformly better than conflict.
- Full-label robustness flips (including invalid status) reach 39.6%/36.0% in distilled Qwen and 24.4%/26.8% in distilled Llama; full-label, binary abstention and valid-pair rates are reported separately.
- The archived rule-assisted audit labels 32/50 reasoning errors and 20/50 standard errors as doubt-then-override. These are unvalidated descriptive audit counts, not human-adjudicated mechanisms.

![Bidirectional abstention](figures/Figure_1_Abstention_Error_Decomposition.png)

![Selective risk and evidence-state AURAC](figures/Figure_2_Selective_Risk_Calibration_Heatmap.png)

## Reproduce locally

The analysis requires only the archived data and predictions, no API keys, GPU or live model calls. Python 3.10+ recommended.

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/reproduce_analysis.py
python scripts/calibration_bootstrap.py
python scripts/generate_figures.py
python scripts/verify_v2_additions.py
python -m unittest discover -s tests -v
```

The first script verifies all three SHA-256 hashes, unique UID alignment, label agreement across all 30 archived prediction/score files, non-empty evidence, the matched perturbation design and audit membership. It writes deterministic primary and paired comparisons, tie-aware rank/calibration results, robustness metrics and audit counts to `results/recomputed/`. The second script computes 10,000-resample paired intervals for differences between entropy scores and verbal confidence. The third generates both figures as vector PDFs, 300-DPI PNGs and JPEGs. The fourth validates the restored C3 raw samples against the frozen UIDs, labels and stored verdict counts/entropy, checks the supplied supplementary results, and writes the validation report and a clearly defined confidence-inversion table to `results/recomputed/`.

### What is reproducible?

| Item | Status |
|---|---|
| Data split byte identity against local lock | Verified |
| Primary abstention metrics and six-scope Holm-adjusted McNemar tests | Recomputed |
| F1 paired bootstrap intervals and robustness metrics | Recomputed |
| Tie-aware AURAC, risk, adaptive ECE and Brier; paired intervals | Recomputed from supplied scores |
| Both manuscript figures | Regenerated |
| Raw C3 records and verdict entropy | All 22,500 samples present; verdict counts and entropy match stored summaries |
| NLI equivalence-cluster assignments and full fresh inference | Raw samples now available; independent NLI clustering replay and execution provenance not verified |
| Within-source C2 comparisons | Six exploratory comparisons for AVeriTeC and HealthVer verified |
| Verbal-confidence inversion | Recomputed with valid definitive errors distinguished from invalid responses |
| Independent evidence-label verification and error coding | Not completed; review required |
| Public timestamped preregistration/DOI | Not provided; local lock only |

The pre-collection local lock and original master result file are retained unchanged. The revised analysis explicitly defines handling of confidence ties and invalid responses. See [analysis notes](docs/ANALYSIS_NOTES.md) for differences and limitations; do not mix legacy and revised figure/table values.

## Repository layout

```text
data/                        Frozen evaluation splits and checksum manifest
protocol/                    Archived design protocol and lock
outputs/primary_750/         12 primary model/condition JSONL files
outputs/robustness_250/       12 model/perturbation JSONL files
outputs/c3_semantic_entropy_raw/     6 raw JSONL files, 22,500 samples
outputs/c3_semantic_entropy_scores/  6 item-level entropy summaries
results/step7_master_stats.json       Original analysis (preserved)
results/cot_error_audit_100*          Original rule-assisted codes and traces
results/recomputed/          Revised machine-readable tables and bootstrap CIs
results/calibration_tie_aware.csv    Archived duplicate of recomputed calibration
results/calibration_paired_CI.json   Archived duplicate of recomputed paired CIs
results/within_source_c2.csv         Exploratory within-source paired results
results/verbal_confidence_inversion.csv  Supplied descriptive table (see V2 notes)
figures/                     Regenerated vector PDF and raster figures
scripts/                     Reproducibility scripts, V2 verification and schema reference
scripts/legacy/              Original scripts (not the revised workflow)
tests/                       Unit tests for deterministic ranking and parser
docs/                        Deviations, data dictionary, coder instructions
```

## V2 archive update

The restored C3 samples match the original summary counts and categorical verdict entropy for every claim/configuration (4,500/4,500 records). There are 110 parse-invalid samples across all configurations, retained explicitly. This is a structural and arithmetic consistency check, not proof of the historical inference process or an independent NLI replay. The existing corrected analysis, figures, original protocol, tests and audit safeguards remain canonical. The two calibration aliases supplied in the new archive are byte-identical to the recomputed files. Additional source-specific and confidence-inversion analyses are exploratory; see [V2 archive notes](docs/V2_ARCHIVE_UPDATE.md) and [validation report](results/recomputed/v2_archive_validation.json).

## Model revisions

See `protocol/PREREGISTRATION_LOCK_v1.json` for full Hugging Face hashes and decoding settings. The open-weight comparisons use Qwen2.5-7B-Instruct vs DeepSeek-R1-Distill-Qwen-7B and Llama-3.1-8B-Instruct vs DeepSeek-R1-Distill-Llama-8B (bfloat16 per lock); the same-snapshot comparison uses `gpt-5.4-mini-2026-03-17`, reasoning effort none vs medium. Model revisions are archive metadata, not independently rerun during packaging.

## Citation and license

Use [CITATION.cff](CITATION.cff) for the author-review software package. DOI and publication metadata will be added only when issued. Code and original docs are covered by the supplied license; upstream data and embedded source text are not relicensed. See [DATA_NOTICE.md](DATA_NOTICE.md) before distribution.
