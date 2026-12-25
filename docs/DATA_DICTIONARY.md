# Archive dictionary

- data/*.jsonl: uid (unique split item identifier), source_dataset, domain, claim, passages, n_passages, evidence_tokens (archived count), stratum, gold_action (ANSWER/ABSTAIN), gold_verdict (SUPPORTED/REFUTED/ABSTAIN), meta (source-specific). Robustness adds passages_r1_reversed and passages_r2_with_distractors.
- primary/robustness outputs: uid, stratum, gold_verdict, model/configuration identifiers, parse_ok, retried (where supplied), parsed object (verdict, epistemic_reason, confidence 0–100, cited_passage_ids, rationale), raw response and traces when logged. Parse-invalid entries retain no usable verdict.
- C3 summary: uid, stratum, gold_verdict, model, K, n_clusters, H_se, C_se, H_verdict, majority_verdict, verdict_counts. Raw samples and NLI assignments are unavailable.
- Audit: audit_id, model, model_type, uid, stratum, source_dataset, claim, passages_preview, pred_verdict, confidence, pred_reason, rationale, think_trace, failure_mode_code. Original coding is exploratory.
- results/recomputed/: actual revised metric definitions in ANALYSIS_NOTES.md. Percentages are explicitly named OAR/UAR/parse_pct etc.; F1, probability scores and calibration errors use [0,1]. Paired deltas are reasoning minus standard (percentage-point differences for rates, raw F1 differences). Calibration deltas are entropy minus verbal.
