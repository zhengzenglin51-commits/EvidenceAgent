# Day 2 Progress Log — 2026-12-19

> 这是 Day 2 快照；文中的 Key blocker 已在 Day 3 由用户填入后解除，真实回答层结果见 [DAY3_PROGRESS.md](DAY3_PROGRESS.md)。

本轮目标（约 2 小时）：解决复核遗留问题、建立独立 holdout、准备回答层评测。

## 本轮完成

- [x] 修复 tokenizer ASCII 词重复计数；修复 vector 延迟里无用的 BM25 计算；延迟改为 warm 后每条 3 次中位数并披露口径。
- [x] gold chunk 映射限定到 source_files；补 paired bootstrap CI 与胜/负/平；更新 README 结论为“不能声称显著优于 BM25”。
- [x] DeepSeek 引用校验硬化：strict bool、非 dict JSON、标量/越界 cited_evidence、正文 markers 与 cited 不一致均拒答；+12 negative tests。
- [x] 编写独立 holdout：`eval/test_questions.v0.jsonl`（50 题，35 可回答 + 15 不可回答）。作者未读 eval/reports；不用于调参。
- [x] holdout 检索评测：写入 `eval/reports/retrieval_holdout_v0.{json,md}`；bootstrap CI 写入报告。
- [x] holdout 离线抽取门控诊断（阈值 0.40 不在 holdout 上重调）：31/35 有回答，9/15 拒答。
- [x] 回答层评测 harness：`answer_eval.py` + `scripts/run_answer_eval.py`（DeepSeek answer + LLM judge: correct / citations_support / refusal / latency / tokens）。编写时尚未有 Key；Day 3 已补真实结果，见 DAY3_PROGRESS.md。
- [x] 3 分钟演示脚本：`docs/DEMO_SCRIPT.md`。
- [x] 测试：27 个 pytest 全部通过。
- [x] 简历更新 v4：在正式 `D:\edgu\郑增林简历.pdf` 中加入 EvidenceAgent 个人项目（2 条、真实 holdout 检索数字），技能补 RAG / 混合检索 / 重排 / 引用校验；为保持一页，删除主项目“多模态工具链”一条，并将竞赛、证书、校园经历并入教育背景。

## Holdout 检索结果（35 可回答题；这才是泛化引用）

| 模式 | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 |
|---|---:|---:|---:|---:|---:|
| BM25 | 0.771 | 0.914 | 0.862 | 0.842 | 0.839 |
| TF-IDF 向量（SVD 128d） | 0.543 | 0.857 | 0.757 | 0.682 | 0.694 |
| 混合 RRF | 0.686 | 0.914 | 0.862 | 0.800 | 0.806 |
| 混合 + 特征重排 | 0.800 | 0.914 | 0.862 | 0.855 | 0.841 |

- MRR@10：hybrid_rerank − BM25 = +0.0132；95% CI [-0.0082, +0.0456]；2 胜 2 负 31 平。CI 含 0，不能声称显著更好。
- 3 个 top5 miss：h007（SQLite check_same_thread）、h017（deprecated）、h023（路径参数可选）。h007 不在 top10。
- 对比 dev 更乐观：dev Hit@5 1.000 → holdout 0.914；只引用 holdout。

## Day 2 当时的 blocker（Day 3 已解除）

- `.env` 中 DEEPSEEK_API_KEY 仍为空，无法跑真实生成与回答层指标。
- 简历 v4 已更新且核对为 1 页；回答层数字仍待 Key，不写进简历。
- 收到 Key 后：先跑 dev（调 prompt），再跑 holdout 验证，不沾 holdout 调参。

## 下一轮步骤

1. 运行 `scripts/run_answer_eval.py --questions eval/questions.jsonl --stem answer_deepseek_v0`。
2. 检查 LLM judge 是否合理（必要的话改 prompt 后只跑 dev）。
3. 运行 holdout：`--questions eval/test_questions.v0.jsonl --stem answer_deepseek_holdout_v0`。
4. 将可靠数字写入 README、作品集与简历（只写 holdout + 置信区间 + 真实回答层指标）。
