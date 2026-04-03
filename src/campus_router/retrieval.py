"""TF-IDF retrieval over policy chunks."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(frozen=True)
class PolicyChunk:
    chunk_id: str
    topic: str
    text: str


@dataclass(frozen=True)
class RetrievedChunk:
    chunk: PolicyChunk
    score: float


def load_policies(data_dir: Path) -> list[PolicyChunk]:
    path = data_dir / "policies.json"
    raw: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))
    return [
        PolicyChunk(chunk_id=item["id"], topic=item["topic"], text=item["text"])
        for item in raw
    ]


class PolicyIndex:
    """In-memory TF-IDF index over policy text."""

    def __init__(self, chunks: list[PolicyChunk]) -> None:
        self._chunks = chunks
        corpus = [c.text for c in chunks]
        self._vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            min_df=1,
        )
        self._matrix = self._vectorizer.fit_transform(corpus)

    def top_k(self, query: str, k: int = 3) -> list[RetrievedChunk]:
        q = self._vectorizer.transform([query])
        sims = cosine_similarity(q, self._matrix).flatten()
        order = np.argsort(-sims)
        out: list[RetrievedChunk] = []
        for idx in order[:k]:
            score = float(sims[idx])
            if score <= 0:
                continue
            out.append(RetrievedChunk(chunk=self._chunks[int(idx)], score=score))
        return out
