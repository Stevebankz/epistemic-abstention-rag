"""Regenerate 300 DPI PNG and vector PDF Figures 1 & 2 from results/step7_master_stats.json."""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
RES_DIR = REPO_ROOT / "results"
FIG_DIR = REPO_ROOT / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

SHORT_NAMES = {
    "qwen2.5-7b-instruct": "Qwen2.5-7B\n(Std)",
    "r1-distill-qwen-7b": "R1-Qwen-7B\n(Reas)",
    "llama3.1-8b-instruct": "Llama-3.1-8B\n(Std)",
    "r1-distill-llama-8b": "R1-Llama-8B\n(Reas)",
    "gpt-5.4-mini_effort-none": "GPT-5.4m\n(None)",
    "gpt-5.4-mini_effort-medium": "GPT-5.4m\n(Med)",
}


def main():
    stats = json.loads((RES_DIR / "step7_master_stats.json").read_text(encoding="utf-8"))
    t1 = pd.DataFrame(stats["table1_primary"])
    t1_c2 = t1[t1["cond"] == "C2"].copy()

    # Figure 1: Two-panel Abstention F1 (C1 vs C2) & Error Decomposition (OAR vs UAR)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), dpi=300)

    models = list(SHORT_NAMES.keys())
    x = np.arange(len(models))
    w = 0.36
    c1_f1 = [float(t1[(t1["model"] == m) & (t1["cond"] == "C1")]["F1"].iloc[0]) for m in models]
    c2_f1 = [float(t1[(t1["model"] == m) & (t1["cond"] == "C2")]["F1"].iloc[0]) for m in models]

    axes[0].bar(x - w / 2, c1_f1, w, label="C1 (Standard Prompt)", color="#94A3B8")
    axes[0].bar(x + w / 2, c2_f1, w, label="C2 (Abstention Rubric)", color="#1D4ED8")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels([SHORT_NAMES[m] for m in models], fontsize=8)
    axes[0].set_ylabel("Abstention F1")
    axes[0].set_ylim(0, 1.0)
    axes[0].set_title("A. Abstention F1 (C1 vs. C2, N=750)")
    axes[0].legend(frameon=False, fontsize=8)

    oar = [float(t1_c2[t1_c2["model"] == m]["OAR_S1_%"].iloc[0]) for m in models]
    uar = [float(t1_c2[t1_c2["model"] == m]["UAR_S25_%"].iloc[0]) for m in models]
    axes[1].bar(x - w / 2, oar, w, label="OAR on S1 (Over-Abstention %)", color="#F59E0B")
    axes[1].bar(x + w / 2, uar, w, label="UAR on S2-S5 (Under-Abstention %)", color="#DC2626")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels([SHORT_NAMES[m] for m in models], fontsize=8)
    axes[1].set_ylabel("Error Rate (%)")
    axes[1].set_ylim(0, 80)
    axes[1].set_title("B. C2 Error Decomposition (OAR vs. UAR)")
    axes[1].legend(frameon=False, fontsize=8)

    plt.tight_layout()
    fig.savefig(FIG_DIR / "Figure_1_Abstention_Error_Decomposition_repro.png", dpi=300)
    fig.savefig(FIG_DIR / "Figure_1_Abstention_Error_Decomposition_repro.pdf")
    plt.close(fig)
    print("Regenerated Figure 1 verification copy in figures/.")


if __name__ == "__main__":
    main()
