"""Cross-encoder rerank A/B on the locked holdout (2026-12-20, v0.6 experiment).

Reduced protocol that actually finished in this round (CPU budget): rerank the
FROZEN top-10 candidate list from v0.5 exploratory RRF(BM25, BGE-small-zh) with
BAAI/bge-reranker-base (sentence-transformers CrossEncoder, CPU), then evaluate
the reordered top-10 with the same gold/mapping as v0 reports.

An earlier top-30 x two-pool run (2100 pairs) was started at ~17:31 and killed at
17:42 after >11 minutes on CPU without producing metrics; that attempt is NOT a
result. No candidate, weight or prompt was tuned on holdout. Retrieval-only.
Writes eval/reports/cross_encoder_ab_holdout_v0.json.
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
from run_embedding_ab import _row, _summary  # noqa: E402


def _p95(xs: list[float]) -> float:
    if not xs:
        return 0.0
    ys = sorted(xs)
    return round(ys[max(0, math.ceil(0.95 * len(ys)) - 1)], 1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", default=str(ROOT / "eval" / "test_questions.v0.jsonl"))
    ap.add_argument("--embedding-report", default=str(ROOT / "eval" / "reports" / "embedding_ab_holdout_v0.json"))
    ap.add_argument("--baseline-report", default=str(ROOT / "eval" / "reports" / "retrieval_holdout_v0.json"))
    ap.add_argument("--out", default=str(ROOT / "eval" / "reports" / "cross_encoder_ab_holdout_v0.json"))
    ap.add_argument("--reranker", default="BAAI/bge-reranker-base")
    ap.add_argument("--batch-size", type=int, default=16)
    args = ap.parse_args()

    from sentence_transformers import CrossEncoder

    qs = load_questions(Path(args.questions))
    ans = [q for q in qs if q.get("answerable")]
    chunks = load_chunks()
    by_id = {c.id: c for c in chunks}
    gold_map = gold_chunks_by_question(qs, chunks)

    emb_rep = json.loads(Path(args.embedding_report).read_text(encoding="utf-8"))
    rrf_before = {r["question_id"]: r for r in emb_rep["per_question"]["rrf_bm25_embedding_bge"]}
    base_rep = json.loads(Path(args.baseline_report).read_text(encoding="utf-8"))
    base = {r["question_id"]: r for r in base_rep["per_question"] if r["mode"] == "hybrid_rerank"}

    t0 = time.perf_counter()
    ce = CrossEncoder(args.reranker, device="cpu", max_length=512)
    t1 = time.perf_counter()
    rows = []
    lat = []
    for q in ans:
        qid = q["id"]
        pool = rrf_before[qid]["top10"]
        assert len(pool) == 10 and len(set(pool)) == 10, (qid, len(pool))
        pairs = [[q["question"], by_id[cid].retrieval_text()] for cid in pool]
        s0 = time.perf_counter()
        scores = ce.predict(pairs, batch_size=args.batch_size, show_progress_bar=False)
        lat.append((time.perf_counter() - s0) * 1000.0)
        order = sorted(range(len(pool)), key=lambda i: (-float(scores[i]), i))
        ranked = [pool[i] for i in order]
        r = _row(q, ranked, set(gold_map.get(qid, [])))
        r["ce_top10_scores"] = [round(float(scores[i]), 4) for i in order]
        rows.append(r)
    t2 = time.perf_counter()

    summary = {
        "baseline_hybrid_rerank": _summary([base[q["id"]] for q in ans]),
        "rrf_bm25_bge_top10_before_ce (v0.5)": _summary([rrf_before[q["id"]] for q in ans]),
        "cross_encoder_rerank_rrf_top10": _summary(rows),
    }
    paired = {
        "ce_minus_hybrid_rerank_mrr10": paired_bootstrap_ci([r["mrr_at_10"] - base[r["question_id"]]["mrr_at_10"] for r in rows]),
        "ce_minus_rrf_before_mrr10": paired_bootstrap_ci([r["mrr_at_10"] - rrf_before[r["question_id"]]["mrr_at_10"] for r in rows]),
    }

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "experiment": "v0.6 cross-encoder rerank A/B on locked holdout (reduced top-10 pool)",
        "dataset": {"path": Path(args.questions).name, "n_total": len(qs), "n_answerable": len(ans)},
        "models": {"reranker": args.reranker, "device": "cpu", "reranker_max_length": 512,
                   "candidate_pool": "v0.5 RRF(BM25, BGE-small-zh) top-10 (frozen, from embedding_ab_holdout_v0.json)",
                   "candidate_pool_size": 10},
        "protocol": "CE scores = CrossEncoder.predict([question, chunk.retrieval_text()]); sort the frozen top-10 pool; evaluate reordered top-10. No tuning on holdout.",
        "timing_seconds": {"ce_load": round(t1 - t0, 2), "ce_predict_all_35x10": round(t2 - t1, 2)},
        "ce_per_query_latency_ms": {"median": round(statistics.median(lat), 1), "p95": _p95(lat), "min": round(min(lat), 1), "max": round(max(lat), 1)},
        "summary": summary,
        "paired_bootstrap_vs_mrr10": paired,
        "rows": rows,
        "attempt_note": "An earlier top-30 x two-pool run (2100 pairs) was started ~17:31 and killed ~17:42 after >11 min CPU without metrics. This reduced top-10 single-pool run is the only reported CE result; no numbers from the killed attempt exist.",
        "caveats": [
            "Reduced scope: cross-encoder only rearranges the frozen RRF(BM25,BGE) top-10. It cannot recover candidates outside that top-10; top-30 rerank is untested.",
            "Pool and protocol are post-hoc exploratory on the same locked 35-question holdout; no tuning was done. Retrieval-only; no answer-level eval.",
            "bge-reranker-base is a pretrained cross-encoder (Hugging Face, CPU, fp32); max_length 512 truncates long chunks. Pairwise scoring CPU latency is large.",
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
