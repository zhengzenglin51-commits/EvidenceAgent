from __future__ import annotations

import pytest

from evidence_agent.answer_eval import judge_answer, summarize_answer_rows


class JudgeLLM:
    def __init__(self, payload):
        self.payload = payload
        self.calls = 0

    def chat_json(self, system, user, timeout=60.0):
        self.calls += 1
        return {"json": self.payload, "usage": {"total_tokens": 12}}


def test_judge_answer_parses_json_payload():
    j = JudgeLLM({"correct": True, "citations_support": True, "rationale": "ok", "missing_points": [], "unsupported_claims": []})
    out = judge_answer(j, "Q", "ref", "candidate", [{"marker": "E1", "excerpt": "evidence"}])
    assert out["correct"] is True and out["citations_support"] is True
    assert j.calls == 1


def test_judge_answer_coerces_non_bool_to_false():
    j = JudgeLLM({"correct": "yes", "citations_support": 1})
    out = judge_answer(j, "Q", "ref", "candidate", [])
    assert out["correct"] is False and out["citations_support"] is False


def test_summarize_answer_rows():
    rows = [
        {"answerable": True, "answered": True, "latency_ms": 10, "model_usage": {"total_tokens": 100}, "judge": {"correct": True, "citations_support": True, "usage": {"total_tokens": 20}}},
        {"answerable": True, "answered": True, "latency_ms": 20, "model_usage": {"total_tokens": 200}, "judge": {"correct": False, "citations_support": False, "usage": {"total_tokens": 20}}},
        {"answerable": True, "answered": False, "latency_ms": 5, "model_usage": {}},
        {"answerable": False, "answered": False, "latency_ms": 7, "model_usage": {}},
    ]
    m = summarize_answer_rows(rows)
    assert m["n_answerable"] == 3 and m["n_unanswerable"] == 1
    assert m["answerable_answered"] == 2
    assert m["answer_correct_count"] == 1
    assert m["answer_accuracy_all_answerable"] == 0.3333
    assert m["answer_accuracy_among_answered"] == 0.5
    assert m["unanswerable_refused"] == 1
    assert m["total_answer_tokens"] == 300
    assert m["total_judge_tokens"] == 40


def test_summarize_answer_rows_zero_denominator_rates_are_none():
    unans_only = [{"answerable": False, "answered": False, "latency_ms": 5, "model_usage": {}}]
    m = summarize_answer_rows(unans_only)
    assert m["answerable_answered_rate"] is None
    assert m["unanswerable_refusal_rate"] == 1.0

    ans_only = [{
        "answerable": True, "answered": True, "latency_ms": 5, "model_usage": {},
        "judge": {"correct": True, "citations_support": True, "usage": {"total_tokens": 2}},
    }]
    m2 = summarize_answer_rows(ans_only)
    assert m2["answerable_answered_rate"] == 1.0
    assert m2["unanswerable_refusal_rate"] is None
