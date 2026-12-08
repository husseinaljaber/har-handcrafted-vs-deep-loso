"""Run all experiments. Out-of-fold predictions are stored per configuration so
that every table / figure in the paper can be recomputed by src/analyze.py.

Usage (see run_all.sh for the exact plan used in the paper):
    python -m src.run_experiments --exp main --models LR RF SVM CNN CNNLSTM
    python -m src.run_experiments --exp window
    python -m src.run_experiments --exp size
    python -m src.run_experiments --exp loso --datasets uci --seeds 0 1 2
"""
import argparse
import json
import os
import time

import numpy as np
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold, train_test_split

from .data import PROC, ROOT, load_dataset
from .features import SENSOR_GROUPS, extract_features
from .models import CLASSICAL, DEEP, make_classical, make_deep, n_params

PRED_DIR = os.path.join(ROOT, "results", "preds")
LOG = os.path.join(ROOT, "results", "runs.jsonl")
N_FOLDS = 5


def subject_folds(subjects, seed, k=N_FOLDS):
    """Subject-wise k-fold (GroupKFold) with a seed-dependent subject shuffle."""
    rng = np.random.RandomState(seed)
    subs = rng.permutation(np.unique(subjects))
    for test_subs in np.array_split(subs, k):
        te = np.isin(subjects, test_subs)
        yield np.where(~te)[0], np.where(te)[0]


def loso_folds(subjects):
    """Leave-one-subject-out: one fold per subject (deterministic; seeds change only the model)."""
    for u in np.unique(subjects):
        te = subjects == u
        yield np.where(~te)[0], np.where(te)[0]


def random_folds(y, seed, k=N_FOLDS):
    """Window-level stratified k-fold (subject leakage; for comparison only)."""
    return StratifiedKFold(k, shuffle=True, random_state=seed).split(np.zeros(len(y)), y)


def inner_val_split(tr, y, s, protocol, seed):
    """Validation split taken from the training fold only (for early stopping)."""
    if protocol in ("subject", "loso"):
        rng = np.random.RandomState(seed + 1000)
        subs = rng.permutation(np.unique(s[tr]))
        nv = max(2, int(round(0.15 * len(subs))))
        va_mask = np.isin(s[tr], subs[:nv])
        return tr[~va_mask], tr[va_mask]
    a, b = train_test_split(tr, test_size=0.15, stratify=y[tr], random_state=seed + 1000)
    return a, b


def get_features(ds, window, X, fs):
    path = os.path.join(PROC, f"feats_{ds}_{window}.npy")
    if os.path.exists(path):
        return np.load(path)
    F = extract_features(X, fs, SENSOR_GROUPS[ds])
    np.save(path, F)
    return F


def run_config(ds, window, protocol, model, seed, data, width=64):
    X, y, s, classes, fs, F = data
    tag = f"{ds}_w{window}_{protocol}_{model}" + (f"_k{width}" if model == "CNN" and width != 64 else "") + f"_s{seed}"
    out = os.path.join(PRED_DIR, tag + ".npz")
    if os.path.exists(out):
        return
    y_pred = np.full(len(y), -1, dtype=np.int16)
    fold_ids = np.full(len(y), -1, dtype=np.int8)
    if protocol == "subject":
        folds = subject_folds(s, seed)
    elif protocol == "loso":
        folds = loso_folds(s)
    else:
        folds = random_folds(y, seed)
    t0, info = time.time(), {}
    fold_f1 = []
    for f, (tr, te) in enumerate(folds):
        if model in CLASSICAL:
            clf = make_classical(model, F.shape[1], seed)
            clf.fit(F[tr], y[tr])
            y_pred[te] = clf.predict(F[te])
        else:
            import torch
            from .train_dl import fit, predict
            tr2, va = inner_val_split(tr, y, s, protocol, seed)
            mu = X[tr2].mean((0, 1), keepdims=True)
            sd = X[tr2].std((0, 1), keepdims=True) + 1e-8
            Z = lambda idx: ((X[idx] - mu) / sd).astype(np.float32)
            net = make_deep(model, X.shape[2], len(classes), width=width)
            net, vf1, ep = fit(net, Z(tr2), y[tr2], Z(va), y[va], seed=seed * 100 + f)
            y_pred[te] = predict(net, Z(te))
            info.setdefault("epochs", []).append(ep)
            info.setdefault("val_f1", []).append(round(float(vf1), 4))
            info["params"] = n_params(net)
            torch.cuda.empty_cache()
        fold_ids[te] = f
        fold_f1.append(f1_score(y[te], y_pred[te], average="macro"))
    assert (y_pred >= 0).all()
    os.makedirs(PRED_DIR, exist_ok=True)
    np.savez_compressed(out, y_pred=y_pred, fold=fold_ids)
    rec = dict(dataset=ds, window=window, protocol=protocol, model=model, width=width,
               seed=seed, acc=accuracy_score(y, y_pred), macro_f1=f1_score(y, y_pred, average="macro"),
               fold_f1=[round(float(v), 4) for v in fold_f1], seconds=round(time.time() - t0, 1), **info)
    with open(LOG, "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    print(f"{tag:45s} acc={rec['acc']:.4f} F1={rec['macro_f1']:.4f} ({rec['seconds']}s)", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", choices=["main", "window", "size", "loso", "all"], default="all")
    ap.add_argument("--models", nargs="+", default=list(CLASSICAL + DEEP))
    ap.add_argument("--datasets", nargs="+", default=["uci", "wisdm"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[0, 1, 2, 3, 4])
    ap.add_argument("--random-seeds", nargs="+", type=int, default=None,
                    help="seeds for the (leaky) random-split protocol; default = --seeds")
    args = ap.parse_args()
    exps = ["main", "window", "size"] if args.exp == "all" else [args.exp]
    cache = {}

    def data(ds, w):
        if (ds, w) not in cache:
            cache.clear()
            X, y, s, classes, fs = load_dataset(ds, w)
            cache[(ds, w)] = (X, y, s, classes, fs, get_features(ds, w, X, fs))
        return cache[(ds, w)]

    for ds in args.datasets:
        if "main" in exps:
            for seed in args.seeds:
                for m in args.models:
                    run_config(ds, 2.56, "subject", m, seed, data(ds, 2.56))
                    if args.random_seeds is None or seed in args.random_seeds:
                        run_config(ds, 2.56, "random", m, seed, data(ds, 2.56))
        if "window" in exps:
            for w in (1.28, 5.12):
                for seed in args.seeds:
                    for m in args.models:
                        run_config(ds, w, "subject", m, seed, data(ds, w))
        if "loso" in exps:
            for seed in args.seeds:
                for m in args.models:
                    run_config(ds, 2.56, "loso", m, seed, data(ds, 2.56))
        if "size" in exps and "CNN" in args.models:
            for seed in args.seeds:
                for k in (8, 16, 32, 128):
                    run_config(ds, 2.56, "subject", "CNN", seed, data(ds, 2.56), width=k)


if __name__ == "__main__":
    main()
