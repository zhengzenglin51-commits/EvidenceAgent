# Cross-encoder on hybrid_rerank top-30 pool（holdout，v0.8 实验，2026-12-20 23:30）

- 模型：`BAAI/bge-reranker-base`（CrossEncoder，CPU，max_length 512，batch 32）
- 候选池：`Retriever.search(q, mode="hybrid_rerank", top_k=30)` —— 现行 feature 重排看到的同一批 30 个候选（hybrid RRF top-30 按 feature 排过序，CE 完全重新打分）
- 脚本：`scripts/run_cross_encoder_hybridpool_top30_ab.py` · JSON：`eval/reports/cross_encoder_hybridpool_top30_ab_holdout_v0.json`
- 目的：补完 "top-30 双池" 的另一半（RRF(BM25,BGE) top-30 池在 22:00 已测，未改善）。

## 结果（holdout 35 可回答题）

| 模式 | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 | Misses |
|---|---:|---:|---:|---:|---:|---:|
| 现行 feature hybrid_rerank（同 pool） | 0.800 | 0.914 | 0.862 | 0.855 | 0.841 | 1 |
| **CE 重排 hybrid_rerank top-30** | **0.571** | **0.971** | **0.924** | **0.752** | **0.784** | **1** |

- **未改善**：MRR@10 0.855→0.752（差 **−0.1025**，95% CI [−0.2175, +0.0213]，5 胜 11 负 19 平）；Hit@1 0.800→0.571、Hit@5 0.914→0.971、nDCG@10 0.841→0.784。
- CI 含 0（不显著）；方向为负。
- 耗时：池构建 0.27 s、CE load 6.42 s、CE predict 1050 对 **287.96 s**；每 query 中位 8.38 s（P95 8.58 s）。

## 结论

- 至此 **两个 top-30 池都测完**（RRF(BM25,BGE) top-30 与 hybrid_rerank top-30），都是 negative：CE MRR .757 与 .752，都低于 (或远低于) 各自对照；没有 evidence 支持 cross-encoder 提升。
- 同一 35 题 locked holdout；未调参；检索-only；没有回答层。
- caveats：n=35、CI 含 0；`bge-reranker-base` CPU fp32、512 截断；`max_length=512` 可能截断长 chunk。
