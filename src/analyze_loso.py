"""Leave-one-subject-out (LOSO) analysis on UCI HAR (paper Section V-D, Table IX).

Compares LOSO with the subject-wise 5-fold protocol per subject and repeats the
model comparison (Friedman + Nemenyi, deep vs. classical Wilcoxon) under LOSO.
Writes paper/tables/loso.tex, paper/tables/loso_friedman.tex and results/loso_summary.json.

    python -m src.run_experiments --exp loso --datasets uci --seeds 0 1 2
    python -m src.analyze_loso
"""
import glob
import json
import os

import numpy as np
from sklearn.metrics import accuracy_score, f1_score

from .analyze import CLASSICAL, DEEP, LABEL, MODELS, PRED, TAG, TAB, fmt, ground_truth, per_subject_f1, pfmt, write
from .data import ROOT
from .stats_utils import bootstrap_ci, friedman_nemenyi, wilcoxon

DS, W = "uci", "2.56"


def load(proto):
    """{model: list of (seed, y_pred, per-subject F1)} for UCI HAR at 2.56 s."""
    y, s, _ = ground_truth(DS, W)
    out = {}
    for f in sorted(glob.glob(os.path.join(PRED, f"{DS}_w{W}_{proto}_*.npz"))):
        m = TAG.fullmatch(os.path.basename(f)[:-4])
        _, _, _, model, k, seed = m.groups()
        if k:  # model-size variants are not part of this comparison
            continue
        yp = np.load(f)["y_pred"].astype(int)
        out.setdefault(model, []).append((int(seed), yp, per_subject_f1(y, yp, s)))
    return out


def main():
    y, s, _ = ground_truth(DS, W)
    lo, sw = load("loso"), load("subject")
    models = [m for m in MODELS if m in lo]
    subj = lambda runs: np.mean([r[2] for r in runs], 0)
    S = {"models": {}, "pairs": {}}

    lines = []
    for m in models:
        f1 = np.array([f1_score(y, r[1], average="macro") for r in lo[m]])
        acc = np.array([accuracy_score(y, r[1]) for r in lo[m]])
        worst = np.mean([r[2].min() for r in lo[m]])
        f1_sw = np.mean([f1_score(y, r[1], average="macro") for r in sw[m]])
        a, b = subj(lo[m]), subj(sw[m])
        v = dict(**wilcoxon(a, b), diff=float((a - b).mean()), ci=bootstrap_ci(a - b))
        S["models"][m] = dict(n_seeds=len(f1), f1=float(f1.mean()), f1_sd=float(f1.std()), acc=float(acc.mean()),
                              worst_subject=float(worst), subj_wise_f1=float(f1_sw), loso_minus_subject=v)
        lines.append(f"{LABEL[m]} & {len(f1)} & {fmt(f1.mean(), f1.std())} & "
                     f"{fmt(worst, np.nan, 1)} & {fmt(f1_sw, np.nan)} & {100*v['diff']:+.2f} & "
                     f"[{100*v['ci'][0]:+.2f}, {100*v['ci'][1]:+.2f}] & {pfmt(v['p'])} \\\\")
    write("loso.tex", lines)

    M = np.stack([subj(lo[m]) for m in models], 1)
    if len(models) >= 3:
        fr = S["friedman"] = dict(models=models, **friedman_nemenyi(M))
        rk = dict(zip(fr["models"], fr["avg_ranks"]))
        cells = " & ".join(f"{rk[m]:.2f}" if m in rk else "--" for m in MODELS)
        write("loso_friedman.tex", [f"UCI HAR (LOSO) & {cells} & {fr['chi2']:.1f} & {pfmt(fr['p'])} & {fr['cd']:.2f} \\\\"])
    for d in [m for m in models if m in DEEP]:
        for c in [m for m in models if m in CLASSICAL]:
            a, b = subj(lo[d]), subj(lo[c])
            S["pairs"][f"{d}-{c}"] = dict(**wilcoxon(a, b), diff=float((a - b).mean()), ci=bootstrap_ci(a - b),
                                          wins=int((a > b).sum()), n=int(len(a)))
    with open(os.path.join(ROOT, "results", "loso_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(S, fh, indent=1)
    print(json.dumps(S, indent=1))


if __name__ == "__main__":
    main()
