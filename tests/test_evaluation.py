from __future__ import annotations

from evidence_agent.corpus import load_chunks
from evidence_agent.evaluation import gold_chunks_by_question, load_questions, ndcg_at_k


def test_questions_shape():
    qs = load_questions()
    assert len(qs) == 50
    assert sum(q["answerable"] for q in qs) == 35
    assert sum(not q["answerable"] for q in qs) == 15
    assert all(q["question"] and q["question_type"] for q in qs)


def test_quote_gold_mapping():
    qs = load_questions()
    chunks = load_chunks()
    gm = gold_chunks_by_question(qs, chunks)
    assert len(gm) == 35
    assert all(v for v in gm.values())


def test_ndcg_perfect():
    assert ndcg_at_k(["a", "b"], {"a", "b"}, 10) == 1.0


def test_render_report_md_uses_dataset_counts():
    import json
    from pathlib import Path
    from evidence_agent.evaluation import render_report_md

    report = json.loads(Path("eval/reports/retrieval_holdout_b_v0.json").read_text(encoding="utf-8"))
    md = render_report_md(report)
    assert "15 questions, 15 answerable, 0 unanswerable" in md
    assert "15-question evaluation set" in md
    assert "50-question" not in md and "35-question" not in md
