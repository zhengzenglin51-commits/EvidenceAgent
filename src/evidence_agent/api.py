from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import config
from .answer import EvidenceAgent
from .corpus import load_chunks
from .llm import LLMError
from .retrieval import MODES, Retriever

app = FastAPI(title="EvidenceAgent", version="0.1.0", description="可验证的 FastAPI 知识库问答 Agent")

_state: dict | None = None


class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=800)
    mode: Literal["auto", "extractive", "deepseek"] = "auto"
    retrieval_mode: Literal["bm25", "vector", "hybrid", "hybrid_rerank"] = "hybrid_rerank"
    top_k: int = Field(default=5, ge=1, le=8)
    tool_loop: bool = False


def _get_state() -> dict:
    global _state
    if _state is None:
        chunks = load_chunks()
        if not chunks:
            raise HTTPException(status_code=503, detail="chunks.jsonl 尚未生成：请先运行 python -m evidence_agent.cli build")
        _state = {"chunks": chunks, "retriever": Retriever(chunks)}
    return _state


def _resolve_mode(mode: str) -> str:
    return config.default_answer_mode() if mode == "auto" else mode


def _load_report() -> dict | None:
    # Show the locked holdout report in the UI when available; fall back to dev.
    for name, split in [("retrieval_holdout_v0.json", "holdout"), ("retrieval_v0.json", "dev")]:
        p = config.REPORTS_DIR / name
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            d["_split"] = split
            return d
    return None


def _make_agent(req: AskRequest) -> EvidenceAgent:
    state = _get_state()
    mode = _resolve_mode(req.mode)
    if mode == "deepseek" and not config.has_deepseek_key():
        raise HTTPException(status_code=400, detail="DeepSeek 模式需要先设置 DEEPSEEK_API_KEY（本机 .env），或改用 extractive 离线模式。")
    if req.tool_loop and mode != "deepseek":
        raise HTTPException(status_code=400, detail="tool_loop 仅支持 deepseek 模式。")
    return EvidenceAgent(state["retriever"], mode=mode, retrieval_mode=req.retrieval_mode, top_k=req.top_k,
                            tool_loop=req.tool_loop)


@app.get("/api/health")
def health() -> dict:
    state = _get_state()
    return {"status": "ok", "docs": len({c.source_file for c in state['chunks']}), "chunks": len(state['chunks']), "has_deepseek_key": config.has_deepseek_key(), "default_mode": config.default_answer_mode()}


@app.get("/api/stats")
def stats() -> dict:
    state = _get_state()
    rep = _load_report()
    summary = None
    if rep:
        summary = {m: rep["metrics"][m]["summary"] for m in rep["metrics"]}
    return {
        "docs": len({c.source_file for c in state['chunks']}),
        "chunks": len(state['chunks']),
        "has_deepseek_key": config.has_deepseek_key(),
        "default_mode": config.default_answer_mode(),
        "retrieval_modes": MODES,
        "retrieval_report": {"dataset": rep["dataset"], "summary": summary, "generated_at": rep["generated_at"], "split": rep.get("_split")} if rep else None,
    }


@app.get("/api/examples")
def examples() -> dict:
    return {"examples": [
        {"label": "Field 校验", "question": "怎么用 Field 给 Pydantic 模型字段添加校验和元数据？"},
        {"label": "HTTPException 区别", "question": "FastAPI 的 HTTPException 和 Starlette 的 HTTPException 有什么区别？"},
        {"label": "响应模型区别", "question": "response_model 参数和函数返回类型注解有什么区别？两者同时声明时以哪个为准？"},
        {"label": "不可回答示例", "question": "如何给 FastAPI 接口加限流，限制每个 IP 每分钟 60 次请求？"},
    ]}


@app.post("/api/ask")
def ask(req: AskRequest) -> dict:
    agent = _make_agent(req)
    try:
        return agent.answer(req.question.strip())
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.post("/api/ask/stream")
async def ask_stream(req: AskRequest):
    agent = _make_agent(req)

    def gen():
        try:
            yield _sse("status", {"phase": "retrieving", "label": "检索证据"})
            result = agent.answer(req.question.strip())
            yield _sse("evidence", {"evidence": result["evidence"], "retrieval_mode": result["retrieval_mode"], "mode": result["mode"]})
            yield _sse("answer", {"answered": result["answered"], "answer": result["answer"], "citations": result["citations"]})
            yield _sse("trace", {"trace": result["trace"], "latency_ms": result["latency_ms"]})
            yield _sse("done", {"latency_ms": result["latency_ms"]})
        except LLMError as exc:
            yield _sse("error", {"message": str(exc)})
        except Exception as exc:
            yield _sse("error", {"message": f"{type(exc).__name__}: {exc}"})

    return StreamingResponse(gen(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# Static demo page: /  -> web/index.html; /static/* -> web assets
if config.WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(config.WEB_DIR)), name="static")

    @app.get("/")
    def root():
        return FileResponse(str(config.WEB_DIR / "index.html"))
