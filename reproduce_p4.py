#!/usr/bin/env python3
"""P4 — statistical re-analysis from the shipped trial-level predictions.

Starts from P4_CANONICAL_PREDICTIONS.csv (54,000 held-out trial predictions: 54 participants x 200 trials x 5 models),
re-derives every participant-level metric, then re-runs the full inferential chain (Friedman, ten Holm-corrected
Wilcoxon contrasts per metric, effect sizes with bootstrap intervals, MDE, chance-referenced counts) and compares each number with the shipped
archived statistics.

What this does NOT re-execute: raw BDF -> preprocessing -> model fitting (no caches or raw data are redistributed).
The predictions themselves are therefore an input, not an output, of this check.

Usage:  python reproduce_p4.py --data-dir path/to/Reproducibility [--output-dir reproduction_output]
"""
import argparse, itertools, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--data-dir", type=Path, required=True, help="Path to the extracted Reproducibility folder from the companion data archive")
parser.add_argument("--output-dir", type=Path, default=Path("reproduction_output"), help="Directory for the validation report")
args = parser.parse_args()
R = args.data_dir.expanduser().resolve()
SHORT = {"eeg-linear-v1": "Linear", "eeg-lda-v1": "LDA", "eeg-linear-svm-v1": "Linear SVM", "eeg-spectral-v1": "Spectral", "eeg-lightweight-cnn-tcn-v1": "CNN-TCN"}
OUT = args.output_dir.expanduser().resolve(); OUT.mkdir(parents=True, exist_ok=True)
checks = []
def check(name, ok, detail=""):
    checks.append(dict(check=name, passed=bool(ok), detail=str(detail))); print(("PASS " if ok else "FAIL ") + name, detail)

pred = pd.read_csv(R / "P4_CANONICAL_PREDICTIONS.csv", usecols=["subject_id", "model_id", "true_label", "prediction"])
check("54,000 predictions = 54 participants x 5 models x 200 trials", len(pred) == 54000 and pred.subject_id.nunique() == 54 and pred.model_id.nunique() == 5 and pred.groupby(["model_id", "subject_id"]).size().eq(200).all())
rows = []
for (m, s), g in pred.groupby(["model_id", "subject_id"]):
    rows.append(dict(model_id=m, subject_id=s, macro_f1=f1_score(g.true_label, g.prediction, average="macro"), balanced_accuracy=balanced_accuracy_score(g.true_label, g.prediction), accuracy=accuracy_score(g.true_label, g.prediction)))
new = pd.DataFrame(rows)
old = pd.read_csv(R / "P4_PRIMARY_SUBJECT_LEVEL_RESULTS.csv")
mm = old.merge(new, on=["model_id", "subject_id"], suffixes=("_old", "_new"))
for met in ("macro_f1", "balanced_accuracy", "accuracy"):
    dmax = (mm[met + "_old"] - mm[met + "_new"]).abs().max()
    check(f"270 participant-model {met} values regenerated from trial predictions", len(mm) == 270 and dmax < 1e-12, f"max|diff|={dmax:.2e}")

A = pd.read_csv(R / "P4_FINAL_STATISTICAL_RESULTS.csv"); A = A[A.run == "primary"]
def holm(ps):
    o = np.argsort(ps); k = len(ps); a = np.zeros(k); r = 0
    for i, j in enumerate(o): r = max(r, min(1, (k - i) * ps[j])); a[j] = r
    return a
J = json.loads((R / "P4_FINAL_STATISTICAL_RESULTS.json").read_text())
for met in ("macro_f1", "balanced_accuracy", "accuracy"):
    W = new.pivot(index="subject_id", columns="model_id", values=met)
    chi, p = stats.friedmanchisquare(*[W[c] for c in W.columns]); arch = J["results"]["primary"][met]["friedman"]
    ks = [k for k in arch if "stat" in k or "chi" in k][0]
    check(f"{met}: Friedman statistic equals archived", abs(chi - float(arch[ks])) < 1e-8, f"{chi:.6f} vs {float(arch[ks]):.6f}")
    pr = list(itertools.combinations(W.columns, 2)); pv = np.array([stats.wilcoxon(W[a] - W[b]).pvalue for a, b in pr]); ph = holm(pv)
    ref = A[(A.metric == met) & (A.test_type == "paired_wilcoxon")].set_index(["model_a", "model_b"])
    dmax = 0.0
    for (a, b), x, y in zip(pr, pv, ph):
        sa, sb = SHORT[a], SHORT[b]; key = (sa, sb) if (sa, sb) in ref.index else (sb, sa); dmax = max(dmax, abs(ref.loc[key, "p_raw"] - x), abs(ref.loc[key, "p_holm"] - y))
    check(f"{met}: ten pairwise Wilcoxon raw and Holm p-values equal archived", dmax < 1e-9, f"max|diff|={dmax:.2e}")

# percentile-bootstrap confidence intervals and effect sizes, replicating the archived random-number sequence (seed 20261110, 20,000 resamples, primary run first)
MODELS = ["eeg-lda-v1", "eeg-lightweight-cnn-tcn-v1", "eeg-linear-svm-v1", "eeg-linear-v1", "eeg-spectral-v1"]
rng = np.random.default_rng(20261110); B = 20000; worst = 0.0; worst_dz = 0.0
for met in ("macro_f1", "accuracy", "balanced_accuracy"):
    W = new.pivot(index="subject_id", columns="model_id", values=met)[MODELS]; W = W.loc[sorted(W.index, key=lambda t: int(t.split("-")[1]))]   # numeric subject order, as in the archived run
    for m in MODELS:
        x = W[m].values; boot = x[rng.integers(0, len(x), size=(B, len(x)))].mean(axis=1); lo, hi = np.quantile(boot, [.025, .975])
        r = A[(A.metric == met) & (A.test_type == "descriptive") & (A.model_a == SHORT[m])].iloc[0]; worst = max(worst, abs(r.ci95_low - lo), abs(r.ci95_high - hi), abs(r.mean_a - x.mean()))
    for i, a in enumerate(MODELS):
        for b in MODELS[i + 1:]:
            diff = (W[a] - W[b]).values; boot = diff[rng.integers(0, len(diff), size=(B, len(diff)))].mean(axis=1); lo, hi = np.quantile(boot, [.025, .975])
            r = A[(A.metric == met) & (A.test_type == "paired_wilcoxon") & (A.model_a == SHORT[a]) & (A.model_b == SHORT[b])].iloc[0]
            worst = max(worst, abs(r.ci95_low - lo), abs(r.ci95_high - hi), abs(r.difference_mean - diff.mean())); worst_dz = max(worst_dz, abs(r.effect_size - diff.mean() / diff.std(ddof=1)))
check("bootstrap 95% CIs of means and of paired differences (3 metrics) re-derived with the archived seed", worst < 1e-9, f"max|diff|={worst:.2e}")
check("Cohen's dz of all 30 paired contrasts re-derived", worst_dz < 1e-9, f"max|diff|={worst_dz:.2e}")
mde = lambda a: (stats.norm.ppf(1 - a / 2) + stats.norm.ppf(.8)) / np.sqrt(54)
check("minimum detectable effect at n = 54, 80% power (alpha = .05 and .005): 0.381 and 0.497", abs(mde(.05) - .381) < 5e-4 and abs(mde(.005) - .497) < 5e-4, f"{mde(.05):.4f}, {mde(.005):.4f}")

# chance-referenced counts (post hoc)
ba = new.pivot(index="subject_id", columns="model_id", values="balanced_accuracy"); ac = new.pivot(index="subject_id", columns="model_id", values="accuracy")
kc = next(k for k in range(201) if stats.binom.sf(k - 1, 200, 0.5) < 0.05)
ch = pd.read_csv(R / "P4_CHANCE_REFERENCE.csv").set_index("model_id")
ok = all(int((ba[m] > 0.5).sum()) == ch.loc[m, "n_above_0_5"] and int((ac[m] >= kc / 200).sum()) == ch.loc[m, "n_above_binomial_threshold"] for m in ba.columns)
check("chance-referenced counts (above 0.5; above the 113/200 binomial threshold) equal the shipped table", ok, f"threshold={kc}/200")
rep = dict(passed=all(c["passed"] for c in checks), checks=checks, scope="statistical re-analysis from shipped trial-level predictions; preprocessing and model fitting are NOT re-executed")
(OUT / "P4_REPRODUCTION_REPORT.json").write_text(json.dumps(rep, indent=2))
print("\nOVERALL:", "PASS" if rep["passed"] else "FAIL"); sys.exit(0 if rep["passed"] else 1)
