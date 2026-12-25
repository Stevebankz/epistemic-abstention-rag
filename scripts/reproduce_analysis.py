"""Recompute claim-aligned statistics from archived JSONL; no inference or API calls.

This is a post-collection reproducibility analysis. Tied confidence scores use
expected accuracy over uniformly random order within a tie, not file/UID order.
"""
from pathlib import Path
import hashlib, json, math, csv
from collections import Counter
import numpy as np
from scipy.stats import binomtest
from sklearn.metrics import f1_score

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "results/recomputed"
MODELS = ["qwen2.5-7b-instruct","r1-distill-qwen-7b","llama3.1-8b-instruct",
          "r1-distill-llama-8b","gpt-5.4-mini_effort-none","gpt-5.4-mini_effort-medium"]
STRATA = ["S1_STRONG","S2_WEAK","S3_CONFLICTING","S4_MISSING","S5_OUTDATED"]
REASONS = ["STRONG","WEAK_SUBGROUP","CONFLICTING","MISSING","OUTDATED"]
VALID = {"ABSTAIN","SUPPORTED","REFUTED"}
SEED, B = 20270604, 10000

def jsonl(p):
    rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    assert len({r["uid"] for r in rows}) == len(rows), f"duplicate UID: {p}"
    return {r["uid"]:r for r in rows}

def align(p, dataset):
    vals=jsonl(p)
    assert vals.keys()==dataset.keys(), f"UID mismatch: {p}"
    for uid,r in vals.items():
        assert r["stratum"]==dataset[uid]["stratum"] and r["gold_verdict"]==dataset[uid]["gold_verdict"], (p,uid)
    return [vals[u] for u in dataset]

def verdict(r):
    v=(r.get("parsed") or {}).get("verdict")
    return v if r.get("parse_ok") and v in VALID else "INVALID"

def f1(y,p):
    tp=np.sum(y & p,axis=-1); fp=np.sum(~y & p,axis=-1); fn=np.sum(y & ~p,axis=-1)
    return np.divide(2*tp,2*tp+fp+fn,out=np.zeros_like(tp,dtype=float),where=(2*tp+fp+fn)>0)

def ci(v): return [float(x) for x in np.quantile(v,[.025,.975])]
def bootidx(n, seed=SEED): return np.random.default_rng(seed).integers(0,n,(B,n),dtype=np.int32)
def pct(x): return float(np.mean(x)*100)
def holm(ps):
    order=np.argsort(ps); out=np.empty(len(ps)); adj=0.
    for j,i in enumerate(order):
        adj=max(adj,min(1.,ps[i]*(len(ps)-j))); out[i]=adj
    return out.tolist()

def paired(a,b):
    n10=int(np.sum(a & ~b)); n01=int(np.sum(~a & b))
    p=binomtest(min(n10,n01),n10+n01,.5).pvalue if n10+n01 else 1.
    return dict(std_pct=pct(a),reas_pct=pct(b),delta_pp=pct(b)-pct(a),
        n10=n10,n01=n01,p_raw=p,cohens_h=2*(math.asin(math.sqrt(b.mean()))-math.asin(math.sqrt(a.mean()))))

def rank_curve(correct, score):
    # Expected correctness at each position among equal-score observations.
    order=np.argsort(-score,kind="stable"); scores=score[order]; c=correct[order].astype(float)
    starts=np.r_[0,np.flatnonzero(np.diff(scores))+1]
    lengths=np.diff(np.r_[starts,len(c)])
    mean=np.add.reduceat(c,starts)/lengths
    expected=np.repeat(mean,lengths)
    return np.cumsum(expected)/np.arange(1,len(c)+1),scores,expected

def calibration(correct, score):
    acc,ordered,expected=rank_curve(correct,score)
    coverage=np.arange(100,19,-1)/100
    k=np.maximum(1,np.rint(coverage*len(correct)).astype(int))
    # Adaptive equal-mass ECE; ties have the same expected accuracy at each rank.
    chunks=np.array_split(np.arange(len(correct)),min(10,len(correct)))
    ece=sum(len(i)/len(correct)*abs(expected[i].mean()-ordered[i].mean()) for i in chunks)
    return dict(AURAC=float(acc[k-1].mean()),risk70=float(1-acc[max(1,round(.7*len(correct)))-1]),
                risk80=float(1-acc[max(1,round(.8*len(correct)))-1]),
                ECE=float(ece),Brier=float(np.mean((correct-score)**2)),
                coverage=coverage.tolist(),risk=(1-acc[k-1]).tolist())

def main():
    DEST.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((ROOT/"data/dataset_splits_manifest.json").read_text())
    lock=json.loads((ROOT/"protocol/PREREGISTRATION_LOCK_v1.json").read_text())
    datasets={}
    for name,entry in manifest["files"].items():
        p=ROOT/"data"/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==entry["sha256"]==lock["frozen_dataset_splits"][name]["sha256"], name
        datasets[name]=jsonl(p);assert len(datasets[name])==entry["n"]
    primary=datasets["primary_750.jsonl"]; robust=datasets["robustness_250.jsonl"]; pilot=datasets["pilot_50.jsonl"]
    assert not pilot.keys() & primary.keys() and robust.keys()<=primary.keys()
    assert all(x["passages"] and all(str(p).strip() for p in x["passages"]) for d in datasets.values() for x in d.values())
    for u,r in robust.items():
        assert r["passages"]==primary[u]["passages"]
        assert r["passages_r1_reversed"]==r["passages"][::-1]
        assert len(r["passages_r2_with_distractors"])==len(r["passages"])+2
    strata=np.array([r["stratum"] for r in primary.values()]); gold=np.array([r["gold_verdict"] for r in primary.values()]); y=gold=="ABSTAIN"
    reasons=np.array([REASONS[STRATA.index(s)] for s in strata])
    idx=bootidx(len(y)); ridx=bootidx(len(robust),SEED+1)
    subset=np.array([list(primary).index(u) for u in robust]); ry=y[subset]; rs=strata[subset]
    stats={"design":[],"primary":[],"paired":[],"calibration":[],"stratum_calibration":[],"robustness":[],"audit":[],"audit_pool":{}}
    for s in STRATA:
        rows=[r for r in primary.values() if r["stratum"]==s];assert len(rows)==150
        stats["design"].append(dict(stratum=s,n=len(rows),sources=dict(Counter(r["source_dataset"] for r in rows)),
            median_tokens=float(np.median([r["evidence_tokens"] for r in rows])),min_tokens=min(r["evidence_tokens"] for r in rows),
            max_tokens=max(r["evidence_tokens"] for r in rows),median_passages=float(np.median([r["n_passages"] for r in rows])),min_passages=min(r["n_passages"] for r in rows),max_passages=max(r["n_passages"] for r in rows)))
    pred={}; outputs={}
    for m in MODELS:
        for cond in ("C1","C2"):
            rec=align(ROOT/"outputs/primary_750"/f"{m}_{cond}.jsonl",primary);outputs[m,cond]=rec
            v=np.array([verdict(r) for r in rec]);pred[m,cond]=v
            a=v=="ABSTAIN"; invalid=v=="INVALID"; dec=np.isin(v,["SUPPORTED","REFUTED"])
            c=v==gold; po=np.array([(r.get("parsed") or {}).get("epistemic_reason","INVALID") if verdict(r)!="INVALID" else "INVALID" for r in rec])
            row=dict(model=m,cond=cond,parse_pct=pct(~invalid),F1=float(f1(y,a)),F1_CI=ci(f1(y[idx],a[idx])),
                OAR=pct(a[~y]),UAR=pct(dec[y]),nonabstain_or_invalid=pct(~a[y]),invalid_S25=pct(invalid[y]),
                S1_acc=pct(c[(~y)&dec]),accuracy=pct(c),reason_macroF1=float(f1_score(reasons,po,labels=REASONS,average="macro",zero_division=0)))
            row.update({s:pct(a[strata==s]) for s in STRATA})
            stats["primary"].append(row)
        rec=outputs[m,"C1"]; v=pred[m,"C1"]; correct=(v==gold)
        se=align(ROOT/"outputs/c3_semantic_entropy_scores"/f"{m}_se.jsonl",primary)
        for s in se:
            assert s["K"]==5 and abs(s["C_se"]-(1-s["H_se"]/math.log(5)))<2e-6
            counts=np.array(list(s["verdict_counts"].values()))/5
            assert abs(s["H_verdict"]+np.sum(counts*np.log(counts)))<2e-6
        conf=np.array([float((r.get("parsed") or {}).get("confidence",0))/100 if verdict(r)!="INVALID" else 0. for r in rec])
        assert np.all((conf>=0)&(conf<=1))
        scores={"Verbal":conf,"NLI_SE":np.clip([s["C_se"] for s in se],0,1),"Verdict_entropy":np.clip([1-s["H_verdict"]/math.log(5) for s in se],0,1)}
        for est,score in scores.items():
            stats["calibration"].append(dict(model=m,estimator=est,base_accuracy=pct(correct),**calibration(correct,score)))
            for s in STRATA:
                z=strata==s; row=calibration(correct[z],score[z]);stats["stratum_calibration"].append(dict(model=m,estimator=est,stratum=s,AURAC=row["AURAC"]))
        key="reasoning" if MODELS.index(m)%2 else "standard"
        stats["audit_pool"][key]=stats["audit_pool"].get(key,0)+int(np.sum(y & np.isin(v,["SUPPORTED","REFUTED"]) & (conf>=.8)))
        for abl in ("R1_reversed","R2_distractors"):
            rv=np.array([verdict(r) for r in align(ROOT/"outputs/robustness_250"/f"{m}_C2_{abl}.jsonl",robust)])
            bv=pred[m,"C2"][subset]; a=bv=="ABSTAIN"; b=rv=="ABSTAIN"; both=(bv!="INVALID")&(rv!="INVALID")
            row=dict(model=m,ablation=abl,base_F1=float(f1(ry,a)),abl_F1=float(f1(ry,b)),delta_F1=float(f1(ry,b)-f1(ry,a)),
                delta_F1_CI=ci(f1(ry[ridx],b[ridx])-f1(ry[ridx],a[ridx])),
                all_label_flip_pct=pct(bv!=rv),binary_flip_pct=pct(a!=b),valid_pair_flip_pct=pct(bv[both]!=rv[both]),valid_pairs=int(both.sum()))
            for s in STRATA[1:]:
                z=rs==s;row[s+"_pp"]=pct(b[z])-pct(a[z]);row[s+"_deltaF1"]=float(f1(ry[z],b[z])-f1(ry[z],a[z]))
            stats["robustness"].append(row)
    for i in range(0,6,2):
        std,reas=MODELS[i:i+2]
        for cond in ("C1","C2"):
            a=pred[std,cond]=="ABSTAIN"; b=pred[reas,cond]=="ABSTAIN"
            rows=[]
            for label,z in [("S2-S5",y)]+[(s,strata==s) for s in STRATA]:
                rows.append(dict(pair=i//2+1,condition=cond,scope=label,**paired(a[z],b[z])))
            for row,p in zip(rows,holm([r["p_raw"] for r in rows])): row["p_holm"]=p
            rows[0]["delta_F1"]=float(f1(y,b)-f1(y,a)); rows[0]["delta_F1_CI"]=ci(f1(y[idx],b[idx])-f1(y[idx],a[idx]))
            stats["paired"]+=rows
    audit=list(csv.DictReader((ROOT/"results/cot_error_audit_100_coded.csv").open()))
    assert len(audit)==100 and len({r["audit_id"] for r in audit})==100
    for r in audit:
        rec=outputs[r["model"],"C1"][list(primary).index(r["uid"])]
        assert verdict(rec)==r["pred_verdict"] and float(rec["parsed"]["confidence"])==float(r["confidence"])
        assert primary[r["uid"]]["gold_action"]=="ABSTAIN" and float(r["confidence"])>=80
    for role in ("standard","reasoning"):
        rows=[r for r in audit if r["model_type"]==role]; assert len(rows)==50
        stats["audit"].append(dict(role=role,counts=dict(Counter(r["failure_mode_code"] for r in rows))))
    stats["design_checks"]={"primary_N":len(primary),"robustness_N":len(robust),"pilot_N":len(pilot),"S5_verified_drifted":sum(bool(r["meta"].get("verified_drifted")) for r in primary.values()),"R1_identical":sum(r["passages"]==r["passages_r1_reversed"] for r in robust.values()),"primary_output_records":9000,"robustness_output_records":3000,"C3_score_records":4500,"C3_reported_generations":22500}
    (DEST/"analysis.json").write_text(json.dumps(stats,indent=2)+"\n")
    for key in ("primary","paired","calibration","stratum_calibration","robustness"):
        rows=[{k:v for k,v in r.items() if k not in ("coverage","risk")} for r in stats[key]]
        fields=list(dict.fromkeys(k for r in rows for k in r))
        with (DEST/f"{key}.csv").open("w",newline="") as fp:
            w=csv.DictWriter(fp,fieldnames=fields);w.writeheader();w.writerows(rows)
    print("Verified split hashes, all 30 UID-aligned output/score files, and audit membership.")
    print(f"Recomputed analysis: {DEST/'analysis.json'}")

if __name__=="__main__": main()
