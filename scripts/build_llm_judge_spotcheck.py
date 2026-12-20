"""Build the human-fillable LLM-judge spot-check table for the default holdout. (v0.7)

Reads the stored primary/second judge reports; writes docs/reviews/llm_judge_spotcheck_v0.csv
(human columns are empty) and a companion notes markdown. It must NOT claim human review.
"""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261220
MANDATORY = ["h023", "h033"]
N_RANDOM = 13


def main() -> int:
    primary = json.loads((ROOT / "eval" / "reports" / "answer_deepseek_holdout_v0.json").read_text(encoding="utf-8"))
    second = json.loads((ROOT / "eval" / "reports" / "answer_deepseek_holdout_judge2_v0.json").read_text(encoding="utf-8"))
    chunks = {}
    for line in (ROOT / "data" / "processed" / "chunks.jsonl").read_text(encoding="utf-8").splitlines():
        c = json.loads(line)
        chunks[c["id"]] = c

    rows = [r for r in primary["rows"] if r.get("answerable") and r.get("answered") is True and r.get("judge") is not None]
    judged_ids = sorted(r["id"] for r in rows)
    assert len(judged_ids) == 33, len(judged_ids)
    second_by_id = {r["id"]: r for r in second["rows"]}
    remaining = [i for i in judged_ids if i not in MANDATORY]
    random_pick = sorted(random.Random(SEED).sample(remaining, N_RANDOM))
    picked = sorted(MANDATORY + random_pick)
    assert len(picked) == 15 and len(set(picked)) == 15

    primary_by_id = {r["id"]: r for r in rows}
    out = ROOT / "docs" / "reviews"
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "llm_judge_spotcheck_v0.csv"

    columns = [
        "review_id", "question_id", "sample_reason", "question", "reference_answer", "answer", "citations",
        "primary_correct", "primary_citations_support", "primary_rationale",
        "second_correct", "second_citations_support", "second_rationale",
        "context_note",
        "human_correct (Y/N/?)", "human_citations_support (Y/N/?)", "human_notes", "reviewer", "reviewed_at",
    ]
    out_rows = []
    for i, qid in enumerate(picked, 1):
        r = primary_by_id[qid]
        j2row = second_by_id.get(qid) or {}
        j2 = j2row.get("judge_second") or {}
        cits = []
        for marker, cid in zip(r.get("citation_markers", []), r.get("cited_chunk_ids", [])):
            c = chunks.get(cid, {})
            cits.append(f"[{marker}] {cid} | " + " > ".join(c.get("heading_path", [])) + " | " + c.get("text", ""))
        if qid == "h023":
            reason = "mandatory: primary correct=false; ONLY second-judge citations_support disagreement (primary true, second false)"
            note = "两审 correct 均 false；主审 citations_support=true，第二评审=false —— 唯一引用支持分歧。"
        elif qid == "h033":
            reason = "mandatory: prior read-only review calls this boundary-wide"
            note = "两审 True/True；此前只读复核指边界偏宽（漏 SSE 事件内部字段 data/event/id/retry、空行分隔），严格可降为 31/33=88.6%。"
        else:
            reason = f"random:seed={SEED}"
            note = ""
        out_rows.append({
            "review_id": f"SC-{i:02d}", "question_id": qid, "sample_reason": reason,
            "question": r["question"], "reference_answer": r.get("reference_answer", ""), "answer": r.get("answer", ""),
            "citations": "\n\n".join(cits),
            "primary_correct": r["judge"]["correct"], "primary_citations_support": r["judge"]["citations_support"],
            "primary_rationale": r["judge"].get("rationale", ""),
            "second_correct": j2.get("correct"), "second_citations_support": j2.get("citations_support"),
            "second_rationale": j2.get("rationale", ""),
            "context_note": note,
            "human_correct (Y/N/?)": "", "human_citations_support (Y/N/?)": "", "human_notes": "",
            "reviewer": "", "reviewed_at": "",
        })

    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        w.writerows(out_rows)

    # companion markdown (status: unfilled)
    md = []
    md.append("# LLM judge 人工抽检表 v0（默认单轮 holdout）")
    md.append("")
    md.append("- 生成：2026-12-20（v0.7）")
    md.append("- **状态：表已生成，人工栏全部为空（0/15 已填）。这份表不是人工复核结果，不能称“已人工复核”。**")
    md.append("- 可填表：`docs/reviews/llm_judge_spotcheck_v0.csv`（UTF-8 BOM；可用 Excel 打开）")
    md.append("- 生成脚本：`scripts/build_llm_judge_spotcheck.py`")
    md.append("- 数据来源：`eval/reports/answer_deepseek_holdout_v0.json`（33 条 judged）· `eval/reports/answer_deepseek_holdout_judge2_v0.json`")
    md.append("")
    md.append("## 抽样（15 / 33 judged）")
    md.append("")
    md.append("- 强制：**h023** —— 主审 correct=false、citations_support=true；第二评审 citations_support=false 的唯一引用支持分歧（两审 correct 均 false）。")
    md.append("- 强制：**h033** —— 两审 correct=true/support=true，但此前只读复核指出边界偏宽（漏 SSE 事件内部字段、空行分隔；严格可降为 31/33 = 88.6%）。")
    md.append(f"- 其余 13 条：`random.Random({SEED}).sample(剩余 31 条, {N_RANDOM})` → " + ", ".join(random_pick))
    md.append("- 只覆盖默认单轮 holdout 的 33 条 judged；不覆盖拒答 / 15 条不可回答；v0.4 tool loop 的 35 条另有主审 + 第二评审报告。")
    md.append("- 21 条未入表；这是抽检，不是全量人工复核。")
    md.append("")
    md.append("## 怎么填（必须由人来填）")
    md.append("")
    md.append("1. 先读 `question` / `reference_answer` / `answer` / `citations`，自己下判断；先别看 judge 栏，避免锚定。")
    md.append("2. 用 `answer_eval.ANSWER_JUDGE_SYSTEM` 的同一 rubric：")
    md.append("   - `correct`：候选答案与参考答案语义一致、覆盖主要要点、没有事实错误；漏关键步骤/条件或与参考矛盾填 N。")
    md.append("   - `citations_support`：答案的关键事实是否都能在所给被引 excerpt 找到支持；不能因为与参考一致就默认成立。")
    md.append("3. 在 CSV 的 `human_correct (Y/N/?)`、`human_citations_support (Y/N/?)` 填 `Y` / `N` / `?`（不确定），`human_notes` 写理由，并填 `reviewer`、`reviewed_at`。")
    md.append("4. 填完 commit + push，并把本文件状态、已完成数和与 LLM judge 的分歧写进 `docs/AUTOPILOT_STATE.md`。**不要把没填的栏说成已复核。**")
    md.append("")
    md.append("## 本表 15 条的 LLM judge 决定（参考，不是人工答案）")
    md.append("")
    md.append("| review | id | 抽样原因 | 主审 correct/support | 二审 correct/support | 上下文 |")
    md.append("|---|---|---|---|---|---|")
    for rr in out_rows:
        md.append(f"| {rr["review_id"]} | {rr["question_id"]} | {rr["sample_reason"]} | {rr["primary_correct"]} / {rr["primary_citations_support"]} | {rr["second_correct"]} / {rr["second_citations_support"]} | {rr["context_note"]} |")
    md.append("")
    md.append("## 当前进度")
    md.append("")
    md.append("- 人工已填：**0 / 15**（`human_correct`、`human_citations_support`、`human_notes`、`reviewer`、`reviewed_at` 都为空）。")
    md.append("- 在有人填写并 commit 前：不得新增“人工复核完成”“人工金标”的说法；主结果仍是 LLM-as-judge。")
    md.append("")
    (out / "llm_judge_spotcheck_v0.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("picked", picked)
    print("csv", csv_path, "rows", len(out_rows))
    print("human filled:", sum(1 for r in out_rows if any(str(r[c]).strip() for c in columns if c.startswith("human_") or c in ("reviewer", "reviewed_at"))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
