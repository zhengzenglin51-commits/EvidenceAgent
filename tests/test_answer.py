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
