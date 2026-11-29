"""Handcrafted time- and frequency-domain features (vectorised NumPy/SciPy).

For every channel plus the acceleration / gyroscope magnitude signals we
compute 17 statistics, and add the pairwise axis correlations per sensor.
"""
import numpy as np
from scipy import stats


def _channel_feats(x, fs):
    # x: (n, T)
    mean = x.mean(1)
    std = x.std(1)
    xc = x - mean[:, None]
    q75, q50, q25 = np.percentile(x, [75, 50, 25], axis=1)
    f = [mean, std, x.min(1), x.max(1), q50, q75 - q25,
         np.abs(xc).mean(1),                       # mean absolute deviation
         stats.skew(x, axis=1), stats.kurtosis(x, axis=1),
         (x ** 2).mean(1),                         # energy
         (np.diff(np.sign(xc), axis=1) != 0).mean(1),  # zero-crossing rate
         np.abs(np.diff(x, axis=1)).mean(1)]       # mean abs. first difference
    spec = np.abs(np.fft.rfft(xc, axis=1)) ** 2
    spec = spec[:, 1:] if spec.shape[1] > 1 else spec
    freqs = np.fft.rfftfreq(x.shape[1], 1 / fs)[1:]
    p = spec / (spec.sum(1, keepdims=True) + 1e-12)
    f += [freqs[spec.argmax(1)],                    # dominant frequency
          (p * freqs).sum(1),                       # spectral centroid
          -(p * np.log(p + 1e-12)).sum(1),          # spectral entropy
          p[:, freqs <= 3].sum(1),                  # low-band energy ratio (0-3 Hz)
          p[:, (freqs > 3) & (freqs <= 8)].sum(1)]       # 3-8 Hz band ratio
    return np.stack(f, 1)


def extract_features(X, fs, groups):
    """X: (n, T, C). groups: list of 3-channel index tuples (one per tri-axial sensor)."""
    chans = [X[:, :, c] for c in range(X.shape[2])]
    for g in groups:
        chans.append(np.linalg.norm(X[:, :, list(g)], axis=2))
    feats = [_channel_feats(c.astype(np.float64), fs) for c in chans]
    for g in groups:
        a, b, c = (X[:, :, i].astype(np.float64) for i in g)
        for u, v in ((a, b), (a, c), (b, c)):
            uc, vc = u - u.mean(1, keepdims=True), v - v.mean(1, keepdims=True)
            r = (uc * vc).sum(1) / (np.sqrt((uc ** 2).sum(1) * (vc ** 2).sum(1)) + 1e-12)
            feats.append(r[:, None])
    F = np.concatenate(feats, 1).astype(np.float32)
    return np.nan_to_num(F, nan=0.0, posinf=0.0, neginf=0.0)


SENSOR_GROUPS = {"uci": [(0, 1, 2), (3, 4, 5), (6, 7, 8)],
                 "wisdm": [(0, 1, 2), (3, 4, 5)]}
