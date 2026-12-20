# Tool-loop 重复运行一致性（holdout，2026-12-20 20:30）

- 第 1 次：`eval/reports/answer_deepseek_tool_loop_holdout_v0.json`（16:00）
- 第 2 次（同配置）：`eval/reports/answer_deepseek_tool_loop_holdout_rep2_v0.json`（20:30）
- 命令（两次相同）：`.venv\Scripts\python.exe scripts\run_answer_eval.py --questions eval\test_questions.v0.jsonl --stem <stem> --tool-loop`
- 同一 `deepseek-chat` 主判（同 rubric），temperature 0，top_k 5，35 可回答 + 15 不可回答。**第 2 次没有重跑 deepseek-reasoner 第二评审**（第二评审只覆盖第 1 次的 35 条）。

## 结果

| 指标 | 第 1 次 | 第 2 次（repeat） |
|---|---:|---:|
| 回答正确（35 可回答） | 34/35 = 97.1% | **34/35 = 97.1%** |
| 有作答 | 35/35 | 35/35 |
| 不可回答拒答 | 15/15 | 15/15 |
| 被引证据支持（已作答） | 34/35 | 34/35 |
| 第 2 轮触发的可回答题 | h007、h017 | h007、h017 |
| 检索轮数分布（50 题） | 1 轮：33 题；2 轮：17 题 | 1 轮：33 题；2 轮：17 题 |
| answer tokens | 111,125 | 110,283（−0.8%） |
| judge tokens | 31,816 | 31,344 |
| 延迟 P50 / P95（ms） | 1,080.4 / 1,691.6 | 1,099.2 / 2,562.5 |

- **逐题一致性**：35 题 correct 判决 **35/35 一致**（Cohen's κ=1.0）；citations_support 35/35 一致；answered 35/50 与拒答 15/15 也相同；错的仍是 h023。
- 第 2 轮触发集合相同（h007、h017 + 15 个不可回答题）；17 条 rewrite query 中 11 条逐字相同，6 条措辞变了（h007、h036、h039、h045、h048、h050）——但 h007 两次都能召回 gold 并判对。
- 文本并非确定：50 条 answer 文本里只有 22 条逐字相同、45/50 的 cited_chunk_ids 相同（temperature 0 也不保证逐字一致）。
- 第 2 次 prompt_cache_hit_tokens 为 90,362（第 1 次 17,152），所以 token 总数略低；**仍按 total_tokens 报，不折算价格**。

## 结论 / caveats

- 在两次运行里，tool-loop holdout 的**判决级结果一致**：34/35 correct、35/35 作答、15/15 拒答、引用支持 34/35；没有看到 run-to-run 的判决翻转。
- 只有 2 次运行、n=35；不能据此声称「稳定」，也没有重跑第二评审/重复 judge 一致性。
- **不改变主口径**：默认单轮 32/35 仍是主结果；tool-loop 34/35 是 opt-in、单次不显著的观测（两次一致也不等于显著）。
- 延迟 P95 在第 2 次更高（2,562.5 vs 1,691.6 ms）→ 延迟数字会波动，只作量级参考。
