"""Dataset loading and windowing for UCI HAR (#240) and WISDM (#507).

Both loaders return (X, y, subjects, class_names) where X has shape
(n_windows, window_len, n_channels) and contains RAW inertial signals.
Results are cached as .npz files in data/processed/.
"""
from __future__ import annotations

import glob
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
PROC = os.path.join(ROOT, "data", "processed")

UCI_DIR = os.path.join(RAW, "uci", "UCI HAR Dataset")
WISDM_DIR = os.path.join(RAW, "wisdm", "wisdm-dataset")

UCI_SIGNALS = [
    "body_acc_x", "body_acc_y", "body_acc_z",
    "body_gyro_x", "body_gyro_y", "body_gyro_z",
    "total_acc_x", "total_acc_y", "total_acc_z",
]
UCI_CLASSES = ["WALKING", "WALKING_UPSTAIRS", "WALKING_DOWNSTAIRS",
               "SITTING", "STANDING", "LAYING"]

WISDM_CODES = list("ABCDEFGHIJKLMOPQRS")
WISDM_CLASSES = ["walking", "jogging", "stairs", "sitting", "standing",
                 "typing", "teeth", "soup", "chips", "pasta", "drinking",
                 "sandwich", "kicking", "catch", "dribbling", "writing",
                 "clapping", "folding"]
WISDM_FS = 20  # Hz


def load_uci_har():
    """UCI HAR: pre-segmented 2.56 s windows (128 samples @ 50 Hz, 50% overlap).

    The official train/test split is merged; subject ids are kept so that
    subject-wise protocols can be applied.
    """
    cache = os.path.join(PROC, "uci_har.npz")
    if os.path.exists(cache):
        d = np.load(cache)
        return d["X"], d["y"], d["s"], UCI_CLASSES
    Xs, ys, ss = [], [], []
    for part in ("train", "test"):
        chans = [np.loadtxt(os.path.join(UCI_DIR, part, "Inertial Signals",
                                         f"{sig}_{part}.txt"), dtype=np.float32)
                 for sig in UCI_SIGNALS]
        Xs.append(np.stack(chans, axis=-1))
        ys.append(np.loadtxt(os.path.join(UCI_DIR, part, f"y_{part}.txt"), dtype=int) - 1)
        ss.append(np.loadtxt(os.path.join(UCI_DIR, part, f"subject_{part}.txt"), dtype=int))
    X, y, s = np.concatenate(Xs), np.concatenate(ys), np.concatenate(ss)
    os.makedirs(PROC, exist_ok=True)
    np.savez_compressed(cache, X=X, y=y, s=s)
    return X, y, s, UCI_CLASSES


def _uci_streams():
    """Rebuild continuous recordings from the 50%-overlapping UCI HAR windows.

    Consecutive windows of the same (subject, activity) share 64 samples; a
    new stream starts whenever this continuity is broken. This allows the
    window length to be varied (1.28 / 2.56 / 5.12 s) on UCI HAR as well.
    """
    X, y, s, _ = load_uci_har()
    streams, ys, ss = [], [], []
    cur = [X[0]]
    for i in range(1, len(X)):
        cont = (y[i] == y[i - 1] and s[i] == s[i - 1]
                and np.abs(X[i - 1, 64:] - X[i, :64]).max() < 1e-5)
        if cont:
            cur.append(X[i, 64:])
        else:
            streams.append(np.concatenate(cur)); ys.append(y[i - 1]); ss.append(s[i - 1])
            cur = [X[i]]
    streams.append(np.concatenate(cur)); ys.append(y[-1]); ss.append(s[-1])
    return streams, np.array(ys), np.array(ss)


def _slide(streams, ys, ss, win, step):
    Xs, yl, sl = [], [], []
    for st, y, s in zip(streams, ys, ss):
        n = (len(st) - win) // step + 1
        if n <= 0:
            continue
        idx = np.arange(win)[None, :] + step * np.arange(n)[:, None]
        Xs.append(st[idx])
        yl.append(np.full(n, y))
        sl.append(np.full(n, s))
    return (np.concatenate(Xs).astype(np.float32), np.concatenate(yl),
            np.concatenate(sl))


def load_uci(window_s=2.56, overlap=0.5):
    """UCI HAR windows of arbitrary length from the rebuilt streams (50 Hz)."""
    win = int(round(window_s * 50))
    step = max(1, int(round(win * (1 - overlap))))
    streams, ys, ss = _uci_streams()
    return _slide(streams, ys, ss, win, step) + (UCI_CLASSES,)


def _read_wisdm_file(path):
    """Return dict activity_code -> (n,3) array sorted by timestamp."""
    rows = {}
    with open(path) as f:
        for line in f:
            line = line.strip().rstrip(";")
            if not line:
                continue
            p = line.split(",")
            if len(p) < 6:
                continue
            try:
                rows.setdefault(p[1], []).append(
                    (int(p[2]), float(p[3]), float(p[4]), float(p[5])))
            except ValueError:
                continue
    out = {}
    for act, r in rows.items():
        a = np.asarray(r, dtype=np.float64)
        a = a[np.argsort(a[:, 0], kind="stable")]
        out[act] = a[:, 1:].astype(np.float32)
    return out


def _wisdm_streams(device="watch"):
    """Continuous 6-channel (acc xyz + gyro xyz) streams per (subject, activity).

    Accelerometer and gyroscope files are recorded independently at 20 Hz;
    the two streams are aligned by sample index and truncated to the shorter
    length (a documented simplification, see paper Section VI).
    """
    cache = os.path.join(PROC, f"wisdm_{device}_streams.npz")
    if os.path.exists(cache):
        d = np.load(cache, allow_pickle=True)
        return list(d["streams"]), d["y"], d["s"]
    streams, ys, ss = [], [], []
    acc_files = sorted(glob.glob(os.path.join(WISDM_DIR, "raw", device, "accel", "*.txt")))
    for af in acc_files:
        subj = int(os.path.basename(af).split("_")[1])
        gf = af.replace(os.sep + "accel" + os.sep, os.sep + "gyro" + os.sep).replace("_accel_", "_gyro_")
        acc, gyr = _read_wisdm_file(af), _read_wisdm_file(gf)
        for code in WISDM_CODES:
            if code not in acc or code not in gyr:
                continue
            n = min(len(acc[code]), len(gyr[code]))
            if n < 20 * WISDM_FS:
                continue
            streams.append(np.concatenate([acc[code][:n], gyr[code][:n]], axis=1))
            ys.append(WISDM_CODES.index(code))
            ss.append(subj)
    os.makedirs(PROC, exist_ok=True)
    arr = np.empty(len(streams), dtype=object)
    arr[:] = streams
    np.savez_compressed(cache, streams=arr, y=np.array(ys), s=np.array(ss))
    return streams, np.array(ys), np.array(ss)


def load_wisdm(window_s=2.56, overlap=0.5, device="watch"):
    """Sliding windows over WISDM streams. window_s in seconds."""
    win = int(round(window_s * WISDM_FS))
    step = max(1, int(round(win * (1 - overlap))))
    streams, ys, ss = _wisdm_streams(device)
    return _slide(streams, ys, ss, win, step) + (WISDM_CLASSES,)


def load_dataset(name, window_s=2.56):
    if name == "uci":
        return load_uci(window_s) + (50,)
    if name == "wisdm":
        return load_wisdm(window_s) + (WISDM_FS,)
    raise ValueError(name)
