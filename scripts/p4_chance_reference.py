#!/usr/bin/env python3
"""P4 revision (post hoc): above-chance analysis of held-out-subject balanced accuracy (binary task, chance 0.5)
from P4_PRIMARY_SUBJECT_LEVEL_RESULTS.csv. Writes P4_CHANCE_REFERENCE.csv.
Per model: mean balanced accuracy, one-sample two-sided Wilcoxon vs 0.5 (Holm over the five models),
participants above 0.5, and participants whose accuracy exceeds the one-sided binomial p<0.05 threshold for 200 trials.
"""
import argparse, pandas as pd, numpy as np
from scipy import stats
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--data-dir", type=Path, required=True, help="Extracted Reproducibility directory")
parser.add_argument("--output", type=Path, required=True, help="CSV output path")
args=parser.parse_args()
here=args.data_dir.expanduser().resolve()
s = pd.read_csv(here / "P4_PRIMARY_SUBJECT_LEVEL_RESULTS.csv")
n_trials = 200
k_crit = next(k for k in range(n_trials + 1) if stats.binom.sf(k - 1, n_trials, 0.5) < 0.05)
thr = k_crit / n_trials
rows, ps = [], []
for m, g in s.groupby("model_id", sort=False):
    b = g.sort_values("subject_id").balanced_accuracy.values
    acc = g.accuracy.values
    p = stats.wilcoxon(b - 0.5).pvalue; ps.append(p)
    rows.append(dict(model_id=m, mean_balanced_accuracy=b.mean(), n_subjects=len(b), n_above_0_5=int((b > 0.5).sum()),
                     n_above_binomial_threshold=int((acc >= thr).sum()), binomial_threshold_accuracy=thr, wilcoxon_p=p))
order = np.argsort(ps); mm = len(ps); adj = np.zeros(mm); run = 0
for r, i in enumerate(order):
    run = max(run, min(1.0, (mm - r) * ps[i])); adj[i] = run
out = pd.DataFrame(rows); out["p_holm_over_5"] = adj
out.to_csv(args.output.expanduser().resolve(), index=False)
pd.set_option("display.width", 250); print(out.round(5).to_string(index=False)); print("k_crit", k_crit, "thr", thr)
