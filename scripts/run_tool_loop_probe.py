"""Oracle ceiling probe for the v0.4 bounded tool loop (offline, no LLM).

For the hybrid_rerank holdout top-5 misses we hand-write a rewrite query AFTER
looking at the miss and its reference answer, then run one more search_docs.
This is NOT a method result: it only checks whether a second retrieval round
*could* surface the gold chunk if the rewrite were ideal.

Writes eval/reports/tool_loop_oracle_probe_v0.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from evidence_agent.corpus import load_chunks  # noqa: E402
from evidence_agent.evaluation import gold_chunks_by_question, load_questions  # noqa: E402
from evidence_agent.retrieval import Retriever  # noqa: E402


# Hand-written ORACLE rewrites (written after seeing the miss + reference answer).
# They are diagnostic only, never a measured tool-loop result and not for tuning.
ORACLE_REWRITES = {
    "h007": "check_same_thread=False 不同线程 同一个 SQLite 数据库",
    "h017": "路径操作 弃用 deprecated 参数 API 文档",
    "h023": "路径参数 可选 None 默认值 Path 必需",
}


def first_gold_rank(hits, gold_ids: set[str]) -> int | None:
    for i, h in enumerate(hits):
        if h.chunk.id in gold_ids:
            return i + 1
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", default=str(ROOT / "eval" / "test_questions.v0.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "eval" / "reports" / "tool_loop_oracle_probe_v0.json"))
    args = ap.parse_args()

    questions = load_questions(Path(args.questions))
    chunks = load_chunks()
    retriever = Retriever(chunks)
    gold = gold_chunks_by_question(questions, chunks)

    baseline_misses = []
    baseline_ranks: dict[str, int | None] = {}
    for q in questions:
        if not q.get("answerable"):
            continue
        gold_ids = set(gold.get(q["id"], []))
        hits = retriever.search(q["question"], mode="hybrid_rerank", top_k=10)
        rank = first_gold_rank(hits, gold_ids)
        baseline_ranks[q["id"]] = rank
        if rank is None or rank > 5:
            baseline_misses.append(q)

    rows = []
    for q in baseline_misses:
        qid = q["id"]
        rewrite = ORACLE_REWRITES.get(qid)
        if not rewrite:
            print(f"no oracle rewrite for {qid}; leaving it unrecovered", file=sys.stderr)
            continue
        gold_ids = set(gold.get(qid, []))
        hits = retriever.search(rewrite, mode="hybrid_rerank", top_k=5)
        rank = first_gold_rank(hits, gold_ids)
        rows.append({
            "question_id": qid,
            "question": q["question"],
            "oracle_rewrite": rewrite,
            "baseline_first_gold_rank_top10": baseline_ranks[qid],
            "rewrite_first_gold_rank_top5": rank,
            "rewrite_hit_at_5": bool(rank is not None and rank <= 5),
            "gold_ids": sorted(gold_ids),
            "rewrite_top5": [h.chunk.id for h in hits],
            "rewrite_top5_headings": [h.chunk.heading_path[-1] for h in hits],
        })

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "probe": "oracle query-rewrite ceiling probe for the v0.4 bounded tool loop",
        "retrieval_mode": "hybrid_rerank",
        "dataset": str(Path(args.questions).name),
        "n_answerable": sum(1 for q in questions if q.get("answerable")),
        "n_baseline_top5_misses": len(baseline_misses),
        "baseline_miss_ids": [q["id"] for q in baseline_misses],
        "n_oracle_rewrite_hit_at_5": sum(1 for r in rows if r["rewrite_hit_at_5"]),
        "rows": rows,
        "caveats": [
            "NOT a benchmark result: the rewrites were hand-written after reading the miss and the reference answer.",
            "No LLM was called in this round; this only shows a second search_docs round could recover the gold chunk if the rewrite were ideal.",
            "This probe was not used to tune the retriever or the tool-loop prompt; holdout answer metrics are unchanged and unmeasured for the loop.",
        ],
    }
    out = Path(args.out)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ["n_baseline_top5_misses", "baseline_miss_ids", "n_oracle_rewrite_hit_at_5"]}, ensure_ascii=False))
    for r in rows:
        print(r["question_id"], "baseline_rank=", r["baseline_first_gold_rank_top10"],
              "rewrite_rank=", r["rewrite_first_gold_rank_top5"], r["oracle_rewrite"])
    print("saved", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
