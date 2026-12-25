"""Verify restored C3 samples and supplementary V2 result tables.

Checks stored records, not a new inference run or independent NLI clustering.
No model calls, GPU, or API credentials are required.
"""
import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

from reproduce_analysis import MODELS, ROOT, align, jsonl, verdict
from scipy.stats import binomtest

RESULTS = ROOT / "results"
RAW = ROOT / "outputs" / "c3_semantic_entropy_raw"
SCORES = ROOT / "outputs" / "c3_semantic_entropy_scores"
PRIMARY = ROOT / "outputs" / "primary_750"
PAIRS = ["Pair1_Qwen7B", "Pair2_Llama8B", "Pair3_GPT54mini"]


def percentage(values):
    return 100 * sum(values) / len(values)


def exact_p(a, b):
    n10 = sum(x and not y for x, y in zip(a, b))
    n01 = sum(y and not x for x, y in zip(a, b))
    return binomtest(min(n10, n01), n10 + n01, .5).pvalue if n10 + n01 else 1.


def mean(values):
    return sum(values) / len(values)


def check_number(actual, expected, tolerance):
    assert math.isclose(float(actual), float(expected), abs_tol=tolerance, rel_tol=1e-9), (actual, expected)


def main():
    data = jsonl(ROOT / "data" / "primary_750.jsonl")
    assert len(data) == 750
    report = {"scope": "Archived sample/score alignment and descriptive table verification; no independent NLI clustering or model inference.", "files": []}
    for model in MODELS:
        path = RAW / f"{model}_C3_K5.jsonl"
        rows = align(path, data)
        scores = align(SCORES / f"{model}_se.jsonl", data)
        assert len(rows) == 750
        invalid = duplicate_text_items = 0
        for row, score in zip(rows, scores):
            assert row["cond"] == "C3" and row["K"] == score["K"] == 5
            samples = row["samples"]
            assert len(samples) == 5 and sorted(s["sample_idx"] for s in samples) == list(range(5))
            assert all(isinstance(s["raw_text"], str) and s["raw_text"].strip() for s in samples)
            duplicate_text_items += len({s["raw_text"] for s in samples}) != 5
            counts = Counter(verdict(s) for s in samples)
            invalid += counts["INVALID"]
            assert dict(counts) == score["verdict_counts"], (model, row["uid"])
            assert counts[score["majority_verdict"]] == max(counts.values())
            h = -sum(n / 5 * math.log(n / 5) for n in counts.values())
            assert abs(h - score["H_verdict"]) < 2e-6, (model, row["uid"])
            assert abs(score["C_se"] - (1 - score["H_se"] / math.log(5))) < 2e-6
        report["files"].append({
            "model": model, "path": str(path.relative_to(ROOT)),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "claim_records": len(rows), "samples": len(rows) * 5,
            "invalid_samples": invalid, "items_with_duplicate_raw_text": duplicate_text_items,
            "verdict_count_mismatches": 0, "verdict_entropy_mismatches": 0,
        })
    report["total_claim_records"] = sum(f["claim_records"] for f in report["files"])
    report["total_samples"] = sum(f["samples"] for f in report["files"])
    report["total_invalid_samples"] = sum(f["invalid_samples"] for f in report["files"])
    assert report["total_claim_records"] == 4500 and report["total_samples"] == 22500
    for source, canonical in [("calibration_tie_aware.csv", "calibration.csv"),
                              ("calibration_paired_CI.json", "calibration_paired_CI.json")]:
        assert (RESULTS / source).read_bytes() == (RESULTS / "recomputed" / canonical).read_bytes()
    report["calibration_aliases"] = "byte-identical to results/recomputed tables"

    inversion = {r["model"]: r for r in csv.DictReader((RESULTS / "verbal_confidence_inversion.csv").open())}
    assert set(inversion) == set(MODELS)
    inversion_recomputed = []
    inversion_differences = []
    for model, archived in inversion.items():
        rows = align(PRIMARY / f"{model}_C1.jsonl", data)
        groups = {"correct_abstain": [], "correct_decide": [], "error_decide": []}
        correct = invalid_count = 0
        for row in rows:
            v = verdict(row)
            ok = v == row["gold_verdict"]
            correct += ok
            if v == "INVALID":
                # The supplied table counts failed parses as non-abstentions at zero confidence.
                groups["error_decide"].append(0.0)
                invalid_count += 1
                continue
            confidence = float(row["parsed"]["confidence"]) / 100
            if ok and v == "ABSTAIN": groups["correct_abstain"].append(confidence)
            elif ok: groups["correct_decide"].append(confidence)
            elif v in ("SUPPORTED", "REFUTED"): groups["error_decide"].append(confidence)
        assert len(groups["correct_abstain"]) == int(archived["n_corr_abstain"])
        for field, value in [("base_3way_acc", correct / len(rows)),
              ("mean_conf_corr_abstain", mean(groups["correct_abstain"])),
              ("mean_conf_corr_decide", mean(groups["correct_decide"]))]:
            check_number(archived[field], value, .000051)
        with_invalid = mean(groups["error_decide"])
        valid_mean = sum(groups["error_decide"]) / (len(groups["error_decide"]) - invalid_count)
        difference = with_invalid - float(archived["mean_conf_err_decide"])
        if abs(difference) > .000051:
            inversion_differences.append({"model": model, "supplied": float(archived["mean_conf_err_decide"]),
                                         "recomputed_including_invalid": round(with_invalid, 4),
                                         "difference_full_precision": difference})
        inversion_recomputed.append({"model": model, "base_3way_acc": correct / len(rows),
            "n_corr_abstain": len(groups["correct_abstain"]),
            "mean_conf_corr_abstain": mean(groups["correct_abstain"]),
            "mean_conf_corr_decide": mean(groups["correct_decide"]),
            "n_err_definitive_valid": len(groups["error_decide"]) - invalid_count,
            "n_invalid": invalid_count, "mean_conf_err_definitive_valid": valid_mean,
            "mean_conf_err_nonabstain_including_invalid_zero": with_invalid})
    with (RESULTS / "recomputed" / "verbal_confidence_inversion.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(inversion_recomputed[0]))
        writer.writeheader()
        writer.writerows(inversion_recomputed)
    report["confidence_inversion_rows_checked"] = len(inversion)
    report["confidence_inversion_rounding_discrepancies"] = inversion_differences

    c2 = {m: {r["uid"]: verdict(r) == "ABSTAIN" for r in align(PRIMARY / f"{m}_C2.jsonl", data)}
          for m in MODELS}
    within = list(csv.DictReader((RESULTS / "within_source_c2.csv").open()))
    assert {(r["source_dataset"], r["pair"]) for r in within} == {
        (s, p) for s in ("AVeriTeC", "HealthVer") for p in PAIRS}
    for r in within:
        i = PAIRS.index(r["pair"]) * 2
        std, rea = MODELS[i:i + 2]
        uids = [u for u, d in data.items() if d["source_dataset"] == r["source_dataset"]]
        strong = [u for u in uids if data[u]["stratum"] == "S1_STRONG"]
        other = [u for u in uids if data[u]["stratum"] != "S1_STRONG"]
        assert len(strong) == int(r["n_S1"]) and len(other) == int(r["n_S_abstain"])
        st, rt = [[c2[m][u] for u in strong] for m in (std, rea)]
        sa, ra = [[c2[m][u] for u in other] for m in (std, rea)]
        oar_std, oar_rea = percentage(st), percentage(rt)
        rec_std, rec_rea = percentage(sa), percentage(ra)
        for field, value in [
            ("std_abstain_rec_%", rec_std), ("reas_abstain_rec_%", rec_rea),
            ("delta_abstain_pp", rec_rea - rec_std),
            ("std_OAR_%", oar_std), ("reas_OAR_%", oar_rea),
            ("delta_OAR_pp", oar_rea - oar_std),
            ("std_BalAcc_%", (rec_std + 100 - oar_std) / 2),
            ("reas_BalAcc_%", (rec_rea + 100 - oar_rea) / 2),
        ]:
            check_number(r[field], value, .051)
        check_number(r["p_abstain_exact"], exact_p(sa, ra), 1e-12)
        check_number(r["p_OAR_exact"], exact_p(st, rt), 1e-12)
    report["within_source_rows_verified"] = len(within)
    out = RESULTS / "recomputed" / "v2_archive_validation.json"
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"Verified {report['total_samples']:,} archived C3 samples, {report['total_claim_records']:,} aligned claim/configuration records, {report['total_invalid_samples']} invalid samples; supplementary tables checked; confidence discrepancy details in report.")
    print(out)


if __name__ == "__main__":
    main()
