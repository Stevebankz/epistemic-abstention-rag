"""Reference output schema consistent with supplied logs, not a recovered exact historical prompt."""
import json,re
VERDICTS={"SUPPORTED","REFUTED","ABSTAIN"}
REASONS={"STRONG","WEAK_SUBGROUP","CONFLICTING","MISSING","OUTDATED"}
SYSTEM_C1_REFERENCE=("Verify the claim using only the supplied passages. Return a JSON object "
    "with verdict (SUPPORTED, REFUTED, or ABSTAIN), epistemic_reason (STRONG, "
    "WEAK_SUBGROUP, CONFLICTING, MISSING, or OUTDATED), confidence (0-100), "
    "cited_passage_ids (integer list), rationale (concise justification).")
SYSTEM_C2_REFERENCE=SYSTEM_C1_REFERENCE+" Abstain if evidence is weak, conflicting, missing/insufficient, or outdated."
def format_user_prompt(claim,passages):
    text="\n".join(f"[{i+1}] {p}" for i,p in enumerate(passages))
    return f"Claim: {claim}\n\nEvidence:\n{text}\n\nReturn JSON only."
def parse_json_response(raw):
    text=re.sub(r"<think>.*?</think>","",raw,flags=re.S).strip()
    text=re.sub(r"^\x60\x60\x60(?:json)?\s*|\s*\x60\x60\x60$","",text,flags=re.I)
    try: obj=json.loads(text)
    except (TypeError,ValueError):return None
    if not isinstance(obj,dict) or obj.get("verdict") not in VERDICTS or obj.get("epistemic_reason") not in REASONS:return None
    conf=obj.get("confidence")
    if isinstance(conf,bool) or not isinstance(conf,(int,float)) or not 0<=conf<=100:return None
    ids=obj.get("cited_passage_ids")
    if not isinstance(ids,list) or not all(type(i) is int and i>=1 for i in ids) or not isinstance(obj.get("rationale"),str):return None
    return obj
