# LLM judge 人工抽检表 v0（默认单轮 holdout）

- 生成：2026-12-20（v0.7）
- **状态：表已生成，人工栏全部为空（0/15 已填）。这份表不是人工复核结果，不能称“已人工复核”。**
- 可填表：`docs/reviews/llm_judge_spotcheck_v0.csv`（UTF-8 BOM；可用 Excel 打开）
- 生成脚本：`scripts/build_llm_judge_spotcheck.py`
- 数据来源：`eval/reports/answer_deepseek_holdout_v0.json`（33 条 judged）· `eval/reports/answer_deepseek_holdout_judge2_v0.json`

## 抽样（15 / 33 judged）

- 强制：**h023** —— 主审 correct=false、citations_support=true；第二评审 citations_support=false 的唯一引用支持分歧（两审 correct 均 false）。
- 强制：**h033** —— 两审 correct=true/support=true，但此前只读复核指出边界偏宽（漏 SSE 事件内部字段、空行分隔；严格可降为 31/33 = 88.6%）。
- 其余 13 条：`random.Random(20261220).sample(剩余 31 条, 13)` → h001, h003, h004, h009, h011, h013, h014, h020, h021, h022, h030, h032, h035
- 只覆盖默认单轮 holdout 的 33 条 judged；不覆盖拒答 / 15 条不可回答；v0.4 tool loop 的 35 条另有主审 + 第二评审报告。
- 21 条未入表；这是抽检，不是全量人工复核。

## 怎么填（必须由人来填）

1. 先读 `question` / `reference_answer` / `answer` / `citations`，自己下判断；先别看 judge 栏，避免锚定。
2. 用 `answer_eval.ANSWER_JUDGE_SYSTEM` 的同一 rubric：
   - `correct`：候选答案与参考答案语义一致、覆盖主要要点、没有事实错误；漏关键步骤/条件或与参考矛盾填 N。
   - `citations_support`：答案的关键事实是否都能在所给被引 excerpt 找到支持；不能因为与参考一致就默认成立。
3. 在 CSV 的 `human_correct (Y/N/?)`、`human_citations_support (Y/N/?)` 填 `Y` / `N` / `?`（不确定），`human_notes` 写理由，并填 `reviewer`、`reviewed_at`。
4. 填完 commit + push，并把本文件状态、已完成数和与 LLM judge 的分歧写进 `docs/AUTOPILOT_STATE.md`。**不要把没填的栏说成已复核。**

## 本表 15 条的 LLM judge 决定（参考，不是人工答案）

| review | id | 抽样原因 | 主审 correct/support | 二审 correct/support | 上下文 |
|---|---|---|---|---|---|
| SC-01 | h001 | random:seed=20261220 | True / True | True / True |  |
| SC-02 | h003 | random:seed=20261220 | True / True | True / True |  |
| SC-03 | h004 | random:seed=20261220 | True / True | True / True |  |
| SC-04 | h009 | random:seed=20261220 | True / True | True / True |  |
| SC-05 | h011 | random:seed=20261220 | True / True | True / True |  |
| SC-06 | h013 | random:seed=20261220 | True / True | True / True |  |
| SC-07 | h014 | random:seed=20261220 | True / True | True / True |  |
| SC-08 | h020 | random:seed=20261220 | True / True | True / True |  |
| SC-09 | h021 | random:seed=20261220 | True / True | True / True |  |
| SC-10 | h022 | random:seed=20261220 | True / True | True / True |  |
| SC-11 | h023 | mandatory: primary correct=false; ONLY second-judge citations_support disagreement (primary true, second false) | False / True | False / False | 两审 correct 均 false；主审 citations_support=true，第二评审=false —— 唯一引用支持分歧。 |
| SC-12 | h030 | random:seed=20261220 | True / True | True / True |  |
| SC-13 | h032 | random:seed=20261220 | True / True | True / True |  |
| SC-14 | h033 | mandatory: prior read-only review calls this boundary-wide | True / True | True / True | 两审 True/True；此前只读复核指边界偏宽（漏 SSE 事件内部字段 data/event/id/retry、空行分隔），严格可降为 31/33=88.6%。 |
| SC-15 | h035 | random:seed=20261220 | True / True | True / True |  |

## 当前进度

- 人工已填：**0 / 15**（`human_correct`、`human_citations_support`、`human_notes`、`reviewer`、`reviewed_at` 都为空）。
- 在有人填写并 commit 前：不得新增“人工复核完成”“人工金标”的说法；主结果仍是 LLM-as-judge。

