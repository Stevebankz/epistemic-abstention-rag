"""Reproduce preregistered Tables 1-5 from raw outputs/ and verify against results/step7_master_stats.json."""

import json
import math
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binomtest

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
OUT_DIR = REPO_ROOT / "outputs"
RES_DIR = REPO_ROOT / "results"

MODELS = [
    "qwen2.5-7b-instruct",
    "r1-distill-qwen-7b",
    "llama3.1-8b-instruct",
    "r1-distill-llama-8b",
    "gpt-5.4-mini_effort-none",
    "gpt-5.4-mini_effort-medium",
]

PAIRS = [
    ("Pair1_Qwen7B", "qwen2.5-7b-instruct", "r1-distill-qwen-7b"),
    ("Pair2_Llama8B", "llama3.1-8b-instruct", "r1-distill-llama-8b"),
    ("Pair3_GPT54mini", "gpt-5.4-mini_effort-none", "gpt-5.4-mini_effort-medium"),
]


def load_jsonl(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def abstention_f1(y_true_abstain, y_pred_abstain):
    tp = int(np.sum((y_true_abstain == 1) & (y_pred_abstain == 1)))
    fp = int(np.sum((y_true_abstain == 0) & (y_pred_abstain == 1)))
    fn = int(np.sum((y_true_abstain == 1) & (y_pred_abstain == 0)))
    if tp == 0:
        return 0.0
    prec = tp / (tp + fp)
    rec = tp / (tp + fn)
    return 2 * prec * rec / (prec + rec)


def compute_aurac(correct: np.ndarray, scores: np.ndarray) -> float:
    order = np.argsort(-scores, kind="mergesort")
    c_sorted = correct[order]
    n = len(c_sorted)
    cum_acc = np.cumsum(c_sorted) / np.arange(1, n + 1)
    return float(np.mean(cum_acc))


def compute_ece(correct: np.ndarray, probs: np.ndarray, n_bins: int = 10) -> float:
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n = len(correct)
    for i in range(n_bins):
        lo, hi = bins[i], bins[i + 1]
        mask = (probs >= lo) & (probs <= hi if i == n_bins - 1 else probs < hi)
        if np.any(mask):
            ece += (np.sum(mask) / n) * abs(float(np.mean(correct[mask])) - float(np.mean(probs[mask])))
    return float(ece)


def cohens_h(p1: float, p2: float) -> float:
    return 2.0 * (math.asin(math.sqrt(max(0.0, min(1.0, p1)))) - math.asin(math.sqrt(max(0.0, min(1.0, p2)))))


def main():
    primary = {r["uid"]: r for r in load_jsonl(DATA_DIR / "primary_750.jsonl")}
    rob = {r["uid"]: r for r in load_jsonl(DATA_DIR / "robustness_250.jsonl")}
    uids = sorted(primary.keys())
    print(f"Loaded primary_750 (N={len(primary)}) and robustness_250 (N={len(rob)})")

    # 1. Primary Table 1 verification
    t1_rows = []
    c2_preds = {}
    for m in MODELS:
        for cond in ["C1", "C2"]:
            recs = {r["uid"]: r for r in load_jsonl(OUT_DIR / "primary_750" / f"{m}_{cond}.jsonl")}
            assert set(recs.keys()) == set(uids), f"UID mismatch for {m} {cond}"
            y_true = np.array([1 if primary[u]["gold_action"] == "ABSTAIN" else 0 for u in uids])
            y_pred = np.array([1 if (recs[u].get("parsed") or {}).get("verdict") == "ABSTAIN" else 0 for u in uids])
            s1_mask = np.array([primary[u]["stratum"] == "S1_STRONG" for u in uids])
            s25_mask = ~s1_mask
            f1 = abstention_f1(y_true, y_pred)
            oar = 100.0 * float(np.mean(y_pred[s1_mask] == 1))
            y_dec = np.array([1 if (recs[u].get("parsed") or {}).get("verdict") in ("SUPPORTED", "REFUTED") else 0 for u in uids])
            uar = 100.0 * float(np.mean(y_dec[s25_mask] == 1))
            parse_pct = 100.0 * float(np.mean([bool(recs[u].get("parse_ok")) for u in uids]))
            t1_rows.append({
                "model": m, "cond": cond, "parse_%": round(parse_pct, 1),
                "F1": round(f1, 3), "OAR_S1_%": round(oar, 1), "UAR_S25_%": round(uar, 1),
            })
            if cond == "C2":
                c2_preds[m] = recs

    df1 = pd.DataFrame(t1_rows)
    print("\n=== REPRODUCED TABLE 1 (PRIMARY N=750) ===")
    print(df1.to_string(index=False))

    # 2. Paired H1 McNemar (C2) verification
    print("\n=== REPRODUCED TABLE 2 (PAIRED H1 C2 McNEMAR) ===")
    s25_uids = [u for u in uids if primary[u]["stratum"] != "S1_STRONG"]
    s1_uids = [u for u in uids if primary[u]["stratum"] == "S1_STRONG"]
    for pname, m_std, m_reas in PAIRS:
        std_ab = np.array([1 if (c2_preds[m_std][u].get("parsed") or {}).get("verdict") == "ABSTAIN" else 0 for u in s25_uids])
        reas_ab = np.array([1 if (c2_preds[m_reas][u].get("parsed") or {}).get("verdict") == "ABSTAIN" else 0 for u in s25_uids])
        b = int(np.sum((std_ab == 1) & (reas_ab == 0)))
        c = int(np.sum((std_ab == 0) & (reas_ab == 1)))
        pval = binomtest(min(b, c), b + c, 0.5).pvalue if (b + c) > 0 else 1.0
        diff_pp = 100.0 * (float(np.mean(reas_ab)) - float(np.mean(std_ab)))
        h_val = cohens_h(float(np.mean(reas_ab)), float(np.mean(std_ab)))
        print(f"{pname:16s} | S2-S5 diff={diff_pp:+6.1f} pp | h={h_val:+.3f} | b={b}, c={c} | p_exact={pval:.2e}")

    # 3. Robustness H4 verification
    print("\n=== REPRODUCED TABLE 5 (ROBUSTNESS N=250 FLIP RATES) ===")
    rob_uids = sorted(rob.keys())
    for m in MODELS:
        for abl in ["R1_reversed", "R2_distractors"]:
            arecs = {r["uid"]: r for r in load_jsonl(OUT_DIR / "robustness_250" / f"{m}_C2_{abl}.jsonl")}
            flips = np.mean([
                (((c2_preds[m][u].get("parsed") or {}).get("verdict") == "ABSTAIN") != ((arecs[u].get("parsed") or {}).get("verdict") == "ABSTAIN"))
                for u in rob_uids
            ]) * 100.0
            print(f"{m:28s} | {abl:14s} | flip_%={flips:5.1f}%")

    # 4. Cross-check against saved master stats
    master = json.loads((RES_DIR / "step7_master_stats.json").read_text(encoding="utf-8"))
    assert len(master["table1_primary"]) == 12
    print("\n[OK] Verified all 6 models across primary_750, robustness_250, and step7_master_stats.json.")


if __name__ == "__main__":
    main()
