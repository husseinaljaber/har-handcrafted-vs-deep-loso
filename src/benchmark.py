"""Model size and single-window CPU inference latency (edge-device proxy).

All latencies are measured with ONE CPU thread and batch size 1, averaged over
300 windows after warm-up. For classical models the latency INCLUDES handcrafted
feature extraction. Output: results/efficiency.csv

    python -m src.benchmark
"""
import os
import pickle
import time

import numpy as np
import pandas as pd

from .data import ROOT, load_dataset
from .features import SENSOR_GROUPS, extract_features
from .models import make_classical
from .run_experiments import get_features, subject_folds

N_RUNS = 300


def classical_params(name, clf):
    if name == "RF":
        return sum(t.tree_.node_count for t in clf.estimators_)  # number of tree nodes
    if name == "LR":
        lr = clf[-1]
        return lr.coef_.size + lr.intercept_.size
    ny, svm = clf[1], clf[2]
    return ny.components_.size + svm.coef_.size + svm.intercept_.size


def main():
    import torch
    from .models_dl import make_deep
    torch.set_num_threads(1)
    rows = []
    for ds in ("uci", "wisdm"):
        X, y, s, classes, fs = load_dataset(ds, 2.56)
        F = get_features(ds, 2.56, X, fs)
        tr, te = next(subject_folds(s, 0))
        rng = np.random.RandomState(0)
        probe = te[rng.choice(len(te), N_RUNS, replace=False)]
        for name in ("LR", "RF", "SVM"):
            clf = make_classical(name, F.shape[1], 0).fit(F[tr], y[tr])
            if name == "RF":
                clf.set_params(n_jobs=1)
            for i in probe[:20]:
                clf.predict(extract_features(X[i:i + 1], fs, SENSOR_GROUPS[ds]))
            t0 = time.perf_counter()
            for i in probe:
                clf.predict(extract_features(X[i:i + 1], fs, SENSOR_GROUPS[ds]))
            lat = (time.perf_counter() - t0) / N_RUNS * 1000
            rows.append(dict(dataset=ds, model=name, width=0, params=classical_params(name, clf),
                             size_kb=len(pickle.dumps(clf)) / 1024, latency_ms=lat))
            print(rows[-1], flush=True)
        for name, width in [("CNN", 8), ("CNN", 16), ("CNN", 32), ("CNN", 64), ("CNN", 128), ("CNNLSTM", 64)]:
            net = make_deep(name, X.shape[2], len(classes), width=width).eval()
            n = sum(p.numel() for p in net.parameters())
            with torch.no_grad():
                xs = [torch.from_numpy(X[i:i + 1]) for i in probe]
                for x in xs[:20]:
                    net(x)
                t0 = time.perf_counter()
                for x in xs:
                    net(x)
                lat = (time.perf_counter() - t0) / N_RUNS * 1000
            rows.append(dict(dataset=ds, model=name, width=width if name == "CNN" else 64, params=n,
                             size_kb=n * 4 / 1024, latency_ms=lat))
            print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(ROOT, "results", "efficiency.csv"), index=False)


if __name__ == "__main__":
    main()
