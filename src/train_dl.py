"""Training loop with early stopping on an inner validation set."""
import copy

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import f1_score

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def set_seed(seed):
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


@torch.no_grad()
def predict(model, X, bs=2048):
    model.eval()
    out = []
    for i in range(0, len(X), bs):
        xb = torch.from_numpy(X[i:i + bs]).to(DEVICE)
        out.append(model(xb).argmax(1).cpu().numpy())
    return np.concatenate(out)


def fit(model, Xtr, ytr, Xva, yva, seed, max_epochs=20, patience=4, bs=512, lr=2e-3):
    set_seed(seed)
    model.to(DEVICE)
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    loss_fn = nn.CrossEntropyLoss()
    Xt = torch.from_numpy(Xtr)
    yt = torch.from_numpy(ytr.astype(np.int64))
    g = torch.Generator().manual_seed(seed)
    best, best_state, bad, epochs = -1.0, None, 0, 0
    for ep in range(max_epochs):
        model.train()
        perm = torch.randperm(len(Xt), generator=g)
        for i in range(0, len(perm), bs):
            idx = perm[i:i + bs]
            xb, yb = Xt[idx].to(DEVICE, non_blocking=True), yt[idx].to(DEVICE, non_blocking=True)
            opt.zero_grad()
            loss_fn(model(xb), yb).backward()
            opt.step()
        f1 = f1_score(yva, predict(model, Xva), average="macro")
        epochs = ep + 1
        if f1 > best:
            best, best_state, bad = f1, copy.deepcopy(model.state_dict()), 0
        else:
            bad += 1
            if bad >= patience:
                break
    model.load_state_dict(best_state)
    return model, best, epochs
