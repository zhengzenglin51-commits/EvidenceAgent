from __future__ import annotations

import pytest

from evidence_agent.corpus import load_chunks
from evidence_agent.retrieval import MODES, Retriever


@pytest.fixture(scope="session")
def chunks():
    cs = load_chunks()
    assert cs, "chunks.jsonl missing; run `evidence-agent build`"
    return cs


@pytest.fixture(scope="session")
def retriever(chunks):
    return Retriever(chunks)


def test_chunk_ids_unique_and_metadata(chunks):
    ids = [c.id for c in chunks]
    assert len(ids) == len(set(ids))
    assert len({c.source_file for c in chunks}) == 40
    assert all(c.text and c.source_file and c.url and c.heading_path for c in chunks)
    assert max(c.char_count for c in chunks) <= 1100


def test_all_modes_return_ranked_hits(retriever):
    q = "怎么用 Field 给 Pydantic 模型字段添加校验和元数据？"
    for mode in MODES:
        hits = retriever.search(q, mode=mode, top_k=5)
        assert len(hits) == 5
        assert [h.score for h in hits] == sorted([h.score for h in hits], reverse=True)
        assert len({h.chunk.id for h in hits}) == 5


def test_grounded_query_hits_body_fields(retriever):
    hits = retriever.search("怎么用 Field 给 Pydantic 模型字段添加校验和元数据？", mode="hybrid_rerank", top_k=5)
    assert any(h.chunk.source_file == "body-fields.md" for h in hits)
