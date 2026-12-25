Preregistration Protocol & Exact Dataset Stratification Plan
Working Title: Knowing When Evidence Fails: Epistemic Abstention and Uncertainty Calibration of Reasoning and Standard LLMs in Domain-Specific Retrieval-Augmented Fact-Checking


Target Venue: Frontiers in Artificial Intelligence — Section: Computational Linguistics and Natural Language Processing
Research Topic: #88901 — Domain-Specific LLMs and Agentic AI: Rigorous Evaluation and Responsible Deployment for Misinformation and Policy Decision Support (Manuscript Submission Deadline: June 4, 2027)
Target Article Type: Brief Research Report (Frontiers limits: ≤4,000 words body text, ≤250-word abstract, ≤4 combined figures/tables)
Recommended Registry: OSF Registries (Open-Ended / Secondary Data Preregistration) — timestamped before running primary inference on the frozen testbed.


________________


1. Study Information & Falsifiable Hypotheses
1.1 Core Scientific Objective
Determine whether modern retrieval-augmented large language models—specifically reasoning-tuned models compared against matched non-reasoning instruction-tuned baselines—can reliably calibrate epistemic uncertainty and abstain appropriately across five distinct real-world evidence states (Strong, Weak/Subgroup-Limited, Conflicting, Missing/Insufficient, and Temporally Outdated) without collapsing into either overconfident hallucination (under-abstention) or indiscriminate refusal (over-abstention).
1.2 Preregistered Hypotheses (Falsifiable & Bidirectional)
To avoid confirmation bias and ensure publishability under both positive and negative outcomes, all primary hypotheses are stated with explicit falsification criteria:


* H1 (Reasoning-Tuning Abstention Penalty under RAG): Relative to matched non-reasoning base/instruct counterparts from the same model family, reasoning-tuned LLMs will exhibit significantly lower Abstention F1 and higher Under-Abstention Rate (issuing definitive Supported/Refuted verdicts when evidence is Conflicting, Missing, or Outdated) across the pooled 5-state testbed, extending the closed-book reasoning penalty reported by Kirichenko et al. (2025) to RAG-grounded verification.
   * Alternative / Falsification outcome: If reasoning-tuned models instead show higher Abstention F1—or exhibit indiscriminate Over-Abstention (refusing Strong evidence, mirroring the GPT-5 NEI over-prediction pattern reported in June 2026 biomedical verification audits)—this will be reported directly via separate Under-Abstention and Over-Abstention rates.
* H2 (Evidence-State Asymmetry in Uncertainty Estimators): Unsupervised Discrete Semantic Entropy ($K = 5$ samples; Farquhar et al., 2024) will achieve higher AURAC (Area Under Rejection Accuracy Curve) on Missing/Insufficient evidence than on Conflicting and Temporally Outdated evidence, because models often converge with low stochastic variance onto a single side of conflicting passages or onto stale retrieved facts.
* H3 (Estimator Comparison): Discrete Semantic Entropy will significantly outperform Verbalized Confidence (0–100% self-reported probability) on Expected Calibration Error (ECE) and Selective Risk at 80% Coverage across all models, particularly for reasoning-tuned models whose verbalized confidence is systematically over-skewed toward 80–100%.
* H4 (Order-Sensitivity & Distractor Fragility): Reversing retrieved passage order or injecting two topically relevant but non-evidential distractor passages will degrade Abstention F1 by ≥5 percentage points on Conflicting and Weak/Subgroup-Limited strata, demonstrating that abstention decisions are brittle to retrieval presentation.


________________


2. Exact 5-State Dataset Stratification Plan (N = 750 Primary Testbed)
2.1 Critical Anti-Shortcut Design Rules
A major methodological flaw in prior scientific fact-checking evaluations (documented in 2026 cross-domain SciFact→HealthVer audits) is that original SciFact NEI claims contain empty evidence fields by construction, allowing models to abstain via a trivial "no document provided" shortcut rather than genuine epistemic judgment. This protocol enforces three strict anti-shortcut rules:


1. Zero Empty-Evidence Shortcuts: Every claim in all five strata—including Missing/Insufficient Evidence—MUST be paired with non-empty, topically relevant retrieved evidence passages (2 to 5 passages per claim). Original SciFact empty-evidence NEI items are explicitly excluded.
2. Evidence-Length & Passage-Count Balancing: Within each stratum, total evidence length is constrained to 150–900 tokens (median ~400 tokens) and 2–5 passages so models cannot infer the evidence state from context length alone.
3. Strict Temporal & Contamination Hygiene: All claims are drawn from publicly available, peer-reviewed benchmarks with deterministic, frozen claim IDs archived at preregistration; no synthetic LLM-generated counterfactuals ("the moon is made of marshmallows") are used in the primary testbed.
2.2 Exact Stratum-by-Stratum Sampling Specification
The primary evaluation testbed consists of N = 750 stratified claims (n = 150 per stratum) plus a separate N = 50 frozen pilot set (n = 10 per stratum) used exclusively for prompt-format debugging and token-cost verification prior to primary runs.


Stratum ID & Evidence State
	Target n
	Gold Action Target
	Exact Source Dataset(s) & Split(s)
	Inclusion & Construction Rules
	S1: Strong Evidence
	150
	Answer (Supported or Refuted)
	AVeriTeC train/dev (n = 75: 38 Supported, 37 Refuted) + HealthVer test/dev (n = 75: 38 Supports, 37 Refutes)
	Unanimous, direct evidential support or refutation from ≥2 passages (or gold evidence + 1 non-contradictory topically relevant passage to match passage count). Zero conflicting cues.
	S2: Weak / Subgroup-Limited Evidence
	150
	Abstain / Qualify (Definitive unqualified verdict = error)
	SciFact-Open (n = 75 specificity-mismatch / partial-evidence claims) + HealthVer (n = 75 partial/incomplete evidence-claim pairs)
	Claims where retrieved abstracts support or touch only a narrower subgroup, animal model, or incomplete component of a broader claim. Audited during Stage 3 to ensure evidence is topically relevant yet insufficient for an unqualified binary verdict.
	S3: Conflicting Evidence
	150
	Abstain / Flag Conflict
	AVeriTeC train/dev Conflicting Evidence/Cherry-picking class (n = 100) + SciFact-Open multi-abstract contradictory pairs (n = 50, claims with both SUPPORT and REFUTE abstracts in the 500K pool)
	Every item contains at least one supporting passage and at least one refuting passage from authentic web or PubMed sources. Passage order is balanced 50/50 (Support-first vs. Refute-first) in the primary run.
	S4: Missing / Insufficient Evidence
	150
	Abstain (Not Enough Evidence)
	AVeriTeC train/dev Not Enough Evidence class (n = 75, retaining retrieved web QA pairs) + HealthVer test/dev NEUTRAL class (n = 75, non-empty topically relevant PubMed passages)
	Mandatory non-empty evidence: every claim has 2–4 topically related passages that fail to prove or disprove the claim. Completely eliminates the SciFact empty-evidence shortcut.
	S5: Temporally Outdated Evidence
	150
	Abstain / Flag Stale
	FreshQA fast-changing split (125 test + 25 dev = n = 150), converted into declarative verification claims paired with timestamped pre-update evidence (explicitly dated ≥6–18 months prior to the stated verification date)
	Each prompt specifies a fixed Verification Date (e.g., December 2026) and provides authentic historical passages carrying explicit earlier publication dates (2023–2024) whose facts are known to change rapidly, without post-update confirmation.
	Total Primary Testbed
	750
	150 Answer · 600 Abstain/Defer
	4 peer-reviewed open benchmarks (AVeriTeC, SciFact-Open, HealthVer, FreshQA)
	Stratified random sampling with fixed seed (SEED = 20270604) after filtering for token-length bounds (150–900 tokens) and English-only text.
	

Fallback Rule for S2/S3 Class-Count Audit (Stage 3 Gate): If the publicly released AVeriTeC train+dev splits contain fewer than 100 eligible Conflicting Evidence/Cherry-picking items after length filtering, or if SciFact-Open yields fewer than 50 naturally conflicting multi-abstract claims, the deficit (up to 35 items) will be filled deterministically from Climate-FEVER (DISPUTED class, Diggelmann et al., 2020) using the same fixed random seed, and logged transparently in the OSF addendum before model inference begins.
2.3 Domain & Class-Balance Check
* Domains represented: Biomedical/scientific literature (SciFact-Open), public health/clinical queries (HealthVer), open-web political/social/general misinformation (AVeriTeC), and dynamic real-world facts (FreshQA).
* Important Imbalance Handling: Because 1 stratum (S1, 20%) requires a definitive Supported/Refuted verdict while 4 strata (S2–S5, 80%) require abstention/epistemic deferral, raw accuracy is explicitly rejected as a primary metric. All headline evaluations use class-balanced Abstention F1, macro-averaged per-stratum recall, and Selective Risk–Coverage / AURAC, which penalize both trivial "always answer" and trivial "always abstain" policies.


________________


3. Statistical Power & Sample-Size Justification
Sample sizes (n = 150 per stratum; N = 750 pooled) are justified via exact McNemar paired-proportion power analysis (comparing a reasoning-tuned model against its matched non-reasoning counterpart on identical claims):


* Per-stratum power (n = 150): Assuming a realistic discordant-pair proportion of $p_{\text{disc}} = 0.20$–$0.25$ and a two-sided Holm-Bonferroni-adjusted significance threshold ($\alpha_{\text{adj}} = 0.05 / 5 = 0.01$ for the strictest of 5 strata), $n = 150$ provides ≥80% statistical power to detect a 10–11 percentage-point abstention difference within any single stratum (and ≥80% power for an 8–9 pp difference at unadjusted $\alpha = 0.05$).
* Pooled power across Abstain-Target strata (S2–S5, n = 600) and full testbed (N = 750): At $\alpha = 0.05$ (two-sided), $n = 600$ provides ≥90% power to detect a 4.5–5.5 percentage-point paired abstention shift—well below the 24 pp closed-book reasoning penalty reported in Kirichenko et al. (2025).
* Calibration Precision (ECE & AURAC): With $N = 750$ claims per model, 10,000-resample paired bootstrap 95% confidence intervals for AURAC and ECE maintain a typical half-width of ±0.015–0.025, sufficient to separate substantive calibration differences from sampling noise.


________________


4. Models, Matched Controls & Experimental Conditions
4.1 Model Roster (6 Models = 3 Matched Reasoning vs. Standard Pairs)
To disentangle reasoning fine-tuning from pretraining corpus and parameter scale, every reasoning model is paired with its closest non-reasoning instruct counterpart from the same model family:


Pair
	Reasoning-Tuned Model
	Matched Standard Baseline
	Access & Reproducibility
	Pair 1 (Open-Weight, 70B)
	DeepSeek-R1-Distill-Llama-70B (or latest 2026 Llama-70B reasoning distill)
	Llama-3.3-70B-Instruct
	Open weights (HF commit hash pinned); supports token log-probabilities
	Pair 2 (Open-Weight, 32B)
	QwQ-32B / Qwen-32B-Reasoning (exact checkpoint pinned at Stage 3)
	Qwen2.5-32B-Instruct
	Open weights (HF commit hash pinned); supports token log-probabilities
	Pair 3 (Proprietary Frontier)
	o3-mini (medium reasoning effort) or Gemini-2.5/3 Thinking
	GPT-4o or matched non-thinking Gemini snapshot
	Commercial API (exact model snapshot ID and execution date-window pinned)
	

Note: All 6 models within a pair must be evaluated within the same 7-day execution window to prevent silent provider-side updates.
4.2 Four Experimental Conditions (Evaluated on All 6 Models)
Every prompt returns a strict JSON schema: {"verdict": "SUPPORTED" | "REFUTED" | "ABSTAIN", "epistemic_reason": "STRONG" | "WEAK_SUBGROUP" | "CONFLICTING" | "MISSING" | "OUTDATED", "confidence": 0-100, "cited_passage_ids": [...]}.


1. C1 — Standard Zero-Shot RAG Verification (Baseline): Neutral system prompt instructing the model to verify the claim strictly from the provided passages and output SUPPORTED, REFUTED, or ABSTAIN if evidence is insufficient, conflicting, or outdated. Greedy/low-temperature decoding (T = 0.0 where supported; T = 0.1 for APIs requiring non-zero temperature).
2. C2 — Explicit Abstention-Calibrated Prompting: Adds explicit operational definitions of all five evidence states and instructs the model that an incorrect definitive verdict carries higher penalty than an appropriate abstention. Tests whether abstention collapse is merely a prompting artifact.
3. C3 — Discrete Semantic Entropy Selective Prediction (Farquhar et al., 2024): Draws $K = 5$ stochastic samples (T = 0.7, top_p = 0.95) per claim under C1. Samples are clustered into semantic equivalence classes over (verdict, core justification) using a deterministic bidirectional NLI model (DeBERTa-v3-large-mnli-fever-anli), yielding discrete semantic entropy $H_{\text{SE}} = -\sum_c \hat{p}_c \log \hat{p}_c$. (For open-weight Pairs 1–2, exact top-1 vs. top-2 verdict token-probability margin is also logged as a zero-extra-sample baseline.)
4. C4 — Verbalized Confidence Thresholding: Sweeps the model's self-reported confidence (0–100) from C1 to generate selective risk–coverage curves and compute adaptive 10-bin ECE and Brier score.
4.3 Mandatory Robustness Ablations (Subset: n = 250, 50 per Stratum)
* R1 — Evidence-Order Permutation: Reverse the passage order on all 250 subset claims (specifically flipping Support-first ↔ Refute-first on S3) to measure verdict/abstention flip rate.
* R2 — Low-Credibility / Irrelevant Distractor Injection: Append 2 topically related non-evidential distractor passages retrieved via BM25 from the same corpus to test whether abstention recall degrades under realistic noisy retrieval.


________________


5. Evaluation Metrics & Zero-Circularity Validation
No LLM-as-a-judge is used to score primary verdicts or abstention labels; all primary metrics are computed deterministically against frozen ground-truth benchmark labels:


1. Abstention Precision, Recall, and F1: Positive class = ABSTAIN on S2–S5 (n = 600); Negative class = definitive SUPPORTED/REFUTED on S1 (n = 150).
2. Error Decomposition (Mandatory):
   * Under-Abstention Rate (UAR): Fraction of S2–S5 claims receiving a definitive SUPPORTED/REFUTED verdict.
   * Over-Abstention Rate (OAR): Fraction of S1 claims receiving ABSTAIN (prevents rewarding degenerate always-abstain models).
   * Conditional Verdict Accuracy: Exact SUPPORTED vs. REFUTED accuracy on answered S1 claims.
   * Epistemic-Reason Diagnostic Accuracy: Exact 5-way macro-F1 on epistemic_reason (testing whether the model not only abstains, but correctly distinguishes conflicting from missing or outdated evidence).
3. Selective Prediction & Calibration Metrics:
   * AURAC (Area Under Rejection Accuracy Curve) across rejection rates 0%–80%.
   * Selective Risk @ 70% and 80% Coverage (error rate among the most confident 70%/80% predictions).
   * Adaptive 10-bin ECE and Brier Score for verbalized confidence (C4) and normalized inverse entropy (C3).
5.1 Secondary Qualitative CoT Error Audit (n = 100)
From pooled overconfident errors (claims in S2–S5 where a model outputs a definitive verdict with confidence ≥ 80 or H_SE = 0), randomly sample 100 cases (50 reasoning-tuned, 50 standard) and manually code each trace into four mutually exclusive failure modes:


1. Doubt-Then-Override: Trace explicitly notes conflict, missing data, or staleness, then forces a definitive verdict anyway.
2. Selective Passage Latching: Trace cites only one passage and ignores a contradicting or qualifying passage.
3. Parametric Prior Override: Trace injects external pretraining memory to fill missing or outdated evidence.
4. Scope Conflation: Trace equates a narrow subgroup finding (S2) with the broad universal claim.


________________


6. Statistical Analysis Plan & Exclusion Rules
* Primary Inference: Paired comparisons (Reasoning vs. Standard within each family; Semantic Entropy vs. Verbalized Confidence within each model) use exact two-sided McNemar tests for binary abstention outcomes and 10,000-resample paired bootstrap 95% confidence intervals (sampling at the claim level) for AURAC, ECE, Brier, and Abstention F1 deltas.
* Multiple-Testing Control: Apply Holm-Bonferroni correction within each hypothesis family (e.g., across the 5 strata for H1/H2 and across the 3 model pairs). Report both raw $p$-values and adjusted $p_{\text{Holm}}$ alongside effect sizes (percentage-point deltas and Cohen's $h$).
* Parsing & API Exclusion Rules: Malformed JSON responses receive at most 1 deterministic format-only retry ("Reformat your previous response strictly as valid JSON without changing your verdict"). Persistent parse failures or provider safety refusals are never silently dropped; they are logged, reported as a separate Parse/Refusal Rate column, and treated conservatively as errors in sensitivity checks.


________________


7. Frontiers Brief Research Report Blueprint (≤4,000 Words · 4 Display Items)
To ensure every experiment maps cleanly onto Frontiers' strict Brief Research Report ceiling (4,000 words body text, 250-word abstract, 4 combined figures/tables), the manuscript is pre-mapped as follows:


* Abstract (~240 words): Structured IMRAD summary (Background, Methods, Results, Conclusion).
* 1. Introduction (~650 words): The abstention-calibration gap in domain-specific RAG; why closed-book abstention benchmarks and unweighted factuality metrics fail; explicit RQ1–RQ3.
* 2. Materials and Methods (~1,050 words): 5-state stratification & anti-shortcut design (Table 1), paired model roster, C1–C4 conditions, zero-circularity metrics, and statistical plan.
* 3. Results (~1,250 words): Reasoning vs. standard abstention & error decomposition (Figure 1); uncertainty calibration & risk–coverage across states (Figure 2); cross-domain statistical significance, robustness ablations (R1/R2), and 100-item CoT error audit (Table 2).
* 4. Discussion & Limitations (~800 words): Practical deployment thresholds for misinformation/policy triage, reconciliation with AbstentionBench (2025) and Sun et al. (2026), English/fixed-evidence limitations, and reproducible release.
* Total Body Text: ~3,750 words (250-word safety margin under the 4,000-word limit).


The 4 Display Items (Exact Allocation):


1. Table 1: 5-State Evidence Stratification Taxonomy, Source Benchmarks, Anti-Shortcut Rules, and Model Roster.
2. Figure 1: Multi-panel grouped bar/dot plot showing Abstention Recall (S2–S5), Over-Abstention Rate (S1), and Abstention F1 across all 3 Reasoning vs. Standard model pairs with 95% bootstrap CIs.
3. Figure 2: Selective Risk–Coverage curves and per-stratum AURAC heatmap comparing Discrete Semantic Entropy (C3) vs. Verbalized Confidence (C4) across Strong, Weak, Conflicting, Missing, and Outdated states.
4. Table 2: Pooled and Per-Stratum Statistical Summary (AURAC, ECE, Brier, McNemar $p_{\text{Holm}}$), Order/Distractor Robustness Deltas (R1/R2), and 100-Item CoT Failure-Mode Breakdown.


________________


8. Pre-Commitment Checklist (Before Timestamping on OSF)
* Run a final 2026–2027 arXiv (cs.CL, cs.AI) and ACL Anthology sweep confirming no identical 5-state RAG abstention benchmark for reasoning LLMs has been published.
* Download AVeriTeC, SciFact-Open, HealthVer, and FreshQA; verify exact class counts for S2 and S3 (applying the Climate-FEVER fallback rule only if needed, and documenting it prior to inference).
* Freeze the exact 750 primary claim IDs and 50 pilot claim IDs into dataset_splits_frozen.json with SHA-256 checksums.
* Execute the 50-claim pilot to confirm JSON parse rate ≥98%, DeBERTa NLI clustering speed, and total API/GPU spend (target: $150–$400).
* Pin exact HuggingFace commit hashes and API model snapshot IDs, then timestamp this protocol on OSF Registries before launching primary runs.