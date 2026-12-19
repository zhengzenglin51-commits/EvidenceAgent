from __future__ import annotations

import math
import time
from collections import Counter
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

from .corpus import Chunk
from .text import tokenize


MODES = ["bm25", "vector", "hybrid", "hybrid_rerank"]


@dataclass
class RetrievalHit:
    chunk: Chunk
    score: float
    bm25: float = 0.0
    vector: float = 0.0
    signals: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        c = self.chunk
        return {
            "chunk_id": c.id,
            "source_file": c.source_file,
            "doc_title": c.doc_title,
            "heading_path": c.heading_path,
            "url": c.url,
            "excerpt": c.text,
            "score": round(float(self.score), 6),
            "bm25": round(float(self.bm25), 6),
            "vector": round(float(self.vector), 6),
            "signals": {k: round(float(v), 6) for k, v in self.signals.items()},
        }


class BM25Index:
    def __init__(self, tokenized_docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.doc_tfs: list[Counter] = [Counter(t) for t in tokenized_docs]
        self.doc_lens = np.array([len(t) for t in tokenized_docs], dtype=np.float32)
        self.avgdl = float(self.doc_lens.mean()) if len(self.doc_lens) else 0.0
        self.n = len(tokenized_docs)
        df: Counter = Counter()
        for tf in self.doc_tfs:
            df.update(tf.keys())
        self.idf = {term: math.log((self.n - n + 0.5) / (n + 0.5) + 1.0) for term, n in df.items()}

    def scores(self, query: str | list[str]) -> np.ndarray:
        q_tokens = tokenize(query) if isinstance(query, str) else query
        out = np.zeros(self.n, dtype=np.float32)
        for term in set(q_tokens):
            idf = self.idf.get(term)
            if idf is None:
                continue
            for i, tf in enumerate(self.doc_tfs):
                f = tf.get(term, 0)
                if f:
                    denom = f + self.k1 * (1.0 - self.b + self.b * self.doc_lens[i] / max(self.avgdl, 1e-9))
                    out[i] += idf * f * (self.k1 + 1.0) / denom
        return out


class Retriever:
    """Deterministic retrieval over EvidenceAgent chunks.

    Modes:
      bm25          - lexical BM25 only
      vector        - char n-gram TF-IDF -> SVD 128d, cosine similarity
      hybrid        - Reciprocal Rank Fusion of BM25 + vector
      hybrid_rerank - take top candidate_k by hybrid, reorder with transparent
                      feature scores: BM25 norm, vector cosine, heading overlap.
                      This is NOT a cross-encoder; naming is explicit on purpose.
    """

    def __init__(self, chunks: list[Chunk], vector_dim: int = 128, seed: int = 42):
        self.chunks = chunks
        self.texts = [c.retrieval_text() for c in chunks]
        self.tokens = [tokenize(t) for t in self.texts]
        self.bm25 = BM25Index(self.tokens)
        self.vectorizer = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(2, 4), max_features=30000, sublinear_tf=True, dtype=np.float32
        )
        self.x = self.vectorizer.fit_transform(self.texts)
        n_comp = max(1, min(vector_dim, self.x.shape[0] - 1, self.x.shape[1] - 1))
        self.svd = TruncatedSVD(n_components=n_comp, random_state=seed)
        self.vectors = normalize(self.svd.fit_transform(self.x)).astype(np.float32)
        self._heading_tokens = [set(tokenize(" ".join(c.heading_path[1:]) + " " + c.doc_title)) for c in chunks]

    def _vector_scores(self, query: str) -> np.ndarray:
        q = normalize(self.vectorizer.transform([query]))
        qv = self.svd.transform(q)
        # cosine-like dot of normalized SVD embeddings
        qv_norm = np.linalg.norm(qv) + 1e-12
        return (self.vectors @ (qv.ravel() / qv_norm)).astype(np.float32)

    def search(self, query: str, mode: str = "hybrid_rerank", top_k: int = 5, candidate_k: int = 30) -> list[RetrievalHit]:
        if mode not in MODES:
            raise ValueError(f"unknown retrieval mode: {mode}; choose from {MODES}")
        bm = self.bm25.scores(query).astype(np.float32) if mode != "vector" else np.zeros(len(self.chunks), dtype=np.float32)
        vs = self._vector_scores(query).astype(np.float32) if mode != "bm25" else np.zeros(len(self.chunks), dtype=np.float32)
        n = len(self.chunks)
        if mode == "bm25":
            order = np.argsort(-bm)[:top_k]
            scores = bm[order]
        elif mode == "vector":
            order = np.argsort(-vs)[:top_k]
            scores = vs[order]
        else:
            # Reciprocal Rank Fusion. Ranks are 1-based over the full candidate pool.
            rank_bm = np.argsort(np.argsort(-bm)) + 1
            rank_vec = np.argsort(np.argsort(-vs)) + 1
            k = 60
            rrf = 1.0 / (k + rank_bm) + 1.0 / (k + rank_vec)
            if mode == "hybrid":
                order = np.argsort(-rrf)[:top_k]
                scores = rrf[order]
            else:
                cand = np.argsort(-rrf)[: max(candidate_k, top_k)]
                q_tokens = set(tokenize(query))
                bm_c = bm[cand] / (bm[cand].max() + 1e-9) if bm[cand].max() > 0 else np.zeros(len(cand))
                v_raw = vs[cand]
                v_lo, v_hi = float(v_raw.min()), float(v_raw.max())
                v_c = (v_raw - v_lo) / (v_hi - v_lo + 1e-9)
                heading = np.array([
                    (len(q_tokens & self._heading_tokens[i]) / max(len(q_tokens), 1)) if q_tokens else 0.0
                    for i in cand
                ], dtype=np.float32)
                rerank = 0.60 * bm_c + 0.30 * v_c + 0.10 * heading
                ord_c = np.lexsort((cand, -rerank))[:top_k]
                order = cand[ord_c]
                scores = rerank[ord_c]
                bm = bm.astype(np.float32); vs = vs.astype(np.float32)
                # Keep full feature signals for hit objects.
                return [
                    RetrievalHit(self.chunks[int(i)], float(scores[j]), float(bm[i]), float(vs[i]), {
                        "rrf": float(rrf[i]), "bm25_norm": float(bm_c[list(cand).index(i)]), "vector_norm": float(v_c[list(cand).index(i)]), "heading_overlap": float(heading[list(cand).index(i)])
                    }) for j, i in enumerate(order)
                ]
        return [RetrievalHit(self.chunks[int(i)], float(scores[j]), float(bm[i]), float(vs[i])) for j, i in enumerate(order)]

    def timings(self, query: str, mode: str = "hybrid_rerank", top_k: int = 5) -> tuple[list[RetrievalHit], float]:
        t0 = time.perf_counter()
        hits = self.search(query, mode=mode, top_k=top_k)
        return hits, (time.perf_counter() - t0) * 1000.0

