# Cross-encoder top-30 单池重试（holdout，v0.7 实验，2026-12-20 22:00）

- 模型：`BAAI/bge-reranker-base`（CrossEncoder，CPU，max_length 512，batch 32）
- 候选池：v0.5 `RRF(BM25, BGE-small-zh)` 的 frozen top-30（本轮重建嵌入/排名；35×30=1050 对）
- 脚本：`scripts/run_cross_encoder_top30_ab.py` · 原始 JSON：`eval/reports/cross_encoder_top30_ab_holdout_v0.json`
- 对照：`baseline_hybrid_rerank`（现行主结果）、`RRF(BM25,BGE) top-10` 重排前、v0.6 top-10 CE。

> 本文件是 22:00 的 top-30 单池重试（RRF 池）；23:30 已补 hybrid_rerank top-30 池（见 `cross_encoder_hybridpool_top30_ab_holdout_v0.md`）。17:31 的 top-30 双池运行已被终止、没有产生数字。

## 结果（holdout 35 可回答题）

| 模式 | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 | Misses |
|---|---:|---:|---:|---:|---:|---:|
| 混合 + 特征重排（现行主结果） | 0.800 | 0.914 | 0.862 | 0.855 | 0.841 | 1 |
| RRF(BM25, BGE) top-10（重排前） | 0.743 | 1.000 | 0.962 | 0.852 | 0.864 | 0 |
| v0.6 CE 重排 top-10 | 0.629 | 0.971 | 0.943 | 0.789 | 0.821 | 0 |
| **v0.7 CE 重排 top-30** | **0.571** | **0.971** | **0.924** | **0.757** | **0.787** | **1** |

- top-30 池 **没有变好**：比 top-10 CE 的 MRR 还低（0.789→0.757），Hit@1 0.629→0.571，Hit@5 仍 .971，出现 1 个 miss。
- vs hybrid_rerank MRR 差 **−0.0977**，95% CI [−0.2095, +0.0243]，5 胜 11 负 19 平；vs RRF 重排前 −0.0952，CI [−0.2095, +0.0190]，4 / 10 / 21。CI 含 0（不显著），**方向为负**。
- 耗时很大：嵌入/池重建 37.96 s，CE 加载 8.24 s，CE 1050 对 **741.53 s（12.4 min）**；每 query 中位 21.2 s（P95 23.06 s）。

## Caveats

- 本文件只测了 RRF(BM25,BGE) 的 top-30 单池；23:30 已补 hybrid_rerank top-30 池（`cross_encoder_hybridpool_top30_ab_holdout_v0.md`，MRR .752，也未改善）。
- 同一 35 题 locked holdout、同一 quote-derived gold；未调参；只测检索，未跑回答层。
- n=35；CI 含 0，不能称显著变差或显著更好的结论——但没有任何改善的证据。
- 复现：`.venv\Scripts\python.exe scripts\run_cross_encoder_top30_ab.py`（CPU 约 13 min）。
