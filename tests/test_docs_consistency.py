from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "eval" / "reports"
README = (ROOT / "README.md").read_text(encoding="utf-8")


def _report(name: str) -> dict:
    return json.loads((REPORTS / name).read_text(encoding="utf-8"))


def test_readme_default_holdout_numbers_match_report():
    m = _report("answer_deepseek_holdout_v0.json")["metrics"]
    assert f"{m['answer_correct_count']}/{m['n_answerable']}" == "32/35"
    assert f"{m['unanswerable_refused']}/{m['n_unanswerable']}" == "15/15"
    assert f"{m['citation_support_count']}/{m['judged_count']}" == "33/33"
    assert f"{m['total_answer_tokens']:,}" in README  # 65,906
    assert f"{m['total_judge_tokens']:,}" in README  # 29,106
    assert str(m["latency_p50_ms"]) in README
    assert str(m["latency_p95_ms"]) in README


def test_readme_tool_loop_and_holdout_b_numbers_match_reports():
    m = _report("answer_deepseek_tool_loop_holdout_v0.json")["metrics"]
    assert f"{m['answer_correct_count']}/{m['n_answerable']}" == "34/35"
    assert f"{m['total_answer_tokens']:,}" in README  # 111,125
    assert str(m["latency_p50_ms"]) in README
    assert str(m["latency_p95_ms"]) in README

    hb = _report("answer_deepseek_holdout_b_v0.json")["metrics"]
    assert f"{hb['answer_correct_count']}/{hb['n_answerable']}" == "14/15"
    assert f"{hb['total_answer_tokens']:,}" in README  # 20,067
    hu = _report("answer_deepseek_holdout_b_unanswerable_v0.json")["metrics"]
    assert hu["unanswerable_refused"] == 5 and hu["n_unanswerable"] == 5
    assert "5/5 拒答" in README


def test_readme_retrieval_numbers_match_reports():
    r = _report("retrieval_holdout_v0.json")["metrics"]
    for mode, key in [("hybrid_rerank", "mrr_at_10"), ("bm25", "mrr_at_10")]:
        assert f"{r[mode]['summary'][key]:.3f}" in README
    assert f"{r['hybrid_rerank']['summary']['hit_at_5']:.3f}" in README

    b = _report("retrieval_holdout_b_v0.json")["metrics"]["hybrid_rerank"]["summary"]
    assert f"{b['mrr_at_10']:.3f}" in README  # 0.900
    assert f"{b['hit_at_5']:.3f}" in README  # 1.000

    e = _report("embedding_ab_holdout_v0.json")["summary"]["embedding_bge_small_zh"]
    assert f"{e['mrr_at_10']:.3f}" in README  # 0.713


def test_readme_relative_links_exist():
    links = re.findall(r"\]\(([^)]+)\)", README)
    missing = []
    for target in links:
        target = target.strip("<>").split("#")[0].strip()
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        if not (ROOT / target).exists():
            missing.append(target)
    assert missing == []
