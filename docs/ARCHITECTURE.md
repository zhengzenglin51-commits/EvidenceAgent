# EvidenceAgent 架构（v0.1）

## 请求路径

```text
Browser / CLI
   │  POST /api/ask/stream  (SSE: status → evidence → answer → trace → done)
   ▼
EvidenceAgent.answer(question)
   ├─ search_docs: HybridRetriever
   │    ├─ BM25 (jieba + ASCII tokens)
   │    ├─ char n-gram TF-IDF → SVD 128d → L2 → cosine
   │    ├─ Reciprocal Rank Fusion (k=60)
   │    └─ feature rerank: 0.60 BM25_norm + 0.30 vector_norm + 0.10 heading_overlap
   ├─ top-k evidence {chunk_id, source_file, heading_path, url, text, score}
   ├─ extractive baseline  OR  DeepSeek JSON generation
   ├─ citation validation (cited_evidence 1..k, sufficient flag)
   └─ result {answered, answer, citations, evidence, trace, latency_ms}
```

## 数据构建

```text
FastAPI 中文 tutorial 40 md (pinned)
  → expand 164 `{* ... docs_src/... *}` includes
  → heading-aware parse
  → Markdown to readable plain text
  → boundary-aware window slicing (max 1100 chars, 120 overlap)
  → data/processed/chunks.jsonl (468 chunks)
```

## 评测路径

```text
dev 50 questions (35 answerable / 15 unanswerable)
  → 用来找问题、定方案；结果不当作泛化成绩
holdout 50 questions (35 / 15), authored separately after method fixed
  → 未用于调参；才是引用的最终检索数字
  → evidence_quotes normalized + matched to chunk ids (source_files restricted)
  → for each of 4 retrieval modes: top 10; 3 timing repeats per question
  → Hit@1/5, Recall@5, MRR@10, nDCG@10, P50/P95 latency, paired bootstrap CI
  → eval/reports/retrieval_v0.{json,md} (dev)
  → eval/reports/retrieval_holdout_v0.{json,md} (holdout)
```

## 设计取舍（v0.1）

- 当前机器不能直接拉取 Hugging Face 模型，也没有预训练 embedding 缓存，所以先使用完全离线的 TF-IDF+SVD 向量基线。embedding/cross-encoder 可作为后续 A/B 对比，不把未使用的模型写进 README 结论。
- 两套检索评测中 BM25 都已很强：在独立 holdout 上 hybrid_rerank 相对 BM25 的 MRR@10 高 +0.0132（95% CI [-0.0082, +0.0456]；Hit@1 0.800 vs 0.771，Hit@5 都是 0.914），不能声称显著更优。dev 上的旧数字（+0.012，CI 含 0）也指向同一结论。
- 重排是显式特征重排（可解释、可复现），不是 cross-encoder；权重 0.60/0.30/0.10 在评测前固定，未做超参搜索。
- 文档 include 通过官方 sdist 的 docs_src 补齐 164 个去重文件（233 处 include），避免问答时缺少示例代码。
- 检索全量只在内存构建（468 chunks 约 1.5s），无需外部向量数据库；若未来扩到 advanced/reference 再多，再考虑 Qdrant / pgvector。
- 不为了“Agent 味”硬上 Multi-Agent、MCP 或长期记忆；先把单 Agent 的证据、引用、校验、评测做真。
