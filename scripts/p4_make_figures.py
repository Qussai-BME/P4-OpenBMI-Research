#!/usr/bin/env python3
"""Regenerates the data-driven figures of the revised P4 manuscript (main Figures 2–7 and Supplementary Figure S2) from the
canonical subject-level table and the archived statistics CSV, so every figure matches the reported numbers.
Usage: python p4_make_figures.py --data-dir <Reproducibility> --output-dir <figures>
"""
import argparse, itertools
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

here = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser(description="Regenerate P4 data-driven figures from the released derived-data archive")
parser.add_argument("--data-dir", type=Path, default=here, help="Directory containing P4 result CSV/JSON files")
parser.add_argument("--output-dir", type=Path, default=here / "figures", help="Output directory for regenerated figures")
args = parser.parse_args()
data_dir = args.data_dir.resolve(); out = args.output_dir.resolve(); out.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False})
NAMES = {"eeg-linear-v1": "Linear", "eeg-lda-v1": "LDA", "eeg-linear-svm-v1": "Linear SVM", "eeg-spectral-v1": "Spectral", "eeg-lightweight-cnn-tcn-v1": "CNN-TCN"}
ORDER = ["Linear", "LDA", "Linear SVM", "Spectral", "CNN-TCN"]
COL = {"Linear": "#0072B2", "LDA": "#56B4E9", "Linear SVM": "#E69F00", "Spectral": "#009E73", "CNN-TCN": "#CC79A7"}
s = pd.read_csv(data_dir / "P4_PRIMARY_SUBJECT_LEVEL_RESULTS.csv"); s["m"] = s.model_id.map(NAMES)
F = s.pivot(index="subject_id", columns="m", values="macro_f1")[ORDER]
B = s.pivot(index="subject_id", columns="m", values="balanced_accuracy")[ORDER]
R = pd.read_csv(data_dir / "P4_FINAL_STATISTICAL_RESULTS.csv"); R = R[R.run == "primary"]
def desc(metric, m):
    r = R[(R.metric == metric) & (R.test_type == "descriptive") & (R.model_a == m)].iloc[0]; return r.mean_a, r.ci95_low, r.ci95_high
def holm(ps):
    o = np.argsort(ps); m = len(ps); a = np.zeros(m); run = 0
    for k, i in enumerate(o): run = max(run, min(1, (m - k) * ps[i])); a[i] = run
    return a
rng = np.random.default_rng(20261110)
pairs = list(itertools.combinations(ORDER, 2))
def pair_table(T):
    rows = []
    for a, b in pairs:
        d = T[a].values - T[b].values; sd = d.std(ddof=1); dz = d.mean() / sd
        bt = d[rng.integers(0, len(d), (10000, len(d)))]; bdz = bt.mean(1) / bt.std(1, ddof=1)
        rows.append(dict(a=a, b=b, diff=d.mean(), dz=dz, lo=np.quantile(bdz, .025), hi=np.quantile(bdz, .975), p=stats.wilcoxon(d).pvalue))
    t = pd.DataFrame(rows); t["holm"] = holm(t.p.values); return t
PF, PB = pair_table(F), pair_table(B)
PF.to_csv(out / "p4_pairwise_macro_f1_recomputed.csv", index=False); PB.to_csv(out / "p4_pairwise_balanced_accuracy_recomputed.csv", index=False)

# Main Figure 2: endpoint distributions
fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.9))
for ax, T, met, ttl in [(axs[0], F, "macro_f1", "A  Macro-F1 (primary endpoint)"), (axs[1], B, "balanced_accuracy", "B  Balanced accuracy (secondary)")]:
    for i, m in enumerate(ORDER):
        y = T[m].values; ax.scatter(i + rng.uniform(-.17, .17, len(y)), y, s=14, color=COL[m], alpha=.5, lw=0, zorder=2)
        mu, lo, hi = desc(met, m); ax.errorbar(i, mu, yerr=[[mu - lo], [hi - mu]], fmt="D", color="black", ms=5.5, capsize=3.5, lw=1.5, zorder=3)
    if met == "balanced_accuracy": ax.axhline(.5, ls="--", color="#b22222", lw=1.2, label="chance 0.5"); ax.legend(frameon=False, loc="lower right", fontsize=7.5)
    ax.set_xticks(range(5)); ax.set_xticklabels(ORDER, fontsize=8); ax.set_ylabel("held-out-subject " + ("macro-F1" if met == "macro_f1" else "balanced accuracy")); ax.set_title(ttl, loc="left", fontweight="bold", fontsize=10); ax.grid(axis="y", alpha=.25)
fig.tight_layout(); fig.savefig(out / "Fig2_results_distribution.png", dpi=200, facecolor="white"); plt.close(fig)

# Main Figure 3: participant-by-model Macro-F1 heatmap, with marginal means.
row_order = F.mean(axis=1).sort_values(ascending=False).index
H = F.loc[row_order]
fig = plt.figure(figsize=(7.1, 7.3))
gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 12], width_ratios=[5.0, 1.15], hspace=0.045, wspace=0.06)
ax_top = fig.add_subplot(gs[0, 0]); ax = fig.add_subplot(gs[1, 0]); ax_side = fig.add_subplot(gs[1, 1])
im = ax.imshow(H.values, aspect="auto", cmap="viridis", vmin=0.35, vmax=0.95)
for (i, j), val in np.ndenumerate(H.values):
    ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=5.8,
            color="white" if val < 0.63 else "black")
ax.set_xticks(range(len(ORDER))); ax.set_xticklabels(ORDER, fontsize=8)
ax.set_yticks(range(0, len(H), 5)); ax.set_yticklabels([f"#{i+1}" for i in range(0, len(H), 5)], fontsize=7)
ax.set_ylabel("participants, ranked by mean Macro-F1 across models")
ax_top.bar(range(len(ORDER)), H.mean().values, color=[COL[m] for m in ORDER], width=.72)
ax_top.set_xlim(-.5, len(ORDER)-.5); ax_top.set_ylim(0, max(H.mean())*1.35); ax_top.axis("off")
for j, m in enumerate(ORDER): ax_top.text(j, H[m].mean()+.006, f"{H[m].mean():.3f}", ha="center", va="bottom", fontsize=8, fontweight="bold")
ax_side.barh(np.arange(len(H)), H.mean(axis=1).values, color="#9eb6cc", height=.8)
ax_side.set_ylim(len(H)-.5, -.5); ax_side.set_yticks([]); ax_side.set_xlabel("subject mean", fontsize=7); ax_side.tick_params(axis="x", labelsize=7)
cax = fig.add_axes([.18, .035, .48, .012]); fig.colorbar(im, cax=cax, orientation="horizontal", label="participant-level Macro-F1")
fig.savefig(out / "Fig3_subject_condition_heatmap.png", dpi=220, bbox_inches="tight", facecolor="white"); plt.close(fig)

# Main Figure 4: variance decomposition + mean ranks
X = F.values; n, k = X.shape; gm = X.mean(); ss_s = k * ((X.mean(1) - gm) ** 2).sum(); ss_m = n * ((X.mean(0) - gm) ** 2).sum(); ss_t = ((X - gm) ** 2).sum(); ss_r = ss_t - ss_s - ss_m
shares = np.array([ss_s, ss_m, ss_r]) / ss_t * 100
chi, pf = stats.friedmanchisquare(*[F[m] for m in ORDER]); W = chi / (n * (k - 1)); ranks = F.rank(axis=1, ascending=False).mean()
fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.2), gridspec_kw={"width_ratios": [1, 1.15]})
ax = axs[0]; left = 0
for sh, lab, c in zip(shares, ["subject", "model", "residual"], ["#12355b", "#E69F00", "#c9d3dc"]):
    ax.barh(0, sh, left=left, color=c, height=.5); 
    if sh > 6: ax.text(left + sh / 2, 0, f"{lab}\n{sh:.1f}%", ha="center", va="center", color="white" if lab == "subject" else "#222", fontsize=8.5)
    else: ax.annotate(f"{lab} {sh:.1f}%", (left + sh / 2, .27), (left + sh / 2, .6), ha="center", fontsize=8, arrowprops=dict(arrowstyle="-", color="#888"))
    left += sh
ax.set_xlim(0, 100); ax.set_ylim(-.6, .9); ax.set_yticks([]); ax.set_xlabel("share of total variance (%)"); ax.set_title("A  Where the variance lives", loc="left", fontweight="bold", fontsize=10); ax.spines["left"].set_visible(False)
ax.text(0, -.5, "residual = interaction + error (post hoc, descriptive)", fontsize=7, color="#667")
ax = axs[1]; o = ranks.sort_values().index
for i, m in enumerate(o): ax.hlines(i, 1, ranks[m], color=COL[m], lw=5, alpha=.5); ax.plot(ranks[m], i, "o", color=COL[m], ms=8); ax.text(ranks[m] + .07, i, f"{ranks[m]:.2f}", va="center", fontsize=8.5, fontweight="bold")
ax.set_yticks(range(5)); ax.set_yticklabels(o); ax.invert_yaxis(); ax.set_xlim(1, 5); ax.set_xlabel("mean Friedman rank (1 = best)")
ax.set_title("B  Mean ranks across 54 subjects", loc="left", fontweight="bold", fontsize=10); ax.text(0.99, 0.55, f"Friedman χ²(4) = {chi:.2f}\np = {pf:.4f}; W = {W:.3f}", ha="right", va="center", transform=ax.transAxes, fontsize=7.5, color="#667")
fig.tight_layout(); fig.savefig(out / "Fig4_variance_and_ranks.png", dpi=200, facecolor="white"); plt.close(fig)
print("Friedman macro-F1", round(chi, 4), pf, "W", round(W, 3), "ranks", ranks.round(2).to_dict(), "shares", shares.round(1))

# Main Figure 5: dz forest (macro-F1) with Holm p
nsub = 54; MDE05 = (1.959964 + .841621) / np.sqrt(nsub); MDE005 = (2.807034 + .841621) / np.sqrt(nsub)
fig, ax = plt.subplots(figsize=(7.6, 3.9)); P = PF.reindex(PF.dz.abs().sort_values(ascending=False).index).reset_index(drop=True)
ax.axvspan(-MDE005, MDE005, color="#fff1d6", zorder=0); ax.axvline(0, color="#333", lw=1)
for v, c, ls in [(MDE05, "#E69F00", ":"), (MDE005, "#D55E00", "--")]: ax.axvline(v, color=c, ls=ls, lw=1.4); ax.axvline(-v, color=c, ls=ls, lw=1.4)
for i, r in P.iterrows():
    ax.errorbar(r.dz, i, xerr=[[r.dz - r.lo], [r.hi - r.dz]], fmt="o", color="#12355b", ms=5, capsize=3, lw=1.3); ax.text(1.0, i, f"Holm p = {r.holm:.3f}", va="center", fontsize=7.5, color="#555")
ax.set_yticks(range(10)); ax.set_yticklabels([f"{r.a} – {r.b}" for _, r in P.iterrows()], fontsize=8); ax.invert_yaxis(); ax.set_xlim(-.95, 1.45); ax.set_xlabel("Cohen's dz (paired, bootstrap 95% CI)")
ax.text(-MDE005 - .02, 9.75, f"MDE {MDE005:.2f} (α = .005)", ha="right", fontsize=7.5, color="#D55E00"); ax.text(-MDE05 + .02, -.7, f"MDE {MDE05:.2f} (α = .05)", ha="left", fontsize=7.5, color="#B8860B")
fig.tight_layout(); fig.savefig(out / "Fig5_pairwise_macro_f1.png", dpi=200, facecolor="white"); plt.close(fig)

# Main Figure 6: sensitivity (macro-F1 observed |dz|)
zb = stats.norm.ppf(.8); al = {"α = 0.05": .05, "α = 0.005 (Bonferroni, 10 tests)": .005}; obs = PF.dz.abs().values
fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.7)); es = np.linspace(0, 1, 300)
for (lab, a), c in zip(al.items(), ["#E69F00", "#D55E00"]):
    za = stats.norm.ppf(1 - a / 2); axs[0].plot(es, stats.norm.cdf(es * np.sqrt(nsub) - za) + stats.norm.cdf(-es * np.sqrt(nsub) - za), color=c, lw=2.2, label=lab)
axs[0].axhline(.8, ls="--", color="#667", lw=1); axs[0].text(.01, .82, "80% power", color="#667", fontsize=8); axs[0].plot(obs, [.01] * len(obs), "|", color="#12355b", ms=13, mew=2)
axs[0].text(.99, .06, "navy ticks: observed |dz| (macro-F1)", ha="right", color="#12355b", fontsize=7.5); axs[0].set_xlabel("true effect size |dz|"); axs[0].set_ylabel("statistical power (n = 54)")
axs[0].set_title("A  What the design could detect", loc="left", fontweight="bold", fontsize=10); axs[0].legend(frameon=False, loc="center right", fontsize=7.5)
PO = PF.reindex(PF.dz.abs().sort_values().index); y = np.arange(len(PO))
for off, (lab, a), c in zip([-.2, .2], al.items(), ["#E69F00", "#D55E00"]):
    need = np.ceil(((stats.norm.ppf(1 - a / 2) + zb) / PO.dz.abs().values) ** 2); axs[1].barh(y + off, np.minimum(need, 400), .38, color=c, label=lab)
axs[1].axvline(nsub, color="#12355b", lw=2); axs[1].text(nsub + 5, 9.45, "n = 54", color="#12355b", fontsize=7.5); axs[1].set_yticks(y); axs[1].set_yticklabels([f"{r.a}–{r.b}" for _, r in PO.iterrows()], fontsize=7)
axs[1].set_xlabel("subjects needed for 80% power (axis capped at 400)"); axs[1].set_title("B  Sample size needed per contrast", loc="left", fontweight="bold", fontsize=10); axs[1].legend(frameon=False, loc="upper right", fontsize=7.5)
fig.tight_layout(); fig.savefig(out / "Fig6_sensitivity.png", dpi=200, facecolor="white"); plt.close(fig)

# Supplementary Figure S2: CNN vs linear, paired (macro-F1)
d = F["CNN-TCN"] - F["Linear"]; up, tie, dn = int((d > 0).sum()), int((d == 0).sum()), int((d < 0).sum())
fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.6)); ds = d.sort_values()
axs[0].bar(range(len(ds)), ds.values, color=np.where(ds.values > 0, "#CC79A7", "#0072B2")); axs[0].axhline(0, color="#222", lw=.8)
axs[0].set_xticks([]); axs[0].set_xlabel("subjects, sorted by paired difference"); axs[0].set_ylabel("macro-F1: CNN-TCN − Linear")
axs[0].text(.04, .95, f"CNN higher in {up} of 54 subjects ({up/54*100:.0f}%), {tie} tie, {dn} lower\nmean difference {d.mean():+.3f}; Holm p = {PF[(PF.a=='Linear')&(PF.b=='CNN-TCN')].holm.iloc[0]:.3f}", transform=axs[0].transAxes, va="top", fontsize=7.8)
axs[0].set_title("A  Who benefits from the compact CNN?", loc="left", fontweight="bold", fontsize=10)
axs[1].scatter(F["Linear"], F["CNN-TCN"], c=np.where(d > 0, "#CC79A7", "#0072B2"), s=16); lim = [.3, 1]; axs[1].plot(lim, lim, ":", color="#777"); axs[1].set_xlim(lim); axs[1].set_ylim(lim)
axs[1].set_xlabel("Linear macro-F1"); axs[1].set_ylabel("CNN-TCN macro-F1"); axs[1].set_title("B  Paired scatter", loc="left", fontweight="bold", fontsize=10)
fig.tight_layout(); fig.savefig(out / "SuppFig_S2_cnn_vs_linear.png", dpi=200, facecolor="white"); plt.close(fig)
print("CNN vs Linear macro-F1: up", up, "tie", tie, "down", dn, "min diff", round(d.min(), 3), "mean", round(d.mean(), 4))

# Main Figure 7: metric dependence of the CNN advantage
fig, ax = plt.subplots(figsize=(7.6, 3.6)); others = [m for m in ORDER if m != "CNN-TCN"]; yy = np.arange(4)
for off, T, lab, c in [(-.17, PF, "macro-F1 (primary)", "#999999"), (.17, PB, "balanced accuracy (secondary)", "#12355b")]:
    for i, o in enumerate(others):
        r = T[((T.a == o) & (T.b == "CNN-TCN")) | ((T.a == "CNN-TCN") & (T.b == o))].iloc[0]; sg = 1 if r.b == o else -1
        dz, lo, hi = sg * r.dz, (r.lo if sg == 1 else -r.hi), (r.hi if sg == 1 else -r.lo)
        ax.errorbar(dz, i + off, xerr=[[dz - lo], [hi - dz]], fmt="o", color=c, ms=6, capsize=3, lw=1.5, label=lab if i == 0 else None)
        ax.text(1.15, i + off, "Holm p < 0.001" if r.holm < .001 else f"Holm p = {r.holm:.3f}", va="center", fontsize=7.5, color=c)
ax.axvline(0, color="#333", lw=1); ax.axvline(MDE005, color="#D55E00", ls="--", lw=1.3)
ax.set_yticks(yy); ax.set_yticklabels([f"CNN-TCN vs {o}" for o in others]); ax.invert_yaxis(); ax.set_xlim(-.1, 1.40); ax.set_xlabel("Cohen's dz, CNN-TCN minus comparator (paired, bootstrap 95% CI)")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, 1.15), ncol=2, fontsize=7.2)
ax.text(.02, -.22, f"Dashed vertical line: MDE {MDE005:.2f} (Holm-adjusted α = .005)", transform=ax.transAxes, ha="left", va="top", color="#D55E00", fontsize=7.2)
fig.subplots_adjust(left=.25, right=.97, top=.80, bottom=.22); fig.savefig(out / "Fig7_endpoint_dependence.png", dpi=220, facecolor="white"); plt.close(fig)
print("MDE", round(MDE05, 3), round(MDE005, 3))

# ---------- Graphical abstract (2656 x 1062 px) ----------
fig = plt.figure(figsize=(13.28, 5.31), dpi=200)
fig.text(0.03, 0.92, "Zero-calibration cross-subject motor-imagery decoding on OpenBMI", fontsize=19, fontweight="bold", color="#12355b")
fig.text(0.03, 0.855, "54 participants · five fixed decoders · strict leave-one-subject-out; no held-out-participant data used for fitting, selection or calibration", fontsize=10.5, color="#555")
for met, T, x0, ttl in [("macro_f1", F, 0.05, "Macro-F1 (primary)"), ("balanced_accuracy", B, 0.54, "Balanced accuracy (secondary)")]:
    ax = fig.add_axes([x0, 0.27, 0.40, 0.50])
    for i, m in enumerate(ORDER):
        mu, lo, hi = desc(met, m); ax.errorbar(i, mu, yerr=[[mu - lo], [hi - mu]], fmt="o", color=COL[m], ms=10, capsize=6, lw=2.4); ax.text(i, hi + .008, f"{mu:.3f}", ha="center", fontsize=10, fontweight="bold", color=COL[m])
    if met == "balanced_accuracy": ax.axhline(.5, ls="--", color="#b22222", lw=1.6, label="chance 0.5"); ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, .06), fontsize=9.5)
    ax.set_xticks(range(5)); ax.set_xticklabels(["Linear", "LDA", "Linear\nSVM", "Spectral", "CNN-\nTCN"], fontsize=10); ax.set_xlim(-.5, 4.5); ax.set_ylim(.48, .74); ax.grid(axis="y", alpha=.25)
    ax.set_title(ttl, loc="left", fontsize=12.5, fontweight="bold")
fig.text(0.03, 0.10, "All five decoders are reliably above chance but modest; macro-F1 confirms no pairwise ranking, while on balanced accuracy the compact CNN beats the other four.", fontsize=11, color="#222")
fig.text(0.03, 0.045, "Large differences between people; one archived-run discrepancy disclosed; trial-level predictions and independent recomputation provided.", fontsize=10.5, color="#555", style="italic")
fig.savefig(out / "05_Graphical_Abstract.png", dpi=200, facecolor="white"); plt.close(fig)
