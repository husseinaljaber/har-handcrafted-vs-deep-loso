"""Statistical helpers: Wilcoxon, effect sizes, bootstrap CI, Friedman + Nemenyi."""
import numpy as np
from scipy import stats

# Critical values q_0.05 for the two-tailed Nemenyi test (Demsar, 2006), k = 2..10
Q05 = {2: 1.960, 3: 2.343, 4: 2.569, 5: 2.728, 6: 2.850, 7: 2.949, 8: 3.031, 9: 3.102, 10: 3.164}


def wilcoxon(a, b):
    """Paired Wilcoxon signed-rank test + matched-pairs rank-biserial correlation."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = a - b
    if np.allclose(d, 0):
        return dict(W=0.0, p=1.0, r_rb=0.0)
    res = stats.wilcoxon(a, b, zero_method="wilcox")
    nz = d[d != 0]
    r = stats.rankdata(np.abs(nz))
    rb = (r[nz > 0].sum() - r[nz < 0].sum()) / r.sum()
    return dict(W=float(res.statistic), p=float(res.pvalue), r_rb=float(rb))


def cliffs_delta(a, b):
    a, b = np.asarray(a)[:, None], np.asarray(b)[None, :]
    return float(((a > b).sum() - (a < b).sum()) / (a.size * b.size))


def cohens_dz(a, b):
    d = np.asarray(a) - np.asarray(b)
    return float(d.mean() / (d.std(ddof=1) + 1e-12))


def bootstrap_ci(d, n=10000, seed=0, alpha=0.05):
    """Percentile bootstrap CI for the mean of paired differences."""
    d = np.asarray(d)
    rng = np.random.RandomState(seed)
    m = d[rng.randint(0, len(d), (n, len(d)))].mean(1)
    return [float(np.percentile(m, 100 * alpha / 2)), float(np.percentile(m, 100 * (1 - alpha / 2)))]


def friedman_nemenyi(M):
    """M: (n_blocks, k_methods) scores (higher = better)."""
    n, k = M.shape
    chi2, p = stats.friedmanchisquare(*[M[:, j] for j in range(k)])
    ranks = np.apply_along_axis(lambda r: stats.rankdata(-r), 1, M).mean(0)
    cd = Q05[k] * np.sqrt(k * (k + 1) / (6.0 * n))
    return dict(chi2=float(chi2), p=float(p), avg_ranks=ranks.tolist(), cd=float(cd))
