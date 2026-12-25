"""Generate both report figures from recomputed analysis.json (PDF/PNG/JPEG)."""
from reproduce_analysis import ROOT, DEST, MODELS, STRATA
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np,json
from pathlib import Path
S=json.loads((DEST/"analysis.json").read_text())
P={(r["model"],r["cond"]):r for r in S["primary"]}
C={(r["model"],r["estimator"]):r for r in S["calibration"]}
H={(r["model"],r["estimator"],r["stratum"]):r["AURAC"] for r in S["stratum_calibration"]}
short=["Qwen\nInstruct","Qwen\nR1 distill","Llama\nInstruct","Llama\nR1 distill","GPT mini\nNone","GPT mini\nMedium"]
colors=["#286e9e","#cb6c2c","#32816e"]
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"axes.titleweight":"bold","figure.facecolor":"white"})
out=ROOT/"figures";out.mkdir(exist_ok=True)
def save(fig,name):
    for ext in ["pdf","png","jpg"]:
        fig.savefig(out/f"{name}.{ext}",dpi=300,bbox_inches="tight",facecolor="white")
    plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(11,4.2),layout="constrained",gridspec_kw={"width_ratios":[1.15,1]})
ax=axes[0]; x=np.arange(6)
for j,(cond,col) in enumerate([("C1","#9daab6"),("C2","#286e9e")]):
    ys=np.array([P[m,cond]["F1"] for m in MODELS]); ci=np.array([P[m,cond]["F1_CI"] for m in MODELS])
    ax.bar(x+(j-.5)*.35,ys,.35,color=col,label=f"{cond}: "+("standard prompt" if j==0 else "abstention rubric"),yerr=np.array([ys-ci[:,0],ci[:,1]-ys]),error_kw={"capsize":2,"elinewidth":1,"ecolor":"#334155"})
ax.set(xticks=x,xticklabels=short,ylim=(0,1),ylabel="Abstention F1",title="A  Prompt comparison")
ax.tick_params(axis="x",labelsize=8);ax.legend(loc="upper left",frameon=False,fontsize=8);ax.grid(axis="y",alpha=.18);ax.set_axisbelow(True)
ax=axes[1]
for i,col in enumerate(colors):
    m,n=MODELS[2*i:2*i+2]
    a,b=P[m,"C2"],P[n,"C2"]
    names=["Qwen pair","Llama pair","GPT mini pair"]
    x1,y1=a["OAR"],a["nonabstain_or_invalid"];x2,y2=b["OAR"],b["nonabstain_or_invalid"]
    ax.annotate("",xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle="-|>",color=col,lw=2,shrinkA=5,shrinkB=5))
    ax.scatter(x1,y1,facecolors="white",edgecolors=col,s=60,label=names[i],linewidths=1.7,zorder=3)
    ax.scatter(x2,y2,color=col,s=48,zorder=3)
ax.set(xlabel="Over-abstention on S1 (%)",ylabel="Non-abstention or invalid on S2–S5 (%)",xlim=(20,75),ylim=(0,43),title="B  C2 trade-off (standard → reasoning)")
ax.grid(alpha=.18);ax.legend(frameon=False,fontsize=8,loc="upper right")
save(fig,"Figure_1_Abstention_Error_Decomposition")
fig,axes=plt.subplots(1,2,figsize=(11,4.4),layout="constrained",gridspec_kw={"width_ratios":[1,1.15]})
ax=axes[0]
for i,m in enumerate(MODELS[1::2]):
    for est,ls in [("Verbal","--"),("NLI_SE","-")]:
        r=C[m,est];ax.plot(np.array(r["coverage"])*100,np.array(r["risk"])*100,color=colors[i],ls=ls,lw=2,label=["Qwen R1","Llama R1","GPT medium"][i] if est=="NLI_SE" else None)
ax.set(xlabel="Retained coverage (%)",ylabel="Expected selective risk (%)",title="A  Uncertainty gates (C1 predictions)",xlim=(20,100),ylim=(0,100))
from matplotlib.lines import Line2D
handles,labels=ax.get_legend_handles_labels()
ax.legend(handles+[Line2D([0],[0],color="#333",ls="-"),Line2D([0],[0],color="#333",ls="--")],labels+["NLI entropy","Verbal confidence"],frameon=False,fontsize=8,loc="lower right")
ax.grid(alpha=.18)
ax=axes[1];a=np.array([[H[m,"NLI_SE",s] for s in STRATA] for m in MODELS]);im=ax.imshow(a,vmin=0,vmax=1,cmap="YlGnBu",aspect="auto")
ax.set(xticks=np.arange(5),xticklabels=["Strong","Weak","Conflict","Missing","Outdated"],yticks=np.arange(6),yticklabels=[x.replace("\n"," ") for x in short],title="B  NLI entropy AURAC by state")
ax.tick_params(axis="x",labelrotation=25,labelsize=8);ax.tick_params(axis="y",labelsize=8)
for i in range(6):
    for j in range(5):ax.text(j,i,f"{a[i,j]:.2f}",ha="center",va="center",color="white" if a[i,j]>.55 else "#142a3a",fontsize=9)
fig.colorbar(im,ax=ax,label="AURAC",fraction=.045,pad=.03)
save(fig,"Figure_2_Selective_Risk_Calibration_Heatmap")
print("Both revised figures regenerated.")
