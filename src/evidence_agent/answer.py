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


TOOL_LOOP_SUFFIX = """

你可以使用 search_docs 工具继续检索：最多 {max_rounds} 轮检索，当前是第 {round_no} 轮，还可再检索 {remaining} 次。

每次回复只返回一个 JSON 对象：
- 若现有证据已足够回答问题：返回 {{"action": "answer", "sufficient": true, "answer": "...", "cited_evidence": [1], "confidence": 0.9}}，引用规则同前。若已足够就不要为了使用工具而强行检索。
- 若证据还不足且还能检索：只返回 {{"action": "search", "query": "根据缺失的证据改写后的检索查询", "reason": "一句话说明缺什么"}}。系统会调用 search_docs，并把新证据去重后重新编号加入证据列表。
- 若证据不足且不能再检索：返回 {{"action": "answer", "sufficient": false, "answer": "当前已收录的教程中没有足够证据回答该问题。", "cited_evidence": [], "confidence": 0.1}}。
不要输出 JSON 以外的内容。"""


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
        tool_loop: bool = False,
        max_search_rounds: int = 2,
    ):
        if mode not in {"extractive", "deepseek"}:
            raise ValueError("mode must be extractive or deepseek")
        if tool_loop and mode != "deepseek":
            raise ValueError("tool_loop requires mode='deepseek'")
        if not 1 <= max_search_rounds <= 2:
            raise ValueError("max_search_rounds must be between 1 and 2")
        self.retriever = retriever
        self.mode = mode
        self.retrieval_mode = retrieval_mode
        self.top_k = top_k
        self.llm = llm if llm is not None else (DeepSeekClient() if mode == "deepseek" else None)
        self.min_coverage = min_coverage
        self.tool_loop = tool_loop
        self.max_search_rounds = max_search_rounds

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
                used_indices: list[int], started: float, extra_trace: list[dict], extra: dict | None = None,
                trace_prefix: list[dict] | None = None) -> dict:
        evidence = []
        for i, h in enumerate(hits):
            d = h.to_dict()
            d["marker"] = _evidence_marker(i)
            evidence.append(d)
        citations = self._citations(hits, used_indices) if answered else []
        prefix = trace_prefix if trace_prefix is not None else [self._retrieve_trace(question, hits)]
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
                *prefix,
                *extra_trace,
                {"step": "validate", "answered": answered, "cited_evidence": [(_evidence_marker(i) if 0 <= i < len(hits) else str(i)) for i in used_indices]},
            ],
        }
        if extra:
            result.update(extra)
        return result

    def _retrieve_trace(self, query: str, hits: list[RetrievalHit], round_no: int | None = None) -> dict:
        entry = {
            "step": "retrieve",
            "tool": "search_docs",
            "input": {"query": query, "mode": self.retrieval_mode, "top_k": self.top_k},
            "output": {"chunk_ids": [h.chunk.id for h in hits], "scores": [round(h.score, 4) for h in hits]},
        }
        if round_no is not None:
            entry["round"] = round_no
        return entry

    def answer(self, question: str) -> dict:
        started = time.perf_counter()
        hits = self.retriever.search(question, mode=self.retrieval_mode, top_k=self.top_k)
        if self.mode == "extractive":
            return self._extractive_answer(question, hits, started)
        if self.tool_loop:
            return self._deepseek_tool_loop_answer(question, hits, started)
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

    def _validate_deepseek_payload(self, data: Any, hits: list[RetrievalHit]) -> dict:
        """Validate a DeepSeek answer payload; shared by the default and tool-loop paths."""
        if not isinstance(data, dict):
            return {
                "is_object": False, "valid": False, "reasons": ["json_not_object"],
                "sufficient": None, "answer_text": "", "cited": [], "raw_cited": [],
                "validation": {"valid": False, "reason": "json_not_object"},
            }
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
        return {"is_object": True, "valid": valid, "reasons": reasons, "sufficient": sufficient,
                "answer_text": answer_text, "cited": cited, "raw_cited": raw_cited, "validation": validation}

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
        outcome = self._validate_deepseek_payload(data, hits)
        validation = outcome["validation"]
        extra = {"model_usage": usage, "model_confidence": data.get("confidence"), "citation_validation": validation}
        if not outcome["valid"]:
            return self._result(question, hits, False, "当前已收录的教程中没有足够证据回答该问题。", [], started,
                                [{"step": "generate", "mode": "deepseek", "sufficient": outcome["sufficient"], "model_cited": outcome["raw_cited"], "usage": usage}],
                                extra)
        return self._result(question, hits, True, outcome["answer_text"], outcome["cited"], started,
                            [{"step": "generate", "mode": "deepseek", "sufficient": True, "usage": usage}],
                            extra)

    def _deepseek_tool_loop_answer(self, question: str, hits: list[RetrievalHit], started: float) -> dict:
        """Opt-in bounded tool loop v0.4: search_docs -> gap rewrite -> search_docs -> answer.

        At most ``max_search_rounds`` (<=2) retrieval rounds; the default single-shot path is untouched.
        """
        max_rounds = self.max_search_rounds
        if not hits:
            return self._result(question, hits, False, "当前已收录的教程中没有足够证据回答该问题。", [], started,
                                [{"step": "generate", "mode": "deepseek", "tool_loop": True, "reason": "no_hits"}],
                                {"tool_loop": {"enabled": True, "search_rounds": 0, "max_search_rounds": max_rounds, "rewritten_queries": []}})
        all_hits = list(hits)
        seen = {h.chunk.id for h in hits}
        rewritten_queries: list[str] = []
        trace_prefix: list[dict] = [self._retrieve_trace(question, hits, round_no=1)]
        usage_total: dict[str, int] = {}
        rounds = 1

        while True:
            system = SYSTEM_PROMPT + TOOL_LOOP_SUFFIX.format(
                max_rounds=max_rounds, round_no=rounds, remaining=max_rounds - rounds
            )
            user = "问题：" + question + "\n\n证据：\n" + _evidence_blocks(all_hits) + "\n请严格按 system 的 JSON 格式回答。"
            try:
                resp = self.llm.chat_json(system, user)
            except LLMError:
                raise
            except Exception as exc:
                raise LLMError(f"模型输出解析失败：{type(exc).__name__}: {exc}") from exc
            usage = resp.get("usage", {}) if isinstance(resp, dict) else {}
            for k, v in (usage or {}).items():
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    usage_total[k] = usage_total.get(k, 0) + int(v)
            data = resp.get("json", None) if isinstance(resp, dict) else None
            action = data.get("action") if isinstance(data, dict) else None

            if action == "search" and rounds < max_rounds:
                raw_query = data.get("query")
                query = raw_query.strip() if isinstance(raw_query, str) else ""
                if query:
                    reason = data.get("reason", "")
                    trace_prefix.append({
                        "step": "tool_loop_decision", "round": rounds, "action": "search",
                        "query": query,
                        "reason": reason if isinstance(reason, str) else str(reason),
                    })
                    rewritten_queries.append(query)
                    new_hits = self.retriever.search(query, mode=self.retrieval_mode, top_k=self.top_k)
                    for h in new_hits:
                        if h.chunk.id not in seen:
                            seen.add(h.chunk.id)
                            all_hits.append(h)
                    trace_prefix.append(self._retrieve_trace(query, new_hits, round_no=rounds + 1))
                    rounds += 1
                    continue

            outcome = self._validate_deepseek_payload(data, all_hits)
            if action == "search":
                outcome["validation"]["reasons"].append(
                    "search_limit_reached" if rounds >= max_rounds else "empty_rewrite_query"
                )
            loop_meta = {"enabled": True, "search_rounds": rounds, "max_search_rounds": max_rounds,
                         "rewritten_queries": rewritten_queries}
            if not outcome["is_object"]:
                return self._result(
                    question, all_hits, False, "当前已收录的教程中没有足够证据回答该问题。", [], started,
                    [{"step": "generate", "mode": "deepseek", "tool_loop": True, "reason": "json_not_object", "usage": usage}],
                    {"model_usage": usage_total, "citation_validation": outcome["validation"], "tool_loop": loop_meta},
                    trace_prefix=trace_prefix,
                )
            extra = {"model_usage": usage_total, "model_confidence": data.get("confidence"),
                     "citation_validation": outcome["validation"], "tool_loop": loop_meta}
            if not outcome["valid"]:
                return self._result(
                    question, all_hits, False, "当前已收录的教程中没有足够证据回答该问题。", [], started,
                    [{"step": "generate", "mode": "deepseek", "tool_loop": True, "sufficient": outcome["sufficient"],
                      "model_cited": outcome["raw_cited"], "usage": usage}],
                    extra, trace_prefix=trace_prefix,
                )
            return self._result(
                question, all_hits, True, outcome["answer_text"], outcome["cited"], started,
                [{"step": "generate", "mode": "deepseek", "tool_loop": True, "sufficient": True, "usage": usage}],
                extra, trace_prefix=trace_prefix,
            )
