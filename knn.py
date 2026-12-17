"""k-NN source attribution (report, Section 6): for images judged fake, find the most likely
manipulation source by comparing the model's 1280-d CNN embedding with a labelled reference bank.

The bank is built once from your dataset with build_knn_bank.py and saved to models/knn_bank.npz.
If the file is missing the app still works; it just doesn't show the 'most similar source' card.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

K = 15  # report: "k-NN attribution accuracy (k = 15)"


def _pretty(label: str) -> str:
    return label.replace("_", " ").replace("-", " ").strip()


class SourceBank:
    def __init__(self, feats: np.ndarray, labels: np.ndarray, is_fake: np.ndarray, names: dict[str, str]):
        feats = feats.astype(np.float32)
        feats /= np.linalg.norm(feats, axis=1, keepdims=True) + 1e-12   # cosine similarity
        keep = is_fake.astype(bool)                                     # only fake sources can be named
        self.feats = feats[keep]
        self.labels = labels[keep]
        self.names = names

    @classmethod
    def load(cls, path: Path, names_path: Path | None = None) -> "SourceBank | None":
        if not path.exists():
            return None
        z = np.load(path, allow_pickle=False)
        names = {}
        if names_path and names_path.exists():
            names = json.loads(names_path.read_text(encoding="utf-8"))
        bank = cls(z["features"], z["labels"], z["is_fake"], names)
        return bank if len(bank.labels) else None

    def query(self, feat: np.ndarray) -> dict | None:
        q = feat.astype(np.float32)
        q /= np.linalg.norm(q) + 1e-12
        sims = self.feats @ q
        k = min(K, len(sims))
        top = np.argpartition(-sims, k - 1)[:k]
        votes: dict[str, float] = {}
        for i in top:                                   # similarity-weighted vote
            votes[str(self.labels[i])] = votes.get(str(self.labels[i]), 0.0) + max(float(sims[i]), 0.0)
        total = sum(votes.values()) or 1.0
        best = max(votes, key=votes.get)
        return {"name": self.names.get(best, _pretty(best)), "label": best,
                "match": round(votes[best] / total, 3), "k": int(k)}
