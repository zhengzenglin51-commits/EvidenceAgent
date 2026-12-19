# Day 1 Progress Log — 2026-12-19

> 这是 Day 1 快照。Day 2 新增独立 holdout 等结果见 [DAY2_PROGRESS.md](DAY2_PROGRESS.md) 和 README。

每天约 2 小时的第一个 milestone。下面区分“已实测”和“尚未做”；所有数字在独立复核后已按修正代码重跑。

## 已完成（有代码 / 有测试 / 有数据）

- [x] 固定语料：FastAPI 中文 tutorial 40 篇，commit `be154114…`，加入源清单与许可。
- [x] 展开 233 处 include → 164 个去重 docs_src 文件；40 篇文档 → 468 个标题感知 chunks（max 1100 chars）。
- [x] BM25 / 字符 n-gram TF-IDF → SVD 128 维向量 / RRF 混合 / 特征重排 四配置。
- [x] 50 道评测题初稿（35 可回答 + 15 不可回答），121 条 quote 经校验全部可匹配。
- [x] 第一份 retrieval 报告：hybrid_rerank MRR@10 0.855，BM25 0.843；Hit@5 都 1.000。差异不显著：bootstrap 95% CI [-0.071, +0.091]。
- [x] EvidenceAgent 编排：抽取基线 + DeepSeek JSON 生成模式（Mock 测试通过）；严格的引用与 JSON 结构校验。
- [x] FastAPI API（/api/ask, /api/ask/stream SSE 阶段事件）+ Web console + 首页/回答/拒答截图。
- [x] 27 个 pytest 全部通过。
- [x] 回答层评测脚本 `scripts/run_answer_eval.py` + 指标/报告（Day 1 时已单测；后于 Day 3 用真实 Key 完成，见 DAY3_PROGRESS.md）。

## 独立复核后修正（重要）

- 修复 tokenizer 对 ASCII 词重复计数：token 的 tf、doc_len 不再翻倍；全部检索指标已重跑并更新 README。
- 修复 latency 测量：vector 模式不再算无用 BM25；每条问题做 3 次并取中位数，报告写清 warm / in-process / 不含索引构建。
- DeepSeek 引用校验已改严格：`sufficient` 必须为布尔 true；`cited_evidence` 必须为合法列表；正文 `[E#]` 与 cited 必须完全一致；越界/非对象/标量均拒答。额外 6 个负例 + 1 个 mismatch 测试。
- gold mapping 限定到各题自己的 source_files；追加 paired bootstrap CI 与 win/loss。

## 还没完成（下一步）

- [ ] 设置 DEEPSEEK_API_KEY，跑真实生成；现在没有 key，所以不写“已回答多少题”或“回答准确率”。
- [ ] 拆分 dev/test；0.40 门控阈值是在初稿集上选出来的，不能算未见的成绩。
- [ ] 人工复核 50 题初稿；特别是 15 道不可回答题的公平性。
- [ ] 回答层指标：引用支持率、回答正确率、拒答准确率、token 成本。
- [ ] 排名靠后案例分析（Hit@5 全满，无完全漏检，不等于排得好）、3 分钟演示视频、简历更新。

## Day 1 dev 数字（仅 dev，非最终泛化）

- 40 docs · 468 chunks · 50 questions（35 answerable + 15 unanswerable）
- BM25: Hit@1 0.743 · Hit@5 1.000 · Recall@5 0.891 · MRR@10 0.843 · nDCG@10 0.838
- hybrid_rerank: Hit@1 0.743 · Hit@5 1.000 · Recall@5 0.911 · MRR@10 0.855 · nDCG@10 0.850
- hybrid_rerank − BM25 MRR: +0.0119，95% CI [-0.0714, +0.0905]，5胜 3负 27平 → 不显著
- extractive baseline 门控诊断：31/35 可回答有回答，7/15 不可回答拒答（同一初稿集，非 held-out）
- 27 tests passed
