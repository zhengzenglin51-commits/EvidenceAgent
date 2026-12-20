from __future__ import annotations

import json
import math
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .answer import EvidenceAgent
from .llm import LLMError

ANSWER_JUDGE_SYSTEM = """你是严格的 EvidenceAgent 答案评审。只返回 JSON 对象，不要 Markdown。

你会看到：问题、参考答案（来自官方文档的参考要点）、候选答案、候选答案实际引用的证据片段。
判定三项：
1) correct：候选答案是否与参考答案语义一致，覆盖其主要要点，且没有事实错误。措辞不同不扣分；只漏掉不重要的修饰不扣分；漏掉关键步骤/条件或与参考矛盾则 false。
2) citations_support：候选答案中的关键事实是否都能在所给引用证据里找到支持。不得因为答案与参考一致就默认引用成立。没有提供引用或引用不支持时 false。
3) rationale：一句话说明理由；如 false，可用 missing_points、unsupported_claims 给出简短列表。

返回格式：{"correct": true|false, "citations_support": true|false, "rationale": "...", "missing_points": [], "unsupported_claims": []}"""


def _p95(xs: list[float]) -> float:
    if not xs:
        return 0.0
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, max(0, int(math.ceil(0.95 * len(xs))) - 1))], 1)


def judge_answer(judge_client: Any, question: str, reference_answer: str, answer_text: str, citations: list[dict]) -> dict:
    evidence = "\n\n".join(f"[{c.get('marker')}] {c.get('excerpt', '')}" for c in citations)
    payload = {
        "question": question,
        "reference_answer": reference_answer,
        "candidate_answer": answer_text,
        "cited_evidence": evidence,
    }
    resp = judge_client.chat_json(ANSWER_JUDGE_SYSTEM, json.dumps(payload, ensure_ascii=False))
    data = resp.get("json", {}) if isinstance(resp, dict) else {}
    if not isinstance(data, dict):
        data = {}
    return {
        "correct": data.get("correct") is True,
        "citations_support": data.get("citations_support") is True,
        "rationale": str(data.get("rationale", "")),
        "missing_points": data.get("missing_points", []) if isinstance(data.get("missing_points", []), list) else [],
        "unsupported_claims": data.get("unsupported_claims", []) if isinstance(data.get("unsupported_claims", []), list) else [],
        "usage": resp.get("usage", {}) if isinstance(resp, dict) else {},
    }


def evaluate_answers(agent: EvidenceAgent, questions: list[dict], judge_client: Any = None) -> list[dict]:
    rows: list[dict] = []
    for q in questions:
        row: dict = {
            "id": q["id"], "question": q["question"], "answerable": bool(q.get("answerable")),
            "question_type": q.get("question_type"), "reference_answer": q.get("reference_answer", ""),
        }
        try:
            r = agent.answer(q["question"])
            row.update({
                "answered": bool(r["answered"]), "answer": r["answer"],
                "citation_markers": [c["marker"] for c in r.get("citations", [])],
                "cited_chunk_ids": [c["chunk_id"] for c in r.get("citations", [])],
                "latency_ms": r.get("latency_ms", 0), "model_usage": r.get("model_usage", {}),
                "trace_steps": len(r.get("trace", [])),
            })
            if r.get("tool_loop"):
                row["tool_loop"] = r["tool_loop"]
            if judge_client is not None and q.get("answerable") and r["answered"]:
                j = judge_answer(judge_client, q["question"], q.get("reference_answer", ""), r["answer"], r.get("citations", []))
                row["judge"] = j
        except LLMError as exc:
            row.update({"answered": None, "error": str(exc)})
        rows.append(row)
    return rows


def summarize_answer_rows(rows: list[dict]) -> dict:
    ans = [r for r in rows if r["answerable"]]
    unans = [r for r in rows if not r["answerable"]]
    answered_ans = [r for r in ans if r.get("answered") is True]
    judged = [r for r in ans if r.get("judge") is not None]
    errors = [r for r in rows if r.get("answered") is None]
    total_tokens = 0
    for r in rows:
        u = r.get("model_usage") or {}
        total_tokens += int(u.get("total_tokens") or 0)
    total_judge_tokens = sum(int((r.get("judge") or {}).get("usage", {}).get("total_tokens") or 0) for r in judged)
    lat = [r["latency_ms"] for r in rows if r.get("latency_ms") is not None]
    correct = sum(1 for r in judged if r["judge"].get("correct") is True)
    citation_supported = sum(1 for r in judged if r["judge"].get("citations_support") is True)
    metrics = {
        "n_total": len(rows), "n_answerable": len(ans), "n_unanswerable": len(unans),
        "answerable_answered": len(answered_ans),
        "answerable_answered_rate": round(len(answered_ans) / len(ans), 4) if ans else None,
        "unanswerable_refused": sum(1 for r in unans if r.get("answered") is False),
        "unanswerable_refusal_rate": round(sum(1 for r in unans if r.get("answered") is False) / len(unans), 4) if unans else None,
        "answer_correct_count": correct if judged else None,
        "answer_accuracy_all_answerable": round(correct / len(ans), 4) if judged and ans else None,
        "answer_accuracy_among_answered": round(correct / len(answered_ans), 4) if judged and answered_ans else None,
        "judged_count": len(judged),
        "citation_support_count": citation_supported if judged else None,
        "citation_support_rate_among_answered": round(citation_supported / len(judged), 4) if judged else None,
        "errors": len(errors),
        "latency_p50_ms": round(statistics.median(lat), 1) if lat else 0,
        "latency_p95_ms": _p95(lat),
        "total_answer_tokens": total_tokens,
        "total_judge_tokens": total_judge_tokens,
    }
    return metrics


def build_answer_report(rows: list[dict], questions_path: Path, mode: str, judge: bool = True, judge_model: str | None = None) -> dict:
    import hashlib
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": mode,
        "judge": {"enabled": judge, "model": judge_model, "note": "LLM-as-judge, same DeepSeek chat endpoint; not human gold; spot-check before convincing claims."} if judge else None,
        "dataset": {"path": str(questions_path), "sha256": hashlib.sha256(questions_path.read_bytes()).hexdigest() if questions_path.exists() else None},
        "metrics": summarize_answer_rows(rows),
        "rows": rows,
    }


def save_answer_report(report: dict, out_dir: Path | None = None, stem: str = "answer_deepseek_v0") -> tuple[Path, Path]:
    from . import config
    out_dir = out_dir or config.REPORTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    j = out_dir / f"{stem}.json"
    m = out_dir / f"{stem}.md"
    j.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    mm = report.get("metrics", {})
    lines = [f"# EvidenceAgent — Answer Evaluation ({report.get('mode')})", "", f"generated_at: {report.get('generated_at')}", "", "| Metric | Value |", "|---|---:|"]
    for k, v in mm.items():
        lines.append(f"| {k} | {v} |")
    lines += ["", f"Judge: {report.get('judge')}", ""]
    m.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return j, m
