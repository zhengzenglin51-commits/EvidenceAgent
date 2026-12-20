# Holdout-B 回答层重复运行（2026-12-20 23:00）

- 第 1 次：`eval/reports/answer_deepseek_holdout_b_v0.json`（21:00）
- 第 2 次（同配置）：`eval/reports/answer_deepseek_holdout_b_rep2_v0.json`（23:00）
- 命令：`.venv\Scripts\python.exe scripts\run_answer_eval.py --questions eval\test_questions.holdout_b_v0.jsonl --stem answer_deepseek_holdout_b_rep2_v0`
- 默认单轮、同 `deepseek-chat` 主判；**没有重跑第二评审**（21:30 的 deepseek-reasoner 只覆盖第 1 次）。

## 结果

| 指标 | 第 1 次 | 第 2 次（repeat） |
|---|---:|---:|
| 回答正确（15 可回答） | 14/15 = 93.3% | **14/15 = 93.3%** |
| 有作答 | 14/15 | 14/15 |
| among answered correct | 14/14 | 14/14 |
| 被引证据支持（judged） | 14/14 | 14/14 |
| answer tokens | 20,067 | 20,053 |
| judge tokens | 11,387 | 11,384 |
| 延迟 P50 / P95（ms） | 681.7 / 1,185.0 | 1,081.9 / 2,365.1 |

- **逐题判决 15/15 一致**：correct、citations_support、answered 都没有变化；唯一未作答仍是 **b014**（top-5 只覆盖 2 个 gold 中的 1 个）。
- cited_chunk_ids 15/15 相同；answer 文本只有 9/15 逐字相同（6 条措辞不同），但 judged verdict 不变。
- 第 2 次 prompt_cache_hit_tokens 15,744（缓存命中），tokens 总数几乎一样；延迟明显更高 → 延迟会波动，只作量级参考。

## Caveats / 结论

- 两次一致（14/15 correct）不改变「holdout-B 是 AI 起草、非盲测、未人工复核的补充集」的定位；也不能据此声称稳定。
- 只有 2 次、n=15；没有重跑第二评审/人工复核/不可回答题。**不改主 holdout 的 32/35 口径**。
