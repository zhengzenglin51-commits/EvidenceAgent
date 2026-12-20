# EvidenceAgent — 真实预训练 embedding A/B（holdout，v0.5 实验）

- 日期：2026-12-20 17:00 轮次
- 模型：`BAAI/bge-small-zh-v1.5`（sentence-transformers 6.3.0，CPU，512 维，cosine）
- 数据：同一 locked holdout 的 35 道可回答题、同一 quote-derived gold；**未用 holdout 调任何参数**
- 原始 JSON：`eval/reports/embedding_ab_holdout_v0.json` · 脚本：`scripts/run_embedding_ab.py`

> 这是检索侧实验，不是回答准确率，也没有改默认检索模式。默认主结果仍是 hybrid_rerank：Hit@5 0.914、MRR@10 0.855、nDCG@10 0.841。

## 协议（固定后跑一次）

- 文本构造与现有 TF-IDF 相同：`Chunk.retrieval_text()`（doc_title + heading path + chunk text）。
- 向量 L2 归一化后点积 = cosine；512 维；模型 `max_seq_length=512`（长 chunk 会被截断）。
- query 不加指令前缀（加载后 `model.prompts.query` 为空）。
- 每次取 top-10；指标与 `retrieval_holdout_v0.json` 相同，gold 映射 `gold_chunks_by_question` 也相同。
- 对照：已存储的 BM25 / TF-IDF→SVD / hybrid_rerank 报告；配对 bootstrap（5000 次，seed 同现有 `paired_bootstrap_ci`）。
- **探索性**基线：`RRF(BM25, BGE)`（k=60，与现有 hybrid 的 RRF 公式一致）——先看 embedding-only 结果后加的同一集合成，未调任何权重。

## 结果（holdout 35 道可回答题）

| 模式 | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 | Misses |
|---|---:|---:|---:|---:|---:|---:|
| BM25（现行） | 0.771 | 0.914 | 0.862 | 0.842 | 0.839 | 1 |
| TF-IDF→SVD 向量（现行） | 0.543 | 0.857 | 0.757 | 0.682 | 0.694 | 1 |
| 混合 + 特征重排（现行主结果） | 0.800 | 0.914 | 0.862 | 0.855 | 0.841 | 1 |
| **BGE-small-zh embedding-only** | 0.514 | **1.000** | **0.924** | 0.713 | 0.756 | **0** |
| RRF(BM25, BGE)（探索） | 0.743 | **1.000** | **0.962** | 0.852 | **0.864** | **0** |

### 配对比较（MRR@10 差，paired bootstrap 95% CI）

| 对比 | 均值差 | 95% CI | W / L / T |
|---|---:|---|---:|
| embedding − TF-IDF 向量 | +0.0312 | [−0.0762, +0.1333] | 12 / 7 / 16 |
| embedding − hybrid_rerank | **−0.1420** | [−0.2479, −0.0405] | 5 / 11 / 19 |
| RRF(BM25, BGE) − hybrid_rerank | −0.0025 | [−0.0930, +0.0943] | 5 / 5 / 25 |

## 怎么读

- **embedding-only 的 top-5 覆盖率是 35/35（Hit@5 1.000，baseline 32/35）**：把 baseline 的 3 个 top-5 miss 全拉回 top-5——h007 rank 3、h017 rank 2、h023 rank 3（baseline 是 none / 7 / 9）。
- 但 embedding-only 的排序头更弱：Hit@1 18/35 vs 28/35，MRR@10 0.713 vs 0.855；配对 CI 全在 0 以下，**不能声称 embedding-only 胜过现行 hybrid_rerank**。相对 TF-IDF→SVD MRR +0.031，CI 含 0，也不能声称显著更好。
- **探索性 RRF(BM25, BGE)** 与现行 hybrid_rerank 的 MRR 基本持平（0.852 vs 0.855，差 −0.0025，CI 含 0，不能声称显著更优）；但 Hit@5 35/35 vs 32/35（+3，exact McNemar p=0.25，不显著）、Recall@5 0.962 vs 0.862、nDCG@10 0.864 vs 0.841 更高。值得下一轮在冻结的候选集合上试 cross-encoder。
- 没有跑 cross-encoder，也没有把 BGE 接入默认 Retriever/回答评测；这些只是检索侧观测。

## 成本 / 延迟（单机，暖模型，参考即可）

- `bge-small-zh-v1.5`：468 chunks 编码 15.03 s；模型加载 2.57 s；35 条 query 编码 0.24 s。
- 单条 query 的 embedding+点积延迟：中位 9.6 ms，P95 12.7 ms（每题 3 次进程内测量的中位）；现有 hybrid_rerank 已存储报告为 P50 5.98 / P95 6.598 ms（不是同一轮测的，仅作量级参考）。
- 依赖只在 `.venv`（忽略入 git）：`sentence-transformers==6.3.0`、`torch==2.16.0+cpu`（`--index-url https://download.pytorch.org/whl/cpu`）。

## Caveats

- 同一 35 题 holdout、quote-derived gold；不是人工金标。gold 由已有 evidence_quotes 映射，与基线相同。
- 模型、文本构造（`retrieval_text`）、余弦相似度在运行前固定；没有在 holdout 上搜索超参。**RRF(BM25, BGE) 是看完 embedding-only 结果后的探索性组合**，只报观测，不作显著性结论。
- 模型最大长度 512 token，较长的 chunk 可能截断；只测检索，未跑回答层。
- 延迟是单机 CPU 暖模型的粗测，不包含模型加载/索引构建；与既有报告数字不能逐毫秒比较。

## 复现

```powershell
.\.venv\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple sentence-transformers
.\.venv\Scripts\python.exe scripts\run_embedding_ab.py
```

## 下一步

- cross-encoder 重排（在同一 holdout、同一候选集上）——本轮未做。
- 是否把 BGE/RRF 作为可选 retrieval mode 接入并跑 dev 回答层：先另开轮次，且不要用 holdout 调权重。
