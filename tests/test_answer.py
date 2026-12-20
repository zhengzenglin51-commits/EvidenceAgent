from __future__ import annotations

import pytest

from evidence_agent.answer import EvidenceAgent
from evidence_agent.corpus import load_chunks
from evidence_agent.retrieval import Retriever


@pytest.fixture(scope="module")
def retriever():
    return Retriever(load_chunks())


class FakeLLM:
    def __init__(self, payload):
        self.payload = payload
        self.calls = 0

    def chat_json(self, system, user, timeout=60.0):
        self.calls += 1
        return {"json": self.payload, "usage": {"prompt_tokens": 100, "completion_tokens": 20}}


def test_extractive_answer_has_valid_citations(retriever):
    agent = EvidenceAgent(retriever, mode="extractive")
    r = agent.answer("怎么用 Field 给 Pydantic 模型字段添加校验和元数据？")
    assert r["answered"] is True
    assert r["citations"]
    for c in r["citations"]:
        assert f"[{c['marker']}]" in r["answer"]
        assert c["chunk_id"] in r["evidence"][0]["chunk_id"] or c["chunk_id"] in {e['chunk_id'] for e in r['evidence']}
    assert all(e["chunk_id"] and e["url"] for e in r["evidence"])


def test_extractive_refuses_out_of_corpus_question(retriever):
    agent = EvidenceAgent(retriever, mode="extractive")
    r = agent.answer("如何给 FastAPI 接口加限流，限制每个 IP 每分钟 60 次请求？")
    assert r["answered"] is False
    assert r["citations"] == []


def test_deepseek_client_accepts_valid_citation(retriever):
    llm = FakeLLM({"sufficient": True, "answer": "使用 Field 声明校验与元数据。[E1]", "cited_evidence": [1], "confidence": 0.9})
    agent = EvidenceAgent(retriever, mode="deepseek", llm=llm)
    r = agent.answer("怎么用 Field 给 Pydantic 模型字段添加校验和元数据？")
    assert r["answered"] is True
    assert [c["marker"] for c in r["citations"]] == ["E1"]
    assert llm.calls == 1


def test_deepseek_bad_citation_becomes_refusal(retriever):
    llm = FakeLLM({"sufficient": True, "answer": "我编一个。[E9]", "cited_evidence": [9], "confidence": 0.9})
    agent = EvidenceAgent(retriever, mode="deepseek", llm=llm)
    r = agent.answer("怎么用 Field 给 Pydantic 模型字段添加校验和元数据？")
    assert r["answered"] is False
    assert r["citations"] == []


def test_deepseek_refusal_payload(retriever):
    llm = FakeLLM({"sufficient": False, "answer": "没有证据。", "cited_evidence": [], "confidence": 0.1})
    agent = EvidenceAgent(retriever, mode="deepseek", llm=llm)
    r = agent.answer("怎么用 Field 给 Pydantic 模型字段添加校验和元数据？")
    assert r["answered"] is False


def test_deepseek_mismatched_markers_becomes_refusal(retriever):
    llm = FakeLLM({"sufficient": True, "answer": "使用 Field 声明校验与元数据。[E1]", "cited_evidence": [2], "confidence": 0.9})
    agent = EvidenceAgent(retriever, mode="deepseek", llm=llm)
    r = agent.answer("怎么用 Field 给 Pydantic 模型字段添加校验和元数据？")
    assert r["answered"] is False
    assert r["citation_validation"]["valid"] is False


@pytest.mark.parametrize("payload", [
    {"sufficient": "false", "answer": "使用 Field。[E1]", "cited_evidence": [1]},
    {"sufficient": True, "answer": "使用 Field。[E9]", "cited_evidence": [1, 9]},
    {"sufficient": True, "answer": "使用 Field。[E1]", "cited_evidence": 1},
    [],
    {"sufficient": True, "answer": "没有行内引用标记。", "cited_evidence": [1]},
    {"sufficient": True, "answer": "两处引用。[E1] [E2]", "cited_evidence": [1]},
])
def test_deepseek_malformed_or_inconsistent_payload_refuses(retriever, payload):
    llm = FakeLLM(payload)
    agent = EvidenceAgent(retriever, mode="deepseek", llm=llm)
    r = agent.answer("怎么用 Field 给 Pydantic 模型字段添加校验和元数据？")
    assert r["answered"] is False
    assert r["citations"] == []
    assert r["citation_validation"]["valid"] is False


class ScriptedLLM:
    def __init__(self, payloads):
        self.payloads = list(payloads)
        self.calls = 0

    def chat_json(self, system, user, timeout=60.0):
        self.calls += 1
        payload = self.payloads[min(self.calls - 1, len(self.payloads) - 1)]
        return {"json": payload, "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}}


FIELD_QUESTION = "怎么用 Field 给 Pydantic 模型字段添加校验和元数据？"
GOOD_FIELD_ANSWER = {"action": "answer", "sufficient": True, "answer": "使用 Field 声明校验与元数据。[E1]", "cited_evidence": [1], "confidence": 0.9}


def test_default_deepseek_path_is_single_retrieval(retriever):
    llm = ScriptedLLM([GOOD_FIELD_ANSWER])
    agent = EvidenceAgent(retriever, mode="deepseek", llm=llm)
    r = agent.answer(FIELD_QUESTION)
    assert r["answered"] is True and llm.calls == 1
    assert [t["step"] for t in r["trace"]] == ["retrieve", "generate", "validate"]
    assert "round" not in r["trace"][0]
    assert "tool_loop" not in r


def test_tool_loop_rewrites_query_and_merges_evidence(retriever):
    llm = ScriptedLLM([
        {"action": "search", "query": "Field 校验 元数据 Pydantic", "reason": "还缺 Field 的用法"},
        GOOD_FIELD_ANSWER,
    ])
    agent = EvidenceAgent(retriever, mode="deepseek", llm=llm, tool_loop=True)
    r = agent.answer(FIELD_QUESTION)
    assert r["answered"] is True and llm.calls == 2
    assert r["tool_loop"] == {"enabled": True, "search_rounds": 2, "max_search_rounds": 2,
                              "rewritten_queries": ["Field 校验 元数据 Pydantic"]}
    assert r["model_usage"]["total_tokens"] == 30
    retrieves = [t for t in r["trace"] if t.get("tool") == "search_docs"]
    assert [t["round"] for t in retrieves] == [1, 2]
    assert retrieves[1]["input"]["query"] == "Field 校验 元数据 Pydantic"
    decisions = [t for t in r["trace"] if t["step"] == "tool_loop_decision"]
    assert len(decisions) == 1 and decisions[0]["action"] == "search"
    assert [t["step"] for t in r["trace"]] == ["retrieve", "tool_loop_decision", "retrieve", "generate", "validate"]
    ids = [e["chunk_id"] for e in r["evidence"]]
    assert len(ids) == len(set(ids)) and 5 <= len(ids) <= 10
    assert r["citations"][0]["chunk_id"] == r["evidence"][0]["chunk_id"]


def test_tool_loop_is_capped_at_two_retrieval_rounds(retriever):
    llm = ScriptedLLM([
        {"action": "search", "query": "Field 校验 元数据 Pydantic", "reason": "缺口"},
        {"action": "search", "query": "Field validators", "reason": "还想再搜"},
    ])
    agent = EvidenceAgent(retriever, mode="deepseek", llm=llm, tool_loop=True)
    r = agent.answer(FIELD_QUESTION)
    assert r["answered"] is False and llm.calls == 2
    assert r["tool_loop"]["search_rounds"] == 2
    assert r["tool_loop"]["rewritten_queries"] == ["Field 校验 元数据 Pydantic"]
    assert len([t for t in r["trace"] if t.get("tool") == "search_docs"]) == 2
    assert "search_limit_reached" in r["citation_validation"]["reasons"]


def test_tool_loop_rejects_bad_citation_after_rewrite(retriever):
    llm = ScriptedLLM([
        {"action": "search", "query": "Field 校验 元数据 Pydantic"},
        {"action": "answer", "sufficient": True, "answer": "我编一个。[E99]", "cited_evidence": [99]},
    ])
    agent = EvidenceAgent(retriever, mode="deepseek", llm=llm, tool_loop=True)
    r = agent.answer(FIELD_QUESTION)
    assert r["answered"] is False and r["citations"] == []
    assert r["citation_validation"]["valid"] is False


def test_tool_loop_requires_deepseek_and_enforces_round_limit(retriever):
    with pytest.raises(ValueError):
        EvidenceAgent(retriever, mode="extractive", tool_loop=True)
    with pytest.raises(ValueError):
        EvidenceAgent(retriever, mode="deepseek", llm=ScriptedLLM([]), max_search_rounds=3)


def test_tool_loop_max_rounds_one_never_rewrites(retriever):
    llm = ScriptedLLM([{"action": "search", "query": "Field 校验 元数据 Pydantic"}])
    agent = EvidenceAgent(retriever, mode="deepseek", llm=llm, tool_loop=True, max_search_rounds=1)
    r = agent.answer(FIELD_QUESTION)
    assert r["answered"] is False and llm.calls == 1
    assert len([t for t in r["trace"] if t.get("tool") == "search_docs"]) == 1
    assert "search_limit_reached" in r["citation_validation"]["reasons"]
