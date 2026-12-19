# Day 3 Progress Log — 2026-12-19

> 本轮的关键：本地 `.env` 已填入 `DEEPSEEK_API_KEY`（密钥未打印），成功用真实 `deepseek-chat` 完成 dev + holdout 回答层评测。

## 完成

- [x] Key 连通性检查：DeepSeek JSON mode 正常；单题真实回答 + 引用校验通过。
- [x] **dev 回答层**：35/35 可回答题有作答；34/35 正确（97.1%，LLM judge）；15/15 不可回答拒答；35/35 引用支持；P50 846.8 ms / P95 1850.5 ms；总 answer tokens 65,311，judge tokens 33,206。
- [x] **holdout 回答层（正式引用）**：33/35 有作答（94.3%）；32/35 正确（91.4%）；among answered 32/33（97.0%）；15/15 不可回答拒答（100%）；33/33 引用支持（100%）；P50 786.6 ms / P95 1549.0 ms；总 answer tokens 65,906，judge tokens 29,106。
- [x] holdout 同 judge 离线抽取基线：正确 11/35（31.4%），among answered 11/31（35.5%），拒答 9/15（60%），引用支持 24/31（77.4%）。
- [x] 失败归因：3 个可回答题失败全部对应 3 个 retrieval top-5 miss（h007/h017 被拒答；h023 被判不完整/错误）；32 个 top-5 命中的可回答题 32/32 correct。
- [x] Wilson 95% CI：32/35 = 77.6–97.0%；33/33 引用支持 = 89.6–100%；15/15 拒答 = 79.6–100%。
- [x] 独立只读复核 33 条 judged：31 条无争议；h033 边界偏宽，严格可降为 31/33（88.6%）；未发现明确错判。
- [x] 更新 README、answer eval reports；更新正式简历 v5：加入真实回答层指标（32/35、91.4%、15/15、33/33、LLM judge）；1 页，A4。

## 必须保留的 caveat

- LLM-as-judge 与作答是同一个 `deepseek-chat` endpoint、temperature 0、每问单次；没有人工逐题复核/第二评委/一致性指标。
- 回答“正确”指与作者写的 reference_answer 语义一致（reference 也是 AI 初稿），不是客观真值。
- citations_support 只判被引 excerpt 是否支持关键事实，不评引用最优/完整；且只覆盖 33 条作答样本。
- 分母优先报 35 道可回答；96.97% 是 among answered，不能叫总体准确率。

## 可选后续

- 人工抽检 judge / 第二评委一致性。
- 录制 3 分钟视频（脚本 docs/DEMO_SCRIPT.md 需用 DeepSeek 版更新）。
- 扩大 held-out 题量；改善检索 top-5 miss。
