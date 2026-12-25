"""Paired claim-bootstrap intervals for post-collection tie-aware calibration."""
from reproduce_analysis import *
def boot_metrics(c,s,idx):
    # Rank accuracy at requested cuts with proportional contribution from a tie group.
    values, inv=np.unique(-s,return_inverse=True)
    values=-values; g=len(values); n=len(c)
    cuts=np.r_[np.rint(np.arange(100,19,-1)*n/100).astype(int), np.cumsum([len(x) for x in np.array_split(np.arange(n),10)])]
    out=[]
    for start in range(0,len(idx),128):
        ix=idx[start:start+128]; b=len(ix)
        flat=(np.arange(b)[:,None]*g+inv[ix]).ravel()
        counts=np.bincount(flat,minlength=b*g).reshape(b,g)
        wins=np.bincount(flat,weights=c[ix].ravel().astype(float),minlength=b*g).reshape(b,g)
        end=np.cumsum(counts,axis=1)
        lows=end-counts
        used=np.clip(cuts[None,:,None]-lows[:,None,:],0,counts[:,None,:])
        prop=np.divide(wins,counts,out=np.zeros_like(wins),where=counts>0)
        expected=np.einsum("bkg,bg->bk",used,prop)
        expected_conf=np.einsum("bkg,g->bk",used,values)
        acc=expected[:,:81]/cuts[None,:81]
        ece=np.abs(np.diff(np.c_[np.zeros(b),expected[:,81:]-expected_conf[:,81:]],axis=1)).sum(axis=1)/n
        brier=((c-s)**2)[ix].mean(axis=1)
        out.append(np.c_[acc.mean(1),1-acc[:,30],1-acc[:,20],ece,brier])
    return np.concatenate(out)
def main():
    primary=jsonl(ROOT/"data/primary_750.jsonl")
    gold=np.array([r["gold_verdict"] for r in primary.values()]);idx=bootidx(len(gold))
    rows=[]
    for m in MODELS:
        rec=align(ROOT/"outputs/primary_750"/f"{m}_C1.jsonl",primary)
        correct=np.array([verdict(r) for r in rec])==gold
        se=align(ROOT/"outputs/c3_semantic_entropy_scores"/f"{m}_se.jsonl",primary)
        conf=np.array([float((r.get("parsed") or {}).get("confidence",0))/100 if verdict(r)!="INVALID" else 0. for r in rec])
        base=boot_metrics(correct,conf,idx)
        for est,s in [("NLI_SE",np.clip([r["C_se"] for r in se],0,1)),("Verdict_entropy",np.clip([1-r["H_verdict"]/math.log(5) for r in se],0,1))]:
            delta=boot_metrics(correct,s,idx)-base
            rows.append(dict(model=m,estimator=est,**{k:ci(delta[:,i]) for i,k in enumerate(["AURAC","risk70","risk80","ECE","Brier"])}))
    (DEST/"calibration_paired_CI.json").write_text(json.dumps(rows,indent=2)+"\n")
    print("Wrote 10,000-resample paired calibration CIs")
if __name__=="__main__":main()
