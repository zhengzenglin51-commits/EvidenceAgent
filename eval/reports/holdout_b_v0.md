# Holdout B — 新增 15 道可回答题（2026-12-20，补充集）

- 题面文件：`eval/test_questions.holdout_b_v0.jsonl`（15 条，全部 answerable，id `b001`–`b015`）
- 复评报告：`eval/reports/retrieval_holdout_b_v0.{json,md}`
- 校验：`python scripts/validate_questions.py eval/test_questions.holdout_b_v0.jsonl` → `questions: 15 failures: 0`, `quotes without a chunk match: 0`, `answerable: 15 unanswerable: 0`
- 去重：和 dev + holdout 的 100 条题面合起来 total 115 / unique 115（无完全相同题面）。

> **这不是盲测，也不是新的人工金标**：15 题由本轮 agent 看过教程原文后新写，quote 来自 pinned FastAPI 中文教程原文，gold 由同一套 `gold_chunks_by_question` quote 映射得到。未人工复核；只作为「扩 holdout」的补充诊断，**不替换**原 locked holdout（35 可回答 + 15 不可回答，主结果 32/35）。

## 新题覆盖（question_type）

fact 5 · how_to 6 · behavior 4。来源文档：background-tasks、metadata、server-sent-events、cors、testing、response-model、frontend、query-params-str-validations、path-params-numeric-validations。

## 检索复评（同一 4 个现成模式，未调参）

`python -m evidence_agent.cli eval --questions eval/test_questions.holdout_b_v0.jsonl --stem retrieval_holdout_b_v0`

| 模式 | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 | Misses |
|---|---:|---:|---:|---:|---:|---:|
| bm25 | 0.733 | 1.000 | 1.000 | 0.850 | 0.882 | 0 |
| vector | 0.400 | 0.867 | 0.833 | 0.602 | 0.678 | 0 |
| hybrid | 0.800 | 1.000 | 0.967 | 0.889 | 0.886 | 0 |
| hybrid_rerank | 0.800 | 1.000 | 0.967 | 0.900 | 0.910 | 0 |

- hybrid_rerank − BM25 的 MRR@10 差：+0.0500，95% CI [+0.0000, +0.1333]，2 胜 / 0 负 / 13 平 → CI 下界为 0（含 0），按保守口径**仍不能声称显著改善**；n=15 很小。
- 这和原 holdout 的结论方向一致：BM25 是强 baseline，hybrid_rerank 的点估计略高但不足以声称显著。
- 本集只含可回答题，无拒答评估；回答层在 21:00 补跑（见下）。

## 回答层复评（21:00，默认单轮，deepseek-chat judge）

`python scripts/run_answer_eval.py --questions eval/test_questions.holdout_b_v0.jsonl --stem answer_deepseek_holdout_b_v0`

| 指标 | 结果 |
|---|---:|
| n | 15 可回答 |
| 有作答 | 14/15 = 93.3% |
| judged correct（15 分母） | **14/15 = 93.3%** |
| among answered correct | 14/14 = 100% |
| 被引证据支持（14 judged） | 14/14 = 100% |
| answer tokens / judge tokens | 20,067 / 11,387 |
| 延迟 P50 / P95 | 681.7 / 1185.0 ms |

- 唯一未作答 **b014**（问 Query 的 deprecated 与 include_in_schema）：它的 gold 有 2 个 chunk（`query-params-str-validations::019`、`::020`）；hybrid_rerank top-5 只命中 `::020`（first gold rank 1），缺 `::019` → 模型说证据不足。可能是 top-5 证据覆盖不全（**未调**）。
- 同一 `deepseek-chat` 主判、单次运行；**无第二评审、无重复运行、未人工复核、非盲测**。不能与原 locked holdout 的 32/35 并表当主结果。
- 原始报告：`eval/reports/answer_deepseek_holdout_b_v0.{json,md}`。
- **重复运行（23:00）**：同配置第 2 次仍 14/15 correct、14/15 作答、引用支持 14/14；逐题判决 15/15 一致（仍 b014 未作答）；answer 文本 9/15 逐字相同、cited ids 15/15 相同；tokens 20,053 / judge 11,384；延迟 P50/P95 1,081.9/2,365.1ms。仅两次、未重跑二审。见 `holdout_b_repeat_v0.md`。
- **第二评审（21:30）**：`deepseek-reasoner` 同 rubric 复判 14 条已作答样本：correct 14 vs 14、citations_support 14 vs 14，**均 14/14 一致（Cohen's κ=1.0）**，无分歧 id，errors=0，tokens 12,240。仍是同 provider 家族 LLM judge，不是人工金标；b014 未作答，未进入二审。原件 `eval/reports/answer_deepseek_holdout_b_judge2_v0.{json,md}`。

## 顺带修复

`render_report_md` 原来把「35-question」「50-question」「15 unanswerable」写死在模板里，套到新集上会生成错误说明。已改为按 `report["dataset"]` 的 n_answerable / n_total / n_unanswerable 动态输出，并加 `tests/test_evaluation.py::test_render_report_md_uses_dataset_counts`；pytest **35 passed**（原 34 + 1）。旧报告未重新生成（保留生成当时原文）。

## 复现

```powershell
.\.venv\Scripts\python.exe scripts\validate_questions.py eval\test_questions.holdout_b_v0.jsonl
.\.venv\Scripts\python.exe -m evidence_agent.cli eval --questions eval\test_questions.holdout_b_v0.jsonl --stem retrieval_holdout_b_v0
.\.venv\Scripts\python.exe -m pytest -q
```

## 下一步

- 若要把它当正式第二套 holdout，需先冻结并做人工复核；当前只能算 15 道补充题。
- 回答层已在 21:00 补跑（14/15 correct）；不可回答 5 题在 22:30 补跑（5/5 拒答）；仍没有重复/人工复核。

## 不可回答 5 题（22:30 补）

- 新文件：`eval/test_questions.holdout_b_unanswerable_v0.jsonl`（`bu001`–`bu005`，全部 `answerable=false`，`source_files=[]`、`evidence_quotes=[]`、`reference_answer=""`）。`validate_questions.py` → questions 5, failures 0, answerable 0 / unanswerable 5。
- 主题：Sentry 接入、fastapi-pagination 分页依赖、i18n 多语言错误、TrustedHostMiddleware、Stripe webhook 签名校验。用 `Select-String -SimpleMatch` 在 40 篇语料检索：Sentry / fastapi-pagination / 国际化 / i18n / TrustedHostMiddleware / Stripe / webhook 都是 0 命中（Celery 有 1 次只是提到可换用，不采用该题）。
- 跑：`python scripts/run_answer_eval.py --questions eval/test_questions.holdout_b_unanswerable_v0.jsonl --stem answer_deepseek_holdout_b_unanswerable_v0 --no-judge`
- 结果：**5/5 拒答（unanswerable_refusal_rate = 1.0）**，errors=0，answer tokens 6,918，延迟 P50/P95 424.4 / 1203.2 ms。每条回答都是「当前已收录的教程中没有足够证据回答该问题。」
- Caveats：只 5 题、AI 起草、未人工复核、非盲测；没有 judge（全是拒答，无需 judge，也没有 judge 判分）；不能据此给出统计显著的拒答率，也不改变主 holdout 的 15/15。
- 原始报告：`eval/reports/answer_deepseek_holdout_b_unanswerable_v0.{json,md}`。

