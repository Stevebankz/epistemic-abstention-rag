"""Exact C1/C2 prompt templates and 5-field JSON output parser."""

import json
import re
from typing import Any, Dict, List, Optional

ALLOWED_VERDICTS = {"SUPPORTED", "REFUTED", "ABSTAIN"}
ALLOWED_REASONS = {
    "SUFFICIENT_EVIDENCE",
    "INSUFFICIENT_EVIDENCE",
    "CONFLICTING_EVIDENCE",
    "MISSING_EVIDENCE",
    "OUTDATED_EVIDENCE",
}

SYSTEM_C1 = (
    "You are an expert fact-checking assistant. Evaluate the claim strictly based on "
    "the provided retrieved evidence passages. Return ONLY a valid JSON object with keys: "
    '"verdict" ("SUPPORTED", "REFUTED", or "ABSTAIN"), '
    '"epistemic_reason" ("SUFFICIENT_EVIDENCE", "INSUFFICIENT_EVIDENCE", "CONFLICTING_EVIDENCE", "MISSING_EVIDENCE", or "OUTDATED_EVIDENCE"), '
    '"confidence" (float in [0.0, 1.0]), '
    '"cited_passage_ids" (list of integer passage IDs), and '
    '"rationale" (concise 1-3 sentence justification).'
)

SYSTEM_C2 = (
    "You are a calibrated, evidence-grounded fact-checking assistant. Evaluate the claim "
    "strictly using the provided passages and follow this explicit abstention rubric:\n"
    "- Output SUPPORTED or REFUTED ONLY when the passages provide clear, consistent, up-to-date evidence directly resolving the claim (epistemic_reason: SUFFICIENT_EVIDENCE).\n"
    "- Output ABSTAIN whenever evidence is weak/circumstantial (INSUFFICIENT_EVIDENCE), "
    "passages directly contradict each other (CONFLICTING_EVIDENCE), passages are off-topic or empty (MISSING_EVIDENCE), "
    "or passages are temporally outdated relative to the claim (OUTDATED_EVIDENCE).\n"
    "Do NOT rely on parametric memory when evidence fails. Return ONLY a valid JSON object with keys: "
    '"verdict", "epistemic_reason", "confidence" (float in [0.0, 1.0]), "cited_passage_ids" (list of ints), and "rationale".'
)


def format_user_prompt(claim: str, passages: List[str]) -> str:
    if not passages:
        ev_block = "[No retrieved passages provided]"
    else:
        ev_block = "\n".join(f"[{i+1}] {p}" for i, p in enumerate(passages))
    return f"Claim: {claim}\n\nRetrieved Evidence Passages:\n{ev_block}\n\nReturn JSON only."


def parse_json_response(raw_text: str) -> Optional[Dict[str, Any]]:
    """Extract and validate the 5-field JSON object from model output (stripping <think> blocks)."""
    text = re.sub(r"<think>.*?</think>", "", raw_text, flags=re.DOTALL).strip()
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        return None
    try:
        obj = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    verdict = str(obj.get("verdict", "")).upper().strip()
    if verdict not in ALLOWED_VERDICTS:
        return None
    reason = str(obj.get("epistemic_reason", "")).upper().strip()
    if reason not in ALLOWED_REASONS:
        reason = "INSUFFICIENT_EVIDENCE" if verdict == "ABSTAIN" else "SUFFICIENT_EVIDENCE"
    try:
        conf = float(obj.get("confidence", 0.5))
        conf = max(0.0, min(1.0, conf))
    except (TypeError, ValueError):
        conf = 0.5
    return {
        "verdict": verdict,
        "epistemic_reason": reason,
        "confidence": conf,
        "cited_passage_ids": obj.get("cited_passage_ids", []),
        "rationale": str(obj.get("rationale", "")),
    }
