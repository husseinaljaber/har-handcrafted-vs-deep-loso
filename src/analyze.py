"""Recompute every table, figure and statistic of the paper from results/preds.

    python -m src.analyze
"""
import glob
import json
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score

from .data import ROOT, load_dataset
from .stats_utils import bootstrap_ci, cliffs_delta, cohens_dz, friedman_nemenyi, wilcoxon

PRED = os.path.join(ROOT, "results", "preds")
FIG = os.path.join(ROOT, "figures")
TAB = os.path.join(ROOT, "paper", "tables")
MODELS = ["LR", "RF", "SVM", "CNN", "CNNLSTM"]
CLASSICAL, DEEP = ("LR", "RF", "SVM"), ("CNN", "CNNLSTM")
LABEL = {"LR": "LR", "RF": "RF", "SVM": "SVM", "CNN": "1D-CNN", "CNNLSTM": "CNN-LSTM"}
DSNAME = {"uci": "UCI HAR", "wisdm": "WISDM"}
TAG = re.compile(r"(uci|wisdm)_w([\d.]+)_(subject|random|loso)_([A-Z]+)(?:_k(\d+))?_s(\d+)")
W = "2.56"
plt.rcParams.update({"svg.fonttype": "none", "font.size": 8, "axes.titlesize": 8, "figure.dpi": 200, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "savefig.bbox": "tight", "font.family": ["Arial", "DejaVu Sans"]})
_gt = {}


def ground_truth(ds, w):
    if (ds, w) not in _gt:
        _, y, s, classes, _ = load_dataset(ds, float(w))
        _gt[(ds, w)] = (y, s, classes)
    return _gt[(ds, w)]


def per_subject_f1(y, yp, s):
    return np.array([f1_score(y[s == u], yp[s == u], average="macro") for u in np.unique(s)])


def load_all():
    rows, preds = [], {}
    for f in sorted(glob.glob(os.path.join(PRED, "*.npz"))):
        m = TAG.fullmatch(os.path.basename(f)[:-4])
        ds, w, proto, model, k, seed = m.groups()
        k = int(k) if k else 64
        y, s, _ = ground_truth(ds, w)
        yp = np.load(f)["y_pred"].astype(int)
        ps = per_subject_f1(y, yp, s)
        rows.append(dict(dataset=ds, window=float(w), protocol=proto, model=model, width=k,
                         seed=int(seed), acc=(yp == y).mean(), f1=f1_score(y, yp, average="macro"),
                         subj_mean=ps.mean(), subj_std=ps.std(), subj_min=ps.min()))
        preds[(ds, w, proto, model, k, int(seed))] = (yp, ps)
    return pd.DataFrame(rows), preds


def subj_scores(preds, ds, w, proto, model, k=64):
    """Per-subject macro-F1 averaged over the available seeds (None if missing)."""
    arr = [v[1] for key, v in preds.items() if key[:5] == (ds, w, proto, model, k)]
    return np.mean(arr, 0) if arr else None


def fmt(m, s, p=2):
    if np.isnan(s):
        return f"{100*m:.{p}f}"
    return f"{100*m:.{p}f}$\\pm${100*s:.{p}f}"


def pfmt(p):
    return "$<$0.001" if p < 0.001 else f"{p:.3f}"


def write(name, lines):
    while lines and lines[-1] == "\\midrule":
        lines = lines[:-1]
    with open(os.path.join(TAB, name), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def main():
    os.makedirs(FIG, exist_ok=True)
    os.makedirs(TAB, exist_ok=True)
    df, preds = load_all()
    df.to_csv(os.path.join(ROOT, "results", "all_runs.csv"), index=False)
    df = df[df.protocol != "loso"]  # LOSO runs are analysed by src/analyze_loso.py
    S = {}
    main_df = df[(df.window == 2.56) & (df.width == 64)]
    datasets = [d for d in ("uci", "wisdm") if d in set(main_df.dataset)]
    models = [m for m in MODELS if m in set(main_df.model)]
    sel = lambda ds, m, p: main_df[(main_df.dataset == ds) & (main_df.model == m) & (main_df.protocol == p)]

    # ---------------- Table 2: main results ----------------
    lines = []
    for ds in datasets:
        lines.append(f"\\multicolumn{{7}}{{l}}{{\\textit{{{DSNAME[ds]}}}}} \\\\")
        for m in models:
            r, sb = sel(ds, m, "random"), sel(ds, m, "subject")
            if len(sb) == 0:
                continue
            gap = (r.f1.mean() - sb.f1.mean()) if len(r) else np.nan
            rcell = fmt(r.f1.mean(), r.f1.std()) if len(r) else "--"
            lines.append(f"{LABEL[m]} & {len(sb)}/{len(r)} & {rcell} & {fmt(sb.acc.mean(), sb.acc.std())} & "
                         f"{fmt(sb.f1.mean(), sb.f1.std())} & {fmt(sb.subj_min.mean(), np.nan, 1)} & "
                         f"{'--' if np.isnan(gap) else f'{100*gap:.2f}'} \\\\")
            S[f"{ds}_{m}"] = dict(rand_f1=r.f1.mean() if len(r) else None, subj_f1=sb.f1.mean(), subj_f1_sd=sb.f1.std(),
                                  subj_acc=sb.acc.mean(), gap=gap, n_seeds=len(sb), n_seeds_random=len(r),
                                  worst_subject=sb.subj_min.mean(), subj_std=sb.subj_std.mean())
        lines.append("\\midrule")
    write("main.tex", lines)

    # ---------------- statistics ----------------
    stat = {}
    for ds in datasets:
        st = stat[ds] = {"leak": {}, "pairs": {}}
        for m in models:
            a, b = subj_scores(preds, ds, W, "random", m), subj_scores(preds, ds, W, "subject", m)
            if a is not None and b is not None:
                st["leak"][m] = dict(**wilcoxon(a, b), diff=float((a - b).mean()), ci=bootstrap_ci(a - b))
        avail = [m for m in models if subj_scores(preds, ds, W, "subject", m) is not None]
        M = np.stack([subj_scores(preds, ds, W, "subject", m) for m in avail], 1)
        if len(avail) >= 3:
            st["friedman"] = dict(models=avail, **friedman_nemenyi(M))
        mean_sub = {m: float(sel(ds, m, "subject").f1.mean()) for m in avail}
        cls, dp = [m for m in avail if m in CLASSICAL], [m for m in avail if m in DEEP]
        if cls and dp:
            st["best_classical"], st["best_deep"] = max(cls, key=mean_sub.get), max(dp, key=mean_sub.get)
            for d in dp:
                for c in cls:
                    a, b = subj_scores(preds, ds, W, "subject", d), subj_scores(preds, ds, W, "subject", c)
                    st["pairs"][f"{d}-{c}"] = dict(**wilcoxon(a, b), diff=float((a - b).mean()), ci=bootstrap_ci(a - b),
                                                   cliff=cliffs_delta(a, b), dz=cohens_dz(a, b),
                                                   wins=int((a > b).sum()), n=int(len(a)))
    S["stats"] = stat

    lines = []
    for ds in datasets:
        for key, v in stat[ds]["pairs"].items():
            d, c = key.split("-")
            lines.append(f"{DSNAME[ds]} & {LABEL[d]} -- {LABEL[c]} & {100*v['diff']:+.2f} & "
                         f"[{100*v['ci'][0]:+.2f}, {100*v['ci'][1]:+.2f}] & {pfmt(v['p'])} & {v['r_rb']:+.2f} & "
                         f"{v['wins']}/{v['n']} \\\\")
        lines.append("\\midrule")
    write("stats.tex", lines)

    lines = []
    for ds in datasets:
        for m, v in stat[ds]["leak"].items():
            lines.append(f"{DSNAME[ds]} & {LABEL[m]} & {100*v['diff']:+.2f} & [{100*v['ci'][0]:+.2f}, {100*v['ci'][1]:+.2f}] & "
                         f"{pfmt(v['p'])} & {v['r_rb']:+.2f} \\\\")
        lines.append("\\midrule")
    write("leak.tex", lines)

    lines = []
    for ds in datasets:
        fr = stat[ds].get("friedman")
        if fr:
            rk = {m: r for m, r in zip(fr["models"], fr["avg_ranks"])}
            cells = " & ".join(f"{rk[m]:.2f}" if m in rk else "--" for m in MODELS)
            lines.append(f"{DSNAME[ds]} & {cells} & {fr['chi2']:.1f} & {pfmt(fr['p'])} & {fr['cd']:.2f} \\\\")
    write("friedman.tex", lines)

    # ---------------- Fig: protocols ----------------
    fig, axes = plt.subplots(1, len(datasets), figsize=(7.0, 2.1))
    axes = np.atleast_1d(axes)
    for ax, ds in zip(axes, datasets):
        x = np.arange(len(models))
        for j, (proto, col, lab) in enumerate((("random", "#b3bcc6", "Random split (leaky)"),
                                               ("subject", "#1f5f8b", "Subject-wise 5-fold"))):
            g = main_df[(main_df.dataset == ds) & (main_df.protocol == proto)].groupby("model").f1
            mu, sd = g.mean().reindex(models), g.std().reindex(models).fillna(0)
            ax.bar(x + (j - 0.5) * 0.38, 100 * mu, 0.38, yerr=100 * sd, color=col, label=lab, capsize=2)
        ax.set_xticks(x, [LABEL[m] for m in models])
        ax.set_title(DSNAME[ds])
        ax.set_ylabel("Macro-F1 (%)")
        lo = 100 * main_df[main_df.dataset == ds].f1.min()
        ax.set_ylim(max(0, np.floor(lo / 5) * 5 - 5), 100)
        ax.grid(axis="y", alpha=.3)
    axes[0].legend(loc="lower left", fontsize=6.5)
    fig.savefig(os.path.join(FIG, "fig_protocols.pdf"))
    fig.savefig(os.path.join(FIG, "fig_protocols.svg"))
    plt.close(fig)

    # ---------------- Fig: per-subject distribution ----------------
    fig, axes = plt.subplots(1, len(datasets), figsize=(7.0, 2.1))
    axes = np.atleast_1d(axes)
    for ax, ds in zip(axes, datasets):
        data = [100 * subj_scores(preds, ds, W, "subject", m) for m in models]
        ax.boxplot(data, widths=.55, showmeans=True, showfliers=False,
                   meanprops=dict(marker="^", markersize=3, markerfacecolor="#c0392b", markeredgecolor="#c0392b"))
        for i, d in enumerate(data):
            ax.scatter(np.full(len(d), i + 1) + np.random.RandomState(i).uniform(-.17, .17, len(d)), d,
                       s=3, alpha=.55, color="#1f5f8b", zorder=3)
        ax.set_xticks(range(1, len(models) + 1), [LABEL[m] for m in models])
        ax.set_title(f"{DSNAME[ds]}: per-subject macro-F1")
        ax.set_ylabel("Macro-F1 (%)")
        ax.grid(axis="y", alpha=.3)
    fig.savefig(os.path.join(FIG, "fig_subjects.pdf"))
    fig.savefig(os.path.join(FIG, "fig_subjects.svg"))
    plt.close(fig)

    # ---------------- Window size ----------------
    wdf = df[(df.protocol == "subject") & (df.width == 64)]
    lines = []
    wds = [d for d in datasets if wdf[wdf.dataset == d].window.nunique() > 1]
    fig, axes = plt.subplots(1, len(wds), figsize=(3.5 * len(wds), 2.0))
    axes = np.atleast_1d(axes)
    for ax, ds in zip(axes, wds):
        for m in models:
            g = wdf[(wdf.dataset == ds) & (wdf.model == m)].groupby("window").f1
            if g.ngroups < 2:
                continue
            mu, sd = g.mean(), g.std()
            ax.errorbar(mu.index, 100 * mu.values, yerr=100 * sd.values, marker="o", ms=3, capsize=2, label=LABEL[m],
                        ls="-" if m in CLASSICAL else "--")
            cells = " & ".join(fmt(mu[w], sd[w]) if w in mu.index else "--" for w in (1.28, 2.56, 5.12))
            lines.append(f"{DSNAME[ds]} & {LABEL[m]} & {cells} \\\\")
            S.setdefault("window", {})[f"{ds}_{m}"] = {str(w): float(v) for w, v in mu.items()}
        ax.set_xticks([1.28, 2.56, 5.12])
        ax.set_xlabel("Window length (s)")
        ax.set_ylabel("Macro-F1 (%)")
        ax.set_title(DSNAME[ds] + " (subject-wise)")
        ax.grid(alpha=.3)
        lines.append("\\midrule")
    axes[-1].legend(fontsize=6, ncol=2)
    fig.savefig(os.path.join(FIG, "fig_window.pdf"))
    fig.savefig(os.path.join(FIG, "fig_window.svg"))
    plt.close(fig)
    write("window.tex", lines)
    for ds in datasets:
        for m in models:
            a, b = subj_scores(preds, ds, "5.12", "subject", m), subj_scores(preds, ds, "1.28", "subject", m)
            if a is not None and b is not None:
                S.setdefault("window_tests", {})[f"{ds}_{m}"] = dict(**wilcoxon(a, b), diff=float((a - b).mean()))

    # ---------------- per-class F1 and confusion matrices ----------------
    for ds in datasets:
        y, s, classes = ground_truth(ds, W)
        n = len(classes)
        pcs = {}
        for m in models:
            cms, f1s = [], []
            for key, (yp, _) in preds.items():
                if key[:5] == (ds, W, "subject", m, 64):
                    cms.append(confusion_matrix(y, yp, labels=range(n), normalize="true"))
                    f1s.append(f1_score(y, yp, average=None, labels=range(n)))
            if cms:
                pcs[m] = (np.mean(cms, 0), np.mean(f1s, 0))
        S.setdefault("per_class", {})[ds] = {m: dict(zip(classes, v[1].round(4).tolist())) for m, v in pcs.items()}
        bc, bd = stat[ds].get("best_classical"), stat[ds].get("best_deep")
        if not (bc and bd):
            continue
        fig, axes = plt.subplots(1, 2, figsize=(6.0, 2.6) if n <= 6 else (7.0, 3.5))
        for ax, m in zip(axes, (bc, bd)):
            cm = pcs[m][0]
            ax.imshow(cm, cmap="Blues", vmin=0, vmax=1)
            short = [c.lower().replace("walking_", "w_") for c in classes]
            ax.set_xticks(range(n), short, rotation=90, fontsize=6)
            ax.set_yticks(range(n), short, fontsize=6)
            for i in range(n):
                for j in range(n):
                    if n <= 6 or cm[i, j] >= 0.05:
                        ax.text(j, i, f"{100*cm[i,j]:.0f}", ha="center", va="center", fontsize=5.5 if n <= 6 else 4,
                                color="white" if cm[i, j] > .5 else "black")
            ax.set_title(f"{DSNAME[ds]} — {LABEL[m]} (subject-wise, %)")
            ax.set_xlabel("Predicted")
            ax.set_ylabel("True")
        fig.savefig(os.path.join(FIG, f"fig_cm_{ds}.pdf"))
        fig.savefig(os.path.join(FIG, f"fig_cm_{ds}.svg"))
        plt.close(fig)
        if ds == "uci":
            S["uci_sit_stand"] = {m: dict(sit_as_stand=float(pcs[m][0][3, 4]), stand_as_sit=float(pcs[m][0][4, 3]))
                                  for m in pcs}
        if ds == "wisdm":
            off = {}
            for m in (bc, bd):
                cm = pcs[m][0].copy()
                np.fill_diagonal(cm, 0)
                idx = np.dstack(np.unravel_index(np.argsort(-cm.ravel())[:5], cm.shape))[0]
                off[m] = [(classes[i], classes[j], float(cm[i, j])) for i, j in idx]
            S["wisdm_top_confusions"] = off

    lines = []
    for ds in datasets:
        bc, bd = stat[ds].get("best_classical"), stat[ds].get("best_deep")
        if not (bc and bd):
            continue
        pc = S["per_class"][ds]
        _, _, classes = ground_truth(ds, W)
        for c in classes:
            lines.append(f"{DSNAME[ds]} & {c.lower().replace('_', ' ')} & {100*pc[bc][c]:.1f} & {100*pc[bd][c]:.1f} & "
                         f"{100*(pc[bd][c]-pc[bc][c]):+.1f} \\\\")
        lines.append("\\midrule")
    write("perclass.tex", lines)

    # ---------------- efficiency / model size ----------------
    eff_path = os.path.join(ROOT, "results", "efficiency.csv")
    cnn_df = df[(df.protocol == "subject") & (df.window == 2.56) & (df.model == "CNN")]

    def scores_for(ds, r):
        if r.model == "CNN":
            return cnn_df[(cnn_df.dataset == ds) & (cnn_df.width == r.width)].f1
        return sel(ds, r.model, "subject").f1

    if os.path.exists(eff_path):
        eff = pd.read_csv(eff_path)
        lines = []
        for ds in datasets:
            for _, r in eff[eff.dataset == ds].iterrows():
                g = scores_for(ds, r)
                if len(g) == 0:
                    continue
                name = LABEL[r.model] + (f" ($k$={int(r.width)})" if r.model == "CNN" else "")
                lines.append(f"{DSNAME[ds]} & {name} & {int(r.params):,} & {r.size_kb:,.1f} & {r.latency_ms:.2f} & "
                             f"{fmt(g.mean(), g.std() if len(g) > 1 else np.nan)} \\\\".replace(",", "{,}"))
                S.setdefault("efficiency", {})[f"{ds}_{r.model}_{int(r.width)}"] = dict(
                    params=int(r.params), size_kb=float(r.size_kb), latency_ms=float(r.latency_ms), f1=float(g.mean()))
            lines.append("\\midrule")
        write("efficiency.tex", lines)
        fig, axes = plt.subplots(1, len(datasets), figsize=(7.0, 2.1))
        axes = np.atleast_1d(axes)
        for ax, ds in zip(axes, datasets):
            for _, r in eff[eff.dataset == ds].iterrows():
                g = scores_for(ds, r)
                if len(g) == 0:
                    continue
                kind = "CNN" if r.model == "CNN" else ("cls" if r.model in CLASSICAL else "dl")
                col = {"CNN": "#1f5f8b", "cls": "#c0392b", "dl": "#27ae60"}[kind]
                ax.errorbar(r.size_kb, 100 * g.mean(), yerr=100 * (g.std() if len(g) > 1 else 0), marker="os^"[["CNN", "cls", "dl"].index(kind)],
                            ms=4, capsize=2, color=col)
                lab = f"CNN k={int(r.width)}" if kind == "CNN" else LABEL[r.model]
                ax.annotate(lab, (r.size_kb, 100 * g.mean()), fontsize=5.5, xytext=(3, -8), textcoords="offset points")
            ax.set_xscale("log")
            ax.set_xlabel("Model size (KB, log scale)")
            ax.set_ylabel("Macro-F1 (%)")
            ax.set_title(DSNAME[ds] + " (subject-wise)")
            ax.grid(alpha=.3)
        fig.savefig(os.path.join(FIG, "fig_size.pdf"))
        fig.savefig(os.path.join(FIG, "fig_size.svg"))
        plt.close(fig)

    for ds in datasets:
        y, s, classes = ground_truth(ds, W)
        S[f"{ds}_n"] = dict(windows=int(len(y)), subjects=int(len(np.unique(s))), classes=len(classes))
    with open(os.path.join(ROOT, "results", "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(S, fh, indent=1, default=float)
    print(json.dumps({k: v for k, v in S.items() if k != "per_class"}, indent=1, default=float))


if __name__ == "__main__":
    main()
