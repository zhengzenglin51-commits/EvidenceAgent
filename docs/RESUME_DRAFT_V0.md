# 简历 v5 — EvidenceAgent 条目的证据对照（2026-12-19）

> 本文件不是简历，只是“简历上写的每个数字从哪来”的索引。正式简历：`D:\edgu\郑增林简历.pdf`（1 页）。

## 简历里实际写的 EvidenceAgent 条目

**EvidenceAgent · 可验证的 RAG 知识库问答 Agent**（个人项目）｜2026.12

- **检索与评测**：FastAPI 中文文档 40 篇 → 468 个证据块；对比 BM25、TF-IDF→SVD、RRF 混合、特征重排；自建 dev / holdout 各 50 题，holdout 上 MRR@10 0.855、Hit@1 0.800、Hit@5 0.914（BM25 0.842）。
- **回答与引用**：基于 DeepSeek 实现带 [E#] 引用的 RAG 回答、引用编号校验与拒答；holdout 上回答正确 32/35（91.4%）、拒答 15/15、引用支持 33/33（LLM judge）；提供 FastAPI API、SSE、trace 与 Web UI。

## 数字与来源

- 40 docs / 468 chunks / 233 includes→164 docs_src files：`data/processed/chunks.meta.json`、`data/raw/source_manifest.json`。
- holdout 检索：`eval/reports/retrieval_holdout_v0.{md,json}`（BM25 MRR@10 0.8417；hybrid_rerank 0.8549、Hit@1 0.8000、Hit@5 0.9143）。
- 回答层：`eval/reports/answer_deepseek_holdout_v0.{md,json}`（answer correct 32/35=0.9143；refuse 15/15；citation support 33/33；LLM judge 判 33 条作答）。
- 同 judge 基线：`eval/reports/answer_extractive_holdout_v0.{md,json}`。
- 解释：holdout 的 3 个失败与 3 个 retrieval top-5 miss 完全重合（h007/h017/h023）；top-5 命中的 32 题 32/32 判正确。

## 必须准备的面试口径

- 91.4% 是 32/35 道可回答题；其中 2 条拒答计错。**97.0% 是 among answered 32/33，不是总体准确率。**
- 这是 LLM-as-judge（同一 deepseek-chat、temperature 0、单次、非人工金标）；reference_answer 是作者/AI 初稿。可以说“LLM judge 判为正确”，不要说“人工评测准确率”。
- 独立只读复核：33 条 judged 里 31 条无争议；h033 边界偏宽，严格可降为 31/33（88.6%）；其余无明确错判。
- citations_support 100% 仅指被引 excerpt 能支持关键事实（33 条作答样本），不是引用最优/完整性，也不包括拒答。
- 检索上不能声称 rerank 显著高于 BM25（配对 bootstrap 95% CI [-0.008,+0.046]）。
- 没有/不能写：多 Agent、长期记忆、高并发、安全合规、“回答准确率 97%”。

## 一分钟口述

“我做了 EvidenceAgent，一个只依据 FastAPI 中文教程回答的知识库 Agent。固定 40 篇文档切成 468 个证据块；对比 BM25、TF-IDF→SVD、RRF 混合和特征重排。独立 holdout 上重排的 MRR@10 0.855，只比 BM25 的 0.842 高 0.013，bootstrap 的 95% CI 含 0，所以我不声称显著提升。回答层用 DeepSeek 生成带编号引用的 JSON，程序校验引用，证据不足则拒答；在 holdout 35 道可回答题上 32 道被 LLM judge 判为正确，15 道不可回答题全部拒答。这个结果是同模型 judge，不是人工金标，我也在 README 里写明。三个失败正好都是检索 top-5 miss，所以下一步是继续改检索。”
