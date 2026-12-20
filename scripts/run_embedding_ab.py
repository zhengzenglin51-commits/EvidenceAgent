"""Real pretrained-embedding A/B on the locked holdout (2026-12-20, v0.5 experiment).

Compares BAAI/bge-small-zh-v1.5 (sentence-transformers, CPU) against the existing
TF-IDF->SVD vector mode and the current hybrid_rerank main retrieval result, on the
same 35 answerable holdout questions (same quote-derived gold chunks).

No retrieval parameters were tuned on holdout; model name, similarity and text
construction (Chunk.retrieval_text) are fixed. Exploratory addition: RRF(BM25, BGE).

Writes eval/reports/embedding_ab_holdout_v0.json.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402

from evidence_agent.corpus import load_chunks  # noqa: E402
from evidence_agent.evaluation import (  # noqa: E402
    gold_chunks_by_question,
    load_questions,
    ndcg_at_k,
    paired_bootstrap_ci,
)
from evidence_agent.retrieval import Retriever  # noqa: E402


def _mean(xs: list[float]) -> float:
    return round(sum(xs) / len(xs), 4) if xs else 0.0


def _summary(rows: list[dict]) -> dict:
    return {
        "n": len(rows),
        "hit_at_1": _mean([r["hit_at_1"] for r in rows]),
        "hit_at_5": _mean([r["hit_at_5"] for r in rows]),
        "recall_at_5": _mean([r["recall_at_5"] for r in rows]),
        "mrr_at_10": _mean([r["mrr_at_10"] for r in rows]),
        "ndcg_at_10": _mean([r["ndcg_at_10"] for r in rows]),
        "misses": sum(1 for r in rows if r["first_gold_rank"] is None),
    }


def _row(q: dict, ids: list[str], gold: set[str]) -> dict:
    first = next((i + 1 for i, cid in enumerate(ids) if cid in gold), None)
    return {
        "question_id": q["id"],
        "question_type": q.get("question_type"),
        "first_gold_rank": first,
        "hit_at_1": 1.0 if first == 1 else 0.0,
        "hit_at_5": 1.0 if first is not None and first <= 5 else 0.0,
        "recall_at_5": round(len(gold.intersection(ids[:5])) / len(gold), 4) if gold else 0.0,
        "mrr_at_10": round(1.0 / first, 4) if first is not None and first <= 10 else 0.0,
        "ndcg_at_10": round(ndcg_at_k(ids, gold, 10), 4),
        "top10": ids[:10],
        "gold_ids": sorted(gold),
    }


def _rrf(bm_rank: np.ndarray, emb_rank: np.ndarray, k: int = 60) -> np.ndarray:
    # ranks are 1-based over the full candidate pool, same formula as retrieval.py hybrid
    return (1.0 / (k + bm_rank) + 1.0 / (k + emb_rank)).astype(np.float32)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="BAAI/bge-small-zh-v1.5")
    ap.add_argument("--questions", default=str(ROOT / "eval" / "test_questions.v0.jsonl"))
    ap.add_argument("--baseline-report", default=str(ROOT / "eval" / "reports" / "retrieval_holdout_v0.json"))
    ap.add_argument("--out", default=str(ROOT / "eval" / "reports" / "embedding_ab_holdout_v0.json"))
    ap.add_argument("--batch-size", type=int, default=32)
    args = ap.parse_args()

    from sentence_transformers import SentenceTransformer

    qs = load_questions(Path(args.questions))
    ans = [q for q in qs if q.get("answerable")]
    chunks = load_chunks()
    gold_map = gold_chunks_by_question(qs, chunks)
    retriever = Retriever(chunks)

    t0 = time.perf_counter()
    model = SentenceTransformer(args.model, device="cpu")
    texts = [c.retrieval_text() for c in chunks]
    t1 = time.perf_counter()
    chunk_emb = model.encode(texts, batch_size=args.batch_size, normalize_embeddings=True, show_progress_bar=False)
    t2 = time.perf_counter()
    chunk_emb = np.asarray(chunk_emb, dtype=np.float32)
    qtexts = [q["question"] for q in ans]
    query_emb = np.asarray(model.encode(qtexts, batch_size=args.batch_size, normalize_embeddings=True, show_progress_bar=False), dtype=np.float32)
    t3 = time.perf_counter()
    sims = query_emb @ chunk_emb.T

    # per-question timing: median of 3 single-query encodes (warm, in-process) / in-process search
    embed_lat = []
    for q in ans:
        samples = []
        for _ in range(3):
            s0 = time.perf_counter()
            v = np.asarray(model.encode([q["question"]], normalize_embeddings=True, show_progress_bar=False), dtype=np.float32)
            _ = chunk_emb @ v[0]
            samples.append((time.perf_counter() - s0) * 1000.0)
        embed_lat.append(statistics.median(samples))

    emb_rows, rrf_rows = [], []
    for qi, q in enumerate(ans):
        gold = set(gold_map.get(q["id"], []))
        order = np.argsort(-sims[qi], kind="stable")[:10]
        ids = [chunks[int(i)].id for i in order]
        emb_rows.append(_row(q, ids, gold))
        bm = retriever.bm25.scores(q["question"]).astype(np.float32)
        rank_bm = np.argsort(np.argsort(-bm, kind="stable"), kind="stable") + 1
        rank_emb = np.argsort(np.argsort(-sims[qi], kind="stable"), kind="stable") + 1
        fused = _rrf(rank_bm, rank_emb)
        order2 = np.argsort(-fused, kind="stable")[:10]
        rrf_rows.append(_row(q, [chunks[int(i)].id for i in order2], gold))

    base = json.loads(Path(args.baseline_report).read_text(encoding="utf-8"))
    base_rows = {}
    for mode in ["bm25", "vector", "hybrid_rerank"]:
        base_rows[mode] = [r for r in base["per_question"] if r["mode"] == mode]

    def by_q(rows):
        return {r["question_id"]: r for r in rows}

    b_emb, b_hy = by_q(emb_rows), by_q(base_rows["hybrid_rerank"])
    b_vec = by_q(base_rows["vector"])
    b_rrf = by_q(rrf_rows)
    qids = [q["id"] for q in ans]

    paired = {
        "embedding_minus_vector_mrr10": paired_bootstrap_ci([b_emb[q]["mrr_at_10"] - b_vec[q]["mrr_at_10"] for q in qids]),
        "embedding_minus_hybrid_rerank_mrr10": paired_bootstrap_ci([b_emb[q]["mrr_at_10"] - b_hy[q]["mrr_at_10"] for q in qids]),
        "rrf_bm25_embedding_minus_hybrid_rerank_mrr10": paired_bootstrap_ci([b_rrf[q]["mrr_at_10"] - b_hy[q]["mrr_at_10"] for q in qids]),
    }

    summary = {
        "baseline_bm25": _summary(base_rows["bm25"]),
        "baseline_vector_tfidf_svd": _summary(base_rows["vector"]),
        "baseline_hybrid_rerank": _summary(base_rows["hybrid_rerank"]),
        "embedding_bge_small_zh": _summary(emb_rows),
        "rrf_bm25_embedding_bge": _summary(rrf_rows),
    }

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "experiment": "v0.5 real pretrained embedding A/B on locked holdout",
        "dataset": {"path": Path(args.questions).name, "n_total": len(qs), "n_answerable": len(ans)},
        "embedding_model": {
            "name": args.model, "device": "cpu", "dim": int(chunk_emb.shape[1]),
            "max_seq_length": int(model.max_seq_length), "normalize_embeddings": True,
            "similarity": "cosine (dot of L2-normalized embeddings)",
            "text": "Chunk.retrieval_text() = doc_title + heading path + chunk text (same as TF-IDF)",
            "query_prompt": "none (model prompts.query is empty for bge-small-zh-v1.5)",
        },
        "timing_seconds": {"model_load": round(t1 - t0, 2), "chunk_encode_468": round(t2 - t1, 2),
                           "query_encode_35": round(t3 - t2, 2)},
        "latency_ms": {"embedding_query_median_of_3_per_q": round(statistics.median(embed_lat), 1),
                       "embedding_query_p95": round(sorted(embed_lat)[max(0, math.ceil(0.95 * len(embed_lat)) - 1)], 1),
                       "baseline_hybrid_rerank_p50_p95_from_report": [base["metrics"]["hybrid_rerank"]["summary"]["latency_p50_ms"], base["metrics"]["hybrid_rerank"]["summary"]["latency_p95_ms"]]},
        "summary": summary,
        "paired_bootstrap_vs_mrr10": paired,
        "per_question": {"embedding_bge_small_zh": emb_rows, "rrf_bm25_embedding_bge": rrf_rows},
        "caveats": [
            "Holdout was NOT used for tuning: model name and method fixed before running; same 35 answerable questions/gold ids as retrieval_holdout_v0.json.",
            "BGE is a pretrained Chinese embedding model downloaded from Hugging Face; CPU encoding; 512 max sequence length may truncate long chunks.",
            "RRF(BM25, BGE) is an exploratory same-set combination, not tuned; no feature rerank was applied on top.",
            "Per-question latency: median of 3 single-query encodes + dot product; baseline hybrid_rerank numbers are from the stored v0 report. Single-machine, in-process, warm model.",
            "LLM/answer metrics are not evaluated here; this is retrieval only.",
        ],
    }
    out = Path(args.out)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    print(json.dumps(paired, ensure_ascii=False))
    print(json.dumps(report["timing_seconds"], ensure_ascii=False), report["latency_ms"])
    print("saved", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
