from __future__ import annotations

from fastapi.testclient import TestClient

from evidence_agent.api import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    d = r.json()
    assert d["status"] == "ok" and d["docs"] == 40 and d["chunks"] > 0


def test_ask_extractive():
    r = client.post("/api/ask", json={"question": "怎么用 Field 给 Pydantic 模型字段添加校验和元数据？", "mode": "extractive"})
    assert r.status_code == 200
    d = r.json()
    assert d["answered"] is True and d["citations"]


def test_ask_stream_events():
    body = {"question": "怎么用 Field 给 Pydantic 模型字段添加校验和元数据？", "mode": "extractive"}
    with client.stream("POST", "/api/ask/stream", json=body) as r:
        assert r.status_code == 200
        text = "".join(r.iter_text())
    for ev in ["status", "evidence", "answer", "trace", "done"]:
        assert f"event: {ev}" in text


def test_root_serves_ui():
    r = client.get("/")
    assert r.status_code == 200 and "EvidenceAgent" in r.text


def test_tool_loop_requires_deepseek_mode():
    r = client.post("/api/ask", json={"question": "怎么用 Field 给 Pydantic 模型字段添加校验和元数据？",
                                      "mode": "extractive", "tool_loop": True})
    assert r.status_code == 400
