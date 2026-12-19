from __future__ import annotations

import re
import time
from typing import Any

from .corpus import Chunk
from .llm import DeepSeekClient, LLMError, parse_json_object
from .retrieval import RetrievalHit, Retriever
from .text import split_sentences, tokenize


SYSTEM_PROMPT = """你是 EvidenceAgent，一个严格依据给定证据回答 FastAPI 教程问题的助手。

规则：
1. 只能使用给定证据片段 [E1]…[Ek] 中的信息，不得使用自己的知识补充事实。
2. 答案中的每个关键结论后标注来源，如 [E1]。
3. 如果证据不足以回答问题，必须设置 sufficient=false，不要猜测；answer 写“当前已收录的教程中没有足够证据回答该问题。”。
4. 回答用简洁、直接的中文。可以列步骤/要点。
5. 只返回 JSON：{"sufficient": true|false, "answer": "...", "cited_evidence": [1,2], "confidence": 0.0-1.0}。
6. cited_evidence 中的数字对应证据编号，必须是你实际引用过的证据。"""


def _evidence_marker(i: int) -> str:
    return f"E{i + 1}"


def _coverage(q_tokens: set[str], text: str) -> float:
    if not q_tokens:
        return 0.0
    t = set(tokenize(text))
    return len(q_tokens & t) / len(q_tokens)


def _evidence_blocks(hits: list[RetrievalHit]) -> str:
    blocks = []
    for i, h in enumerate(hits):
        c = h.chunk
        blocks.append(f"[{_evidence_marker(i)}] 文件: {c.source_file} | 标题: {' > '.join(c.heading_path)}")
        blocks.append(c.text)
        blocks.append("")
    return "\n".join(blocks)


class EvidenceAgent:
    """Grounded QA orchestrator: retrieve -> read evidence -> answer -> validate -> abstain."""

    def __init__(
        self,
        retriever: Retriever,
        mode: str = "extractive",
        retrieval_mode: str = "hybrid_rerank",
        top_k: int = 5,
        llm: Any | None = None,
        min_coverage: float = 0.40,
    ):
        if mode not in {"extractive", "deepseek"}:
            raise ValueError("mode must be extractive or deepseek")
        self.retriever = retriever
        self.mode = mode
        self.retrieval_mode = retrieval_mode
        self.top_k = top_k
        self.llm = llm if llm is not None else (DeepSeekClient() if mode == "deepseek" else None)
        self.min_coverage = min_coverage

    def _citations(self, hits: list[RetrievalHit], used_indices: list[int]) -> list[dict]:
        out = []
        for i in used_indices:
            if not 0 <= i < len(hits):
                continue
            c = hits[i].chunk
            out.append({
                "marker": _evidence_marker(i),
                "chunk_id": c.id,
                "source_file": c.source_file,
                "doc_title": c.doc_title,
                "heading_path": c.heading_path,
                "url": c.url,
                "excerpt": c.text,
            })
        return out

    def _result(self, question: str, hits: list[RetrievalHit], answered: bool, answer: str,
                used_indices: list[int], started: float, extra_trace: list[dict], extra: dict | None = None) -> dict:
        evidence = []
        for i, h in enumerate(hits):
            d = h.to_dict()
            d["marker"] = _evidence_marker(i)
            evidence.append(d)
        citations = self._citations(hits, used_indices) if answered else []
        result = {
            "question": question,
            "mode": self.mode,
            "answered": answered,
            "answer": answer,
            "citations": citations,
            "evidence": evidence,
            "retrieval_mode": self.retrieval_mode,
            "latency_ms": round((time.perf_counter() - started) * 1000, 1),
            "trace": [
                {"step": "retrieve", "tool": "search_docs", "input": {"query": question, "mode": self.retrieval_mode, "top_k": self.top_k},
                 "output": {"chunk_ids": [h.chunk.id for h in hits], "scores": [round(h.score, 4) for h in hits]}},
                *extra_trace,
                {"step": "validate", "answered": answered, "cited_evidence": [(_evidence_marker(i) if 0 <= i < len(hits) else str(i)) for i in used_indices]},
            ],
        }
        if extra:
            result.update(extra)
        return result

    def answer(self, question: str) -> dict:
        started = time.perf_counter()
        hits = self.retriever.search(question, mode=self.retrieval_mode, top_k=self.top_k)
        if self.mode == "extractive":
            return self._extractive_answer(question, hits, started)
        return self._deepseek_answer(question, hits, started)

    def _extractive_answer(self, question: str, hits: list[RetrievalHit], started: float) -> dict:
        q_tokens = set(tokenize(question))
        if not hits:
            return self._result(question, hits, False, "当前已收录的教程中没有足够证据回答该问题。", [], started, [{"step": "extractive", "reason": "no hits"}])
        top_coverage = max(_coverage(q_tokens, h.chunk.text + " " + " ".join(h.chunk.heading_path)) for h in hits[:3])
        if top_coverage < self.min_coverage:
            return self._result(question, hits, False, "当前已收录的教程中没有足够证据回答该问题。", [], started, [
                {"step": "extractive", "reason": "evidence_coverage_below_threshold", "coverage": round(top_coverage, 3)}
            ])
        candidates = []
        for i, h in enumerate(hits):
            for si, sent in enumerate(split_sentences(h.chunk.text)):
                sent = sent.strip()
                if len(sent) < 8:
                    continue
                cov = _coverage(q_tokens, sent)
                if cov <= 0:
                    continue
                score = 0.7 * cov + 0.3 / (i + 1) + 0.05 * min(len(sent), 160) / 160
                candidates.append((score, i, si, sent))
        candidates.sort(key=lambda x: (-x[0], x[1], x[2]))
        if not candidates:
            return self._result(question, hits, False, "当前已收录的教程中没有足够证据回答该问题。", [], started, [{"step": "extractive", "reason": "no_supported_sentence"}])
        chosen = []
        seen = set()
        for score, i, si, sent in candidates:
            if sent in seen:
                continue
            if len(chosen) >= 2:
                break
            chosen.append((i, sent))
            seen.add(sent)
        # Keep original evidence order for scanability.
        chosen.sort(key=lambda x: x[0])
        parts = []
        used = []
        for i, sent in chosen:
            sent = sent.strip()
            parts.append(f"{sent} [{_evidence_marker(i)}]")
            if i not in used:
                used.append(i)
        return self._result(question, hits, True, " ".join(parts), used, started, [
            {"step": "extractive", "reason": "selected_sentences", "coverage": round(top_coverage, 3), "n_sentences": len(chosen)}
        ])

    def _deepseek_answer(self, question: str, hits: list[RetrievalHit], started: float) -> dict:
        if not hits:
            return self._result(question, hits, False, "当前已收录的教程中没有足够证据回答该问题。", [], started, [{"step": "generate", "mode": "deepseek", "reason": "no_hits"}])
        user = "问题：" + question + "\n\n证据：\n" + _evidence_blocks(hits) + "\n请严格按 system 的 JSON 格式回答。"
        try:
            resp = self.llm.chat_json(SYSTEM_PROMPT, user)
        except LLMError:
            raise
        except Exception as exc:
            raise LLMError(f"模型输出解析失败：{type(exc).__name__}: {exc}") from exc
        usage = resp.get("usage", {}) if isinstance(resp, dict) else {}
        data = resp.get("json", None) if isinstance(resp, dict) else None
        if not isinstance(data, dict):
            validation = {"valid": False, "reason": "json_not_object"}
            return self._result(question, hits, False, "当前已收录的教程中没有足够证据回答该问题。", [], started,
                                [{"step": "generate", "mode": "deepseek", "reason": "json_not_object", "usage": usage}],
                                {"model_usage": usage, "citation_validation": validation})
        reasons: list[str] = []
        sufficient = data.get("sufficient") is True
        if not sufficient:
            reasons.append("not_sufficient")
        raw_cited = data.get("cited_evidence", [])
        shape_ok = isinstance(raw_cited, list)
        if not shape_ok:
            reasons.append("cited_evidence_not_list")
            raw_cited = []
        cited: list[int] = []
        for x in raw_cited:
            if isinstance(x, bool) or not isinstance(x, (int, str)):
                shape_ok = False
                reasons.append("cited_evidence_item_type")
                continue
            try:
                xi = int(x) - 1
            except Exception:
                shape_ok = False
                continue
            if not 0 <= xi < len(hits):
                shape_ok = False
                reasons.append("cited_evidence_out_of_range")
                continue
            if xi not in cited:
                cited.append(xi)
        raw_answer = data.get("answer", "")
        if not isinstance(raw_answer, str):
            shape_ok = False
            reasons.append("answer_not_string")
            raw_answer = ""
        answer_text = raw_answer.strip()
        answer_markers = {int(m) - 1 for m in re.findall(r"\[E(\d+)\]", answer_text)}
        markers_valid = bool(answer_markers) and answer_markers == set(cited) and all(0 <= i < len(hits) for i in answer_markers)
        if not answer_text:
            reasons.append("empty_answer")
        if not answer_markers:
            reasons.append("no_inline_markers")
        elif answer_markers != set(cited):
            reasons.append("markers_cited_mismatch")
        valid = sufficient and shape_ok and bool(cited) and bool(answer_text) and markers_valid
        validation = {"valid": valid, "reasons": reasons, "sufficient": data.get("sufficient"), "cited_evidence": data.get("cited_evidence"), "answer_markers": sorted(i + 1 for i in answer_markers)}
        extra = {"model_usage": usage, "model_confidence": data.get("confidence"), "citation_validation": validation}
        if not valid:
            return self._result(question, hits, False, "当前已收录的教程中没有足够证据回答该问题。", [], started,
                                [{"step": "generate", "mode": "deepseek", "sufficient": sufficient, "model_cited": raw_cited, "usage": usage}],
                                extra)
        return self._result(question, hits, True, answer_text, cited, started,
                            [{"step": "generate", "mode": "deepseek", "sufficient": True, "usage": usage}],
                            extra)

