"""Cross-encoder top-30 single-pool retry on the locked holdout (2026-12-20, v0.7 experiment).

After the top-10 single-pool run in v0.6 (CE hurt: MRR .789), retry with the
larger frozen top-30 pool from RRF(BM25, BAAI/bge-small-zh-v1.5). Only ONE pool:
the two-pool top-30 attempt was killed at ~17:42 after >11 min CPU (no numbers).
Protocol fixed before running; no tuning on holdout; retrieval-only.
Writes eval/reports/cross_encoder_top30_ab_holdout_v0.json.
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
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402

from evidence_agent.corpus import load_chunks  # noqa: E402
from evidence_agent.evaluation import gold_chunks_by_question, load_questions, paired_bootstrap_ci  # noqa: E402
from evidence_agent.retrieval import Retriever  # noqa: E402
from run_embedding_ab import _rrf, _row, _summary  # noqa: E402


def _p95(xs):
    if not xs:
        return 0.0
    ys = sorted(xs)
    return round(ys[max(0, math.ceil(0.95 * len(ys)) - 1)], 1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", default=str(ROOT / "eval" / "test_questions.v0.jsonl"))
    ap.add_argument("--baseline-report", default=str(ROOT / "eval" / "reports" / "retrieval_holdout_v0.json"))
    ap.add_argument("--embedding-report", default=str(ROOT / "eval" / "reports" / "embedding_ab_holdout_v0.json"))
    ap.add_argument("--out", default=str(ROOT / "eval" / "reports" / "cross_encoder_top30_ab_holdout_v0.json"))
    ap.add_argument("--reranker", default="BAAI/bge-reranker-base")
    ap.add_argument("--embed-model", default="BAAI/bge-small-zh-v1.5")
    ap.add_argument("--pool-size", type=int, default=30)
    ap.add_argument("--batch-size", type=int, default=32)
    args = ap.parse_args()

    from sentence_transformers import CrossEncoder, SentenceTransformer

    qs = load_questions(Path(args.questions))
    ans = [q for q in qs if q.get("answerable")]
    chunks = load_chunks()
    by_id = {c.id: c for c in chunks}
    gold_map = gold_chunks_by_question(qs, chunks)
    retriever = Retriever(chunks)

    t0 = time.perf_counter()
    st = SentenceTransformer(args.embed_model, device="cpu")
    chunk_emb = np.asarray(st.encode([c.retrieval_text() for c in chunks], batch_size=args.batch_size, normalize_embeddings=True, show_progress_bar=False), dtype=np.float32)
    query_emb = np.asarray(st.encode([q["question"] for q in ans], batch_size=args.batch_size, normalize_embeddings=True, show_progress_bar=False), dtype=np.float32)
    sims = query_emb @ chunk_emb.T
    del st, chunk_emb, query_emb
    t1 = time.perf_counter()

    pools = []
    for qi, q in enumerate(ans):
        bm = retriever.bm25.scores(q["question"]).astype(np.float32)
        rank_bm = np.argsort(np.argsort(-bm, kind="stable"), kind="stable") + 1
        rank_emb = np.argsort(np.argsort(-sims[qi], kind="stable"), kind="stable") + 1
        fused = _rrf(rank_bm, rank_emb)
        pools.append([chunks[int(i)].id for i in np.argsort(-fused, kind="stable")[:args.pool_size]])
    t2 = time.perf_counter()

    ce = CrossEncoder(args.reranker, device="cpu", max_length=512)
    t3 = time.perf_counter()
    rows = []
    lat = []
    for qi, q in enumerate(ans):
        qid = q["id"]
        pool = pools[qi]
        assert len(pool) == args.pool_size and len(set(pool)) == args.pool_size
        pairs = [[q["question"], by_id[cid].retrieval_text()] for cid in pool]
        s0 = time.perf_counter()
        scores = ce.predict(pairs, batch_size=args.batch_size, show_progress_bar=False)
        lat.append((time.perf_counter() - s0) * 1000.0)
        order = sorted(range(len(pool)), key=lambda i: (-float(scores[i]), i))
        ranked = [pool[i] for i in order][:10]
        r = _row(q, ranked, set(gold_map.get(qid, [])))
        r["ce_top10_scores"] = [round(float(scores[i]), 4) for i in order[:10]]
        rows.append(r)
    t4 = time.perf_counter()

    base_rep = json.loads(Path(args.baseline_report).read_text(encoding="utf-8"))
    base = {r["question_id"]: r for r in base_rep["per_question"] if r["mode"] == "hybrid_rerank"}
    emb_rep = json.loads(Path(args.embedding_report).read_text(encoding="utf-8"))
    rrf_before = {r["question_id"]: r for r in emb_rep["per_question"]["rrf_bm25_embedding_bge"]}
    qids = [q["id"] for q in ans]

    summary = {
        "baseline_hybrid_rerank": _summary([base[q] for q in qids]),
        "rrf_bm25_bge_top10_before (v0.5)": _summary([rrf_before[q] for q in qids]),
        "cross_encoder_rerank_rrf_top30": _summary(rows),
    }
    paired = {
        "ce_top30_minus_hybrid_rerank_mrr10": paired_bootstrap_ci([r["mrr_at_10"] - base[r["question_id"]]["mrr_at_10"] for r in rows]),
        "ce_top30_minus_rrf_before_mrr10": paired_bootstrap_ci([r["mrr_at_10"] - rrf_before[r["question_id"]]["mrr_at_10"] for r in rows]),
    }

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "experiment": "v0.7 cross-encoder top-30 single-pool retry on locked holdout",
        "dataset": {"path": Path(args.questions).name, "n_total": len(qs), "n_answerable": len(ans)},
        "models": {"reranker": args.reranker, "embedding_pool": args.embed_model, "device": "cpu",
                   "reranker_max_length": 512, "candidate_pool_size": args.pool_size, "batch_size": args.batch_size},
        "protocol": "Rebuild v0.5 RRF(BM25, BGE-small-zh) scores, take frozen top-30, CrossEncoder.predict([question, chunk.retrieval_text()]), sort by CE score, evaluate top-10. No tuning on holdout.",
        "timing_seconds": {"embedding_pool_rebuild": round(t1 - t0, 2), "rrf_rank_and_pools": round(t2 - t1, 2),
                           "ce_load": round(t3 - t2, 2), "ce_predict_35x30": round(t4 - t3, 2)},
        "ce_per_query_latency_ms": {"median": round(statistics.median(lat), 1), "p95": _p95(lat), "min": round(min(lat), 1), "max": round(max(lat), 1)},
        "summary": summary,
        "paired_bootstrap_vs_mrr10": paired,
        "rows": rows,
        "caveats": [
            "ONE pool only (RRF(BM25,BGE) top-30). The hybrid_rerank top-30 pool was NOT retried; the earlier two-pool top-30 attempt was killed at ~17:42 after >11 min CPU and produced no numbers.",
            "Same 35 locked holdout questions/gold ids; protocol fixed before running; no tuning. Retrieval-only; no answer-level eval.",
            "bge-reranker-base is a pretrained cross-encoder (Hugging Face, CPU, fp32); max_length 512 truncates long chunks.",
            "Paired bootstrap CIs over 35 questions (5000 resamples); n is small.",
        ],
    }
    out = Path(args.out)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    print(json.dumps(paired, ensure_ascii=False))
    print(json.dumps(report["timing_seconds"], ensure_ascii=False), json.dumps(report["ce_per_query_latency_ms"], ensure_ascii=False))
    print("saved", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
