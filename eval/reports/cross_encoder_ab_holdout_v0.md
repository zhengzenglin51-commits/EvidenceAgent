# EvidenceAgent — cross-encoder 重排 A/B（holdout，v0.6 实验）

- 日期：2026-12-20 17:30 轮次
- 模型：`BAAI/bge-reranker-base`（sentence-transformers CrossEncoder，CPU，max_length 512）
- 候选池：v0.5 `RRF(BM25, BGE-small-zh)` 的 frozen top-10（来自 `embedding_ab_holdout_v0.json`）
- 原始 JSON：`eval/reports/cross_encoder_ab_holdout_v0.json` · 脚本：`scripts/run_cross_encoder_ab.py`

> **本轮缩减协议**：完整计划是 top-30 × 两个池（2100 对）→ 17:31 启动、CPU 上 >11 分钟没有产出指标，17:42 终止。以下只有 **top-10 单池**（350 对）的结果；top-30 的结论没有测，不能说。未调参，未改默认检索。

## 协议

- 输入 35 道可回答 holdout（locked），同一 quote-derived gold；只测检索。
- 候选 = v0.5 的 `RRF(BM25, BGE)` top-10（冻结，不重新选）。
- CrossEncoder 对 `[question, chunk.retrieval_text()]` 打分，按分数排序后取重排后的 top-10 计算指标。
- 对照：现行 `hybrid_rerank`（已存储报告）和重排前的 `RRF(BM25, BGE)` top-10。

## 结果（holdout 35 道可回答题）

| 模式 | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 | Misses |
|---|---:|---:|---:|---:|---:|---:|
| 混合 + 特征重排（现行主结果） | 0.800 | 0.914 | 0.862 | 0.855 | 0.841 | 1 |
| RRF(BM25, BGE) top-10（重排前） | 0.743 | 1.000 | 0.962 | 0.852 | 0.864 | 0 |
| + bge-reranker-base 重排 top-10 | 0.629 | 0.971 | 0.943 | 0.789 | 0.821 | 0 |

### 配对比较（MRR@10，paired bootstrap 5000 次）

| 对比 | 均值差 | 95% CI | W / L / T |
|---|---:|---|---:|
| CE 重排 − hybrid_rerank | −0.0656 | [−0.1762, +0.0532] | 6 / 9 / 20 |
| CE 重排 − RRF(BM25,BGE) 重排前 | −0.0631 | [−0.1690, +0.0429] | 4 / 8 / 23 |

## 怎么读

- **本轮 cross-encoder 没有改善**：MRR 0.852→0.789、Hit@1 0.743→0.629、Hit@5 1.000→0.971、nDCG 0.864→0.821（重排前对照）。
- Hit@1 丢了 7 个、拿到 3 个；唯一掉出 top-5 的是 h007（rank 1 → 8）。h023 从 3 → 1，h018 从 3 → 1，h027 从 2 → 1。
- 对比现行 hybrid_rerank，MRR 差 −0.0656，CI 含 0（不显著），方向为负；不能声称 cross-encoder 更好，也不能用 n=35 断言它永远不好。
- 每 query CE 重排中位 2665 ms（P95 2983 ms；`ce_predict_all_35x10` 89.96 s，加载 5.48 s），比现行检索慢得多。

## 被终止的 top-30 双池尝试（不是结果）

- 预定的完整协议：`RRF(BM25,BGE)` top-30 和现行 `hybrid_rerank` top-30 两个池，共 35×30×2=2100 对。
- 17:31 启动，17:42 时 CPU 已 >11 分钟、进程仍在运行且无任何指标输出 → 手动终止（记录在 state）。**没有数字来自这次尝试。**
- 之后改为上表的 frozen top-10 单池（350 对，约 90 s）。这是事后缩减的探索性协议；未在 holdout 上调参。

## Caveats

- 同一个 35 题 locked holdout；quote-derived gold，不是人工金标。
- CE 只能重排 top-10 内的候选，不能召回 top-10 外的证据；top-30 单池重试见 `cross_encoder_top30_ab_holdout_v0.md`（MRR .757，未改善）；hybrid_rerank top-30 池 23:30 也测了（MRR .752，未改善）。
- `bge-reranker-base` 是公开预训练 cross-encoder（Hugging Face，CPU fp32，512 截断）；未做其他 reranker 或超参搜索。
- 只测检索，未跑回答层，未改默认 `hybrid_rerank`。
- 本轮有一次超时终止（top-30 双池）；该尝试不产生数字、不写成成功或失败结果。

## 复现

```powershell
.\.venv\Scripts\python.exe scripts\run_cross_encoder_ab.py
```

## 下一步

- 不再在这 35 题上继续调 cross-encoder；换 reranker/池大小要在 dev 上选，再回到 holdout 验证。
- top-30 单池重试（22:00）也**未改善**：`cross_encoder_top30_ab_holdout_v0.md`；hybrid_rerank top-30 池 23:30 也测了（MRR .752）→ 未改善（`cross_encoder_hybridpool_top30_ab_holdout_v0.md`）。
- 或回到 tool-loop 重复运行一致性 / 其他候选。
