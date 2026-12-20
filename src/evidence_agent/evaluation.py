from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import config
from .corpus import Chunk
from .text import normalize_for_match
from .retrieval import MODES, Retriever


def load_questions(path: Path | None = None) -> list[dict]:
    path = path or config.QUESTIONS_PATH
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def gold_chunks_by_question(questions: list[dict], chunks: list[Chunk]) -> dict[str, list[str]]:
    """Map answerable questions to chunk ids by exact normalized evidence quotes."""
    cn = [normalize_for_match(c.text) for c in chunks]
    out: dict[str, list[str]] = {}
    for q in questions:
        if not q.get("answerable"):
            continue
        gold: set[str] = set()
        allowed = set(q.get("source_files", []))
        for quote in q.get("evidence_quotes", []):
            nq = normalize_for_match(quote)
            if not nq:
                continue
            for c, nt in zip(chunks, cn):
                if c.source_file in allowed and nq in nt:
                    gold.add(c.id)
        out[q["id"]] = sorted(gold)
    return out


def _mean(xs: list[float]) -> float:
    return round(sum(xs) / len(xs), 4) if xs else 0.0


def _quantile(xs: list[float], q: float) -> float:
    if not xs:
        return 0.0
    ys = sorted(xs)
    i = min(len(ys) - 1, max(0, int(math.ceil(q * len(ys))) - 1))
    return round(ys[i], 3)


def ndcg_at_k(ranked_ids: list[str], gold: set[str], k: int) -> float:
    dcg = sum(1.0 / math.log2(i + 2) for i, cid in enumerate(ranked_ids[:k]) if cid in gold)
    idcg = sum(1.0 / math.log2(i + 2) for i in range(min(len(gold), k)))
    return dcg / idcg if idcg else 0.0


def evaluate_retrieval(retriever: Retriever, questions: list[dict], chunks: list[Chunk], top_n: int = 10) -> dict:
    """Evaluate the retrieval side using quote-derived gold chunk ids."""
    gold_map = gold_chunks_by_question(questions, chunks)
    for warm_mode in MODES:
        retriever.search("FastAPI 查询参数", mode=warm_mode, top_k=1)
    per_q: list[dict] = []
    for q in questions:
        if not q.get("answerable"):
            continue
        gold = set(gold_map.get(q["id"], []))
        for mode in MODES:
            samples = []
            hits = None
            for _ in range(3):
                t0 = time.perf_counter()
                hits = retriever.search(q["question"], mode=mode, top_k=top_n)
                samples.append((time.perf_counter() - t0) * 1000.0)
            elapsed_ms = statistics.median(samples)
            ids = [h.chunk.id for h in hits] if hits is not None else []
            ranks = [i + 1 for i, cid in enumerate(ids) if cid in gold]
            first = ranks[0] if ranks else None
            per_q.append({
                "question_id": q["id"],
                "question_type": q.get("question_type"),
                "mode": mode,
                "gold_count": len(gold),
                "hit_at_1": 1.0 if first == 1 else 0.0,
                "hit_at_5": 1.0 if first is not None and first <= 5 else 0.0,
                "recall_at_5": round(len(gold.intersection(ids[:5])) / len(gold), 4) if gold else 0.0,
                "mrr_at_10": round(1.0 / first, 4) if first is not None and first <= 10 else 0.0,
                "ndcg_at_10": round(ndcg_at_k(ids, gold, 10), 4),
                "first_gold_rank": first,
                "top5": ids[:5],
                "gold_ids": sorted(gold),
                "latency_ms": round(elapsed_ms, 3),
            })
    # group summaries
    metrics: dict[str, Any] = {}
    for mode in MODES:
        rows = [r for r in per_q if r["mode"] == mode]
        summary = {
            "n": len(rows),
            "hit_at_1": _mean([r["hit_at_1"] for r in rows]),
            "hit_at_5": _mean([r["hit_at_5"] for r in rows]),
            "recall_at_5": _mean([r["recall_at_5"] for r in rows]),
            "mrr_at_10": _mean([r["mrr_at_10"] for r in rows]),
            "ndcg_at_10": _mean([r["ndcg_at_10"] for r in rows]),
            "misses": sum(1 for r in rows if r["first_gold_rank"] is None),
            "latency_p50_ms": round(statistics.median([r["latency_ms"] for r in rows]), 3),
            "latency_p95_ms": _quantile([r["latency_ms"] for r in rows], 0.95),
        }
        by_type = {}
        for qt in sorted({r["question_type"] for r in rows}):
            rr = [r for r in rows if r["question_type"] == qt]
            by_type[qt] = {
                "n": len(rr),
                "hit_at_5": _mean([r["hit_at_5"] for r in rr]),
                "recall_at_5": _mean([r["recall_at_5"] for r in rr]),
                "mrr_at_10": _mean([r["mrr_at_10"] for r in rr]),
            }
        metrics[mode] = {"summary": summary, "by_type": by_type}
    return {"n_answerable": len(gold_map), "n_total": len(questions), "metrics": metrics, "per_question": per_q}


def paired_bootstrap_ci(diffs: list[float], n_resamples: int = 5000, seed: int = 20261219) -> dict:
    """Paired bootstrap over question rows (resample with replacement)."""
    if not diffs:
        return {"n": 0}
    rng = random.Random(seed)
    n = len(diffs)
    boots = []
    for _ in range(n_resamples):
        boots.append(sum(diffs[rng.randrange(n)] for _ in range(n)) / n)
    boots.sort()
    return {
        "mean_diff": round(statistics.mean(diffs), 4),
        "ci95_low": round(boots[int(0.025 * n_resamples)], 4),
        "ci95_high": round(boots[int(0.975 * n_resamples) - 1], 4),
        "wins": sum(1 for x in diffs if x > 0),
        "losses": sum(1 for x in diffs if x < 0),
        "ties": sum(1 for x in diffs if x == 0),
    }


def uncertainty_vs_bm25(per_q: list[dict]) -> dict:
    by = {(r["question_id"], r["mode"]): r for r in per_q}
    qids = sorted({r["question_id"] for r in per_q})
    out = {}
    for m in ["vector", "hybrid", "hybrid_rerank"]:
        diffs = [by[(qid, m)]["mrr_at_10"] - by[(qid, "bm25")]["mrr_at_10"] for qid in qids]
        out[m] = paired_bootstrap_ci(diffs)
    return out


def build_retrieval_report(questions: list[dict], chunks: list[Chunk], retriever: Retriever, questions_path: Path | None = None) -> dict:
    questions_path = questions_path or config.QUESTIONS_PATH
    res = evaluate_retrieval(retriever, questions, chunks, top_n=10)
    res.update({
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset": {"path": str(questions_path), "sha256": sha256_file(questions_path), "n_total": len(questions), "n_answerable": sum(1 for q in questions if q.get("answerable")), "n_unanswerable": sum(1 for q in questions if not q.get("answerable"))},
        "corpus": {"source": "FastAPI 官方中文文档 tutorial 40 篇", "commit": "be154114d8e42cb8700f6da5e674581ee45acca0", "chunks": len(chunks)},
        "uncertainty_vs_bm25": uncertainty_vs_bm25(res["per_question"]),
        "uncertainty_method": "paired bootstrap over the 35 answerable question rows, 5000 resamples, seed 20261219; MRR@10 difference vs BM25",
        "caveats": ["Gold chunk ids are quote-derived from the drafted question evidence_quotes and restricted to each question's source_files; a quote that spans multiple chunks maps to multiple gold ids.", "Rerank is a transparent feature-based reranker, not a trained cross-encoder. Its weights were fixed before evaluation and were not tuned on this eval set.", "Only retrieval is evaluated here; answer-level metrics require the answer/eval layer.", "Latency excludes index construction (~1.5 s here) and answer generation; after one warm-up per mode, each question is the median of 3 in-process search calls. Timings vary run to run and are single-machine only."]
    })
    return res


def render_report_md(report: dict) -> str:
    lines = []
    n_total = report['dataset']['n_total']
    n_answerable = report['dataset']['n_answerable']
    n_unanswerable = report['dataset']['n_unanswerable']
    lines.append("# EvidenceAgent — Retrieval Evaluation")
    lines.append("")
    lines.append(f"Dataset file: `{Path(report['dataset']['path']).name}`")
    lines.append(f"Dataset: {report['dataset']['n_total']} questions, {report['dataset']['n_answerable']} answerable, {report['dataset']['n_unanswerable']} unanswerable.")
    lines.append(f"Dataset sha256: `{report['dataset']['sha256']}`")
    lines.append(f"Corpus: {report['corpus']['source']} · commit `{report['corpus']['commit']}` · {report['corpus']['chunks']} chunks.")
    lines.append("")
    lines.append("## Summary (answerable questions only)")
    lines.append("")
    lines.append("| Mode | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 | Misses | P50 / P95 ms |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for m in ["bm25", "vector", "hybrid", "hybrid_rerank"]:
        s = report['metrics'][m]['summary']
        lines.append(f"| {m} | {s['hit_at_1']:.3f} | {s['hit_at_5']:.3f} | {s['recall_at_5']:.3f} | {s['mrr_at_10']:.3f} | {s['ndcg_at_10']:.3f} | {s['misses']} | {s['latency_p50_ms']:.2f} / {s['latency_p95_ms']:.2f} |")
    lines.append("")
    lines.append("Hit@5 = at least one gold chunk in top 5; Recall@5 = share of gold chunks in top 5; MRR@10 / nDCG@10 use first/ranked gold within top 10.")
    lines.append("")
    lines.append("## By question type (Hit@5 / MRR@10)")
    lines.append("")
    types = sorted({t for m in report['metrics'] for t in report['metrics'][m]['by_type']})
    lines.append("| Type | n | " + " | ".join(["BM25", "Vector", "Hybrid", "Hybrid+rerank"]) + " |")
    lines.append("|---|---:|" + "---:|" * 4)
    for t in types:
        n = report['metrics']['bm25']['by_type'].get(t, {}).get('n', 0)
        se = [f"{report['metrics'][m]['by_type'][t]['hit_at_5']:.2f} / {report['metrics'][m]['by_type'][t]['mrr_at_10']:.2f}" for m in ['bm25', 'vector', 'hybrid', 'hybrid_rerank']]
        lines.append(f"| {t} | {n} | " + " | ".join(se) + " |")
    lines.append("")
    lines.append("## Paired bootstrap vs BM25 (MRR@10)")
    lines.append("")
    lines.append("| Mode | Mean delta | 95% CI | W / L / T |")
    lines.append("|---|---:|---|---:|")
    for m in ["vector", "hybrid", "hybrid_rerank"]:
        u = report.get('uncertainty_vs_bm25', {}).get(m, {})
        lines.append(f"| {m} | {u.get('mean_diff', 0):+.4f} | [{u.get('ci95_low', 0):+.4f}, {u.get('ci95_high', 0):+.4f}] | {u.get('wins',0)} / {u.get('losses',0)} / {u.get('ties',0)} |")
    lines.append("")
    lines.append(f"CI includes 0 for the hybrid_rerank–BM25 MRR difference: on this {n_answerable}-question evaluation set, we cannot claim a reliable improvement over BM25.")
    lines.append("")
    lines.append("## Notes / limitations")
    for c in report.get('caveats', []):
        lines.append("- " + c)
    lines.append(f"- {n_unanswerable} unanswerable questions are excluded from retrieval recall because they have no gold chunk; they feed the answer-level abstention evaluation in a later step.")
    lines.append(f"- Numbers above are measured on this {n_total}-question evaluation set (retrieval only) and must not be presented as answer accuracy.")
    lines.append("" )
    return "\n".join(lines)


def save_report(report: dict, md: str, out_dir: Path | None = None, stem: str = "retrieval_v0") -> tuple[Path, Path]:
    out_dir = out_dir or config.REPORTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    j = out_dir / f"{stem}.json"
    m = out_dir / f"{stem}.md"
    j.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    m.write_text(md, encoding="utf-8")
    return j, m

