"""Cross-encoder top-30 on the CURRENT hybrid_rerank candidate pool (2026-12-20, v0.8 experiment).

Completes the second top-30 pool that was never run (v0.6 top-10 single pool and v0.7
RRF top-30 single pool were negative). Pool: retriever.search(q, "hybrid_rerank", top_k=30)
= the 30 candidates the existing feature reranker sees (top-30 hybrid RRF candidates,
ordered by feature rerank). CE score them and take CE top-10.

No tuning; same 35 locked holdout questions / quote-derived gold; retrieval-only.
Writes eval/reports/cross_encoder_hybridpool_top30_ab_holdout_v0.json.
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

from evidence_agent.corpus import load_chunks  # noqa: E402
from evidence_agent.evaluation import gold_chunks_by_question, load_questions, paired_bootstrap_ci  # noqa: E402
from evidence_agent.retrieval import Retriever  # noqa: E402
from run_embedding_ab import _row, _summary  # noqa: E402


def _p95(xs):
    if not xs:
        return 0.0
    ys = sorted(xs)
    return round(ys[max(0, math.ceil(0.95 * len(ys)) - 1)], 1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", default=str(ROOT / "eval" / "test_questions.v0.jsonl"))
    ap.add_argument("--baseline-report", default=str(ROOT / "eval" / "reports" / "retrieval_holdout_v0.json"))
    ap.add_argument("--out", default=str(ROOT / "eval" / "reports" / "cross_encoder_hybridpool_top30_ab_holdout_v0.json"))
    ap.add_argument("--reranker", default="BAAI/bge-reranker-base")
    ap.add_argument("--pool-size", type=int, default=30)
    ap.add_argument("--batch-size", type=int, default=32)
    args = ap.parse_args()

    from sentence_transformers import CrossEncoder

    qs = load_questions(Path(args.questions))
    ans = [q for q in qs if q.get("answerable")]
    chunks = load_chunks()
    by_id = {c.id: c for c in chunks}
    gold_map = gold_chunks_by_question(qs, chunks)
    retriever = Retriever(chunks)

    t0 = time.perf_counter()
    pools = []
    for q in ans:
        hits = retriever.search(q["question"], mode="hybrid_rerank", top_k=args.pool_size)
        pools.append([h.chunk.id for h in hits])
        assert len(hits) == args.pool_size
    t1 = time.perf_counter()

    ce = CrossEncoder(args.reranker, device="cpu", max_length=512)
    t2 = time.perf_counter()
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
    t3 = time.perf_counter()

    base_rep = json.loads(Path(args.baseline_report).read_text(encoding="utf-8"))
    base = {r["question_id"]: r for r in base_rep["per_question"] if r["mode"] == "hybrid_rerank"}
    qids = [q["id"] for q in ans]
    summary = {
        "baseline_feature_hybrid_rerank (same pool)": _summary([base[q] for q in qids]),
        "cross_encoder_rerank_hybrid_top30": _summary(rows),
    }
    paired = {
        "ce_hybridpool_top30_minus_baseline_mrr10": paired_bootstrap_ci([r["mrr_at_10"] - base[r["question_id"]]["mrr_at_10"] for r in rows]),
    }
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "experiment": "v0.8 cross-encoder top-30 on the current hybrid_rerank candidate pool",
        "dataset": {"path": Path(args.questions).name, "n_total": len(qs), "n_answerable": len(ans)},
        "models": {"reranker": args.reranker, "device": "cpu", "reranker_max_length": 512,
                   "candidate_pool_size": args.pool_size, "batch_size": args.batch_size},
        "protocol": "Pool = retriever.search(question, mode=hybrid_rerank, top_k=30). CrossEncoder.predict([question, chunk.retrieval_text()]) on all 30; sort by CE score; evaluate CE top-10. No tuning.",
        "timing_seconds": {"pools_build": round(t1 - t0, 2), "ce_load": round(t2 - t1, 2), "ce_predict_35x30": round(t3 - t2, 2)},
        "ce_per_query_latency_ms": {"median": round(statistics.median(lat), 1), "p95": _p95(lat), "min": round(min(lat), 1), "max": round(max(lat), 1)},
        "summary": summary,
        "paired_bootstrap_vs_mrr10": paired,
        "rows": rows,
        "caveats": [
            "Pool is the same 30 candidates the existing hybrid_rerank feature reranker sees; only the reranker is replaced by CE.",
            "Same 35 locked holdout questions/gold ids; protocol fixed before running; no tuning; retrieval-only.",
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
