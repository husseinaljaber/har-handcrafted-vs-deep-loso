"""Classical (handcrafted-feature) and deep (raw-signal) models."""
from sklearn.ensemble import RandomForestClassifier
from sklearn.kernel_approximation import Nystroem
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

CLASSICAL = ("LR", "RF", "SVM")
DEEP = ("CNN", "CNNLSTM")


def make_classical(name, n_features, seed):
    if name == "LR":   # simple baseline
        return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))
    if name == "RF":
        return RandomForestClassifier(n_estimators=200, n_jobs=4, random_state=seed)
    if name == "SVM":  # RBF kernel via Nystroem approximation (scales to 10^5 windows)
        return make_pipeline(StandardScaler(),
                             Nystroem(kernel="rbf", gamma=1.0 / n_features,
                                      n_components=1000, random_state=seed),
                             LinearSVC(C=1.0, max_iter=5000, random_state=seed))
    raise ValueError(name)


def make_deep(name, c_in, n_cls, width=64):
    from .models_dl import make_deep as _md
    return _md(name, c_in, n_cls, width)


def n_params(model):
    return sum(p.numel() for p in model.parameters())
