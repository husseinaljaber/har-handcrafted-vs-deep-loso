"""Deep models operating on raw inertial windows (B, T, C)."""
import torch
import torch.nn as nn


class CNN1D(nn.Module):
    def __init__(self, c_in, n_cls, width=64, k=5, dropout=0.5):
        super().__init__()
        w = width
        self.net = nn.Sequential(
            nn.Conv1d(c_in, w, k, padding=k // 2), nn.BatchNorm1d(w), nn.ReLU(), nn.MaxPool1d(2),
            nn.Conv1d(w, w, k, padding=k // 2), nn.BatchNorm1d(w), nn.ReLU(), nn.MaxPool1d(2),
            nn.Conv1d(w, w, k, padding=k // 2), nn.BatchNorm1d(w), nn.ReLU(),
            nn.AdaptiveAvgPool1d(1), nn.Flatten(), nn.Dropout(dropout), nn.Linear(w, n_cls))

    def forward(self, x):          # x: (B, T, C)
        return self.net(x.transpose(1, 2))


class LSTMNet(nn.Module):
    def __init__(self, c_in, n_cls, hidden=64, layers=2, dropout=0.5):
        super().__init__()
        self.lstm = nn.LSTM(c_in, hidden, layers, batch_first=True, dropout=0.2)
        self.head = nn.Sequential(nn.Dropout(dropout), nn.Linear(hidden, n_cls))

    def forward(self, x):
        out, _ = self.lstm(x)
        return self.head(out[:, -1])


class CNNLSTM(nn.Module):
    """Compact DeepConvLSTM-style model: 2 conv layers followed by an LSTM."""
    def __init__(self, c_in, n_cls, width=64, hidden=64, k=5, dropout=0.5):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv1d(c_in, width, k, padding=k // 2), nn.BatchNorm1d(width), nn.ReLU(),
            nn.Conv1d(width, width, k, padding=k // 2), nn.BatchNorm1d(width), nn.ReLU(),
            nn.MaxPool1d(2))
        self.lstm = nn.LSTM(width, hidden, batch_first=True)
        self.head = nn.Sequential(nn.Dropout(dropout), nn.Linear(hidden, n_cls))

    def forward(self, x):
        h = self.conv(x.transpose(1, 2)).transpose(1, 2)
        out, _ = self.lstm(h)
        return self.head(out[:, -1])


def make_deep(name, c_in, n_cls, width=64):
    if name == "CNN":
        return CNN1D(c_in, n_cls, width=width)
    if name == "LSTM":
        return LSTMNet(c_in, n_cls)
    if name == "CNNLSTM":
        return CNNLSTM(c_in, n_cls)
    raise ValueError(name)

