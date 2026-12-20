# v2 之后的更新（2026-12-20 15:30 – 12-21 00:30）

> 作品集 v2 PDF / 面试手册 v2 PDF / HTML 是 2026-12-20 白天的快照（当天 14:17 已发文件传输助手），**没有重生成**。本文件只做口径同步：把 v2 之后自主实验的最新事实和旧说法的更正列在这里。最新权威：仓库根 [README](../../README.md) + `eval/reports/`。

## 需要改口的 4 个旧说法

1. **「没有第二评委」** → 已有 `deepseek-reasoner` 同 rubric 第二评审：默认单轮 holdout 33 条已作答，correct 一致 33/33，引用支持 32/33（唯一分歧 h023）；v0.4 tool loop 35 条：correct 与引用支持均 35/35 一致（κ=1.0）。**仍是同 provider 的 LLM-as-judge，不是人工金标。**
2. **「没有 tool loop / 没有让模型自主 function calling」** → v0.4 增加了 **opt-in** 的有界 `search_docs` tool loop（`tool_loop=True`，默认关闭）：最多 2 轮检索，模型可返回 `action=search` + 改写 query，再搜并去重合并证据（≤10 条），trace 有 `tool_loop_decision`。holdout 32/35→**34/35 correct**（h007/h017 第 2 轮救回），但 h023 引用支持由 true→false（34/35），answer tokens **+68.6%**；同一 deepseek-chat judge、单次、McNemar p=0.5 **不显著**。**默认主口径仍是单轮 32/35。**
3. **「没用预训练 embedding / cross-encoder；下一步做 A/B」** → 已做：`BAAI/bge-small-zh-v1.5` embedding-only Hit@5 **1.000（35/35）**但 MRR@10 0.713 < 0.855（hybrid_rerank）；探索性 RRF(BM25,BGE) MRR .852、nDCG .864（CI 含 0，不显著）。`BAAI/bge-reranker-base` 只重排 v0.5 frozen top-10 的缩减协议：MRR .789、Hit@1 .629、Hit@5 .971 → **无改善**；17:31 top-30 双池尝试 CPU >11 分钟无结果已终止；**后续 22:00 / 23:30 分别补测了 RRF 池与 hybrid_rerank 池的 top-30**，MRR .757 / .752，均未改善。
4. **「还没做：扩 holdout 题量」** → 新增 `eval/test_questions.holdout_b_v0.jsonl` 15 道可回答题（quote 15/15 映射 gold）；hybrid_rerank Hit@5 1.000 / MRR .900，BM25 .850，差 +.050 CI 含 0 不显著。**AI 起草、非盲测、未人工复核、不含拒答题**，不替换原 holdout。

## 其他新增（v2 里没有）

| 项 | 结果 / 状态 | 文件 |
|---|---|---|
| v0.7 LLM judge 人工抽检表 | 33 judged 抽 15（强制 h023、h033 + 13 随机 seed 20261220）；**人工栏 0/15，未人工复核** | `docs/reviews/llm_judge_spotcheck_v0.md` / `.csv` |
| v0.8 GitHub Actions | `.github/workflows/tests.yml`：Python 3.12 → `pip install -e ".[dev]"` → rebuild chunks → pytest；首次运行 **success**（run 50613687245）；README badge 有真实 run | `.github/workflows/tests.yml`、README |
| v1.0 token / 延迟口径 | 默认 holdout answer 65,906 + 主判 29,106 + 二审 33,385；tool loop 111,125（+68.6%）+ 31,816 + 36,171；延迟 786.6/1549.0 → 1080.4/1691.6 ms；**只报 token，不写价格** | `eval/reports/cost_latency_v0.md` |
| 渲染 bug 修复 | `render_report_md` 不再写死 35/50 题；新增回归测试 → **35 passed** | `src/evidence_agent/evaluation.py`、`tests/test_evaluation.py` |

## 仍未做 / 不能声称

- 没有人工逐题复核（抽检表 0/15 已填）、没有第三方金标。重复只做了两次：tool-loop 第 2 次逐题判决 35/35 一致（仍 34/35 correct、15/15 拒答、citations_support 34/35）；holdout-B 回答层第 2 次仍 14/15 correct、逐题判决 15/15 一致。只有 2 次、n=35/15，**不能声称“稳定”**；主 holdout 默认单轮未重复。
- cross-encoder 做了 top-10 缩减（MRR .789）与 top-30 双池（RRF .757 / hybrid .752）的重排 A/B，**全部未改善**；17:31 的最初双池尝试被终止无数字（与后来补测分开看）。
- v0.4 tool loop 是 opt-in 结果（首轮 34/35、McNemar p=0.5 不显著；第 2 次同配置重复逐题判决一致，answer tokens 110,283）；两次一致也不等于显著，不是新主结果。主结果口径保持默认单轮：**32/35 correct、15/15 拒答、主 judge 33/33 引用支持、第二评审 32/33、BM25 不显著**。
- holdout-B 是补充诊断（15 可回答 + 5 道不可回答；AI 起草、非盲测、未人工复核、不替换原 holdout）。21:00 回答层 14/15 correct；21:30 第二评审 14/14 一致（κ=1.0）；22:30 不可回答 5/5 拒答；23:00 回答层重复 14/15 一致。

## 20:30 之后追加（截至 2026-12-21 00:30）

| 项 | 结果 / 状态 | 文件 |
|---|---|---|
| tool-loop 第二评审（16:30） | 35 条已作答：correct 与 citations_support 均 35/35 一致（κ=1.0）；tokens 36,171 | `eval/reports/answer_deepseek_tool_loop_holdout_judge2_v0.md` |
| tool-loop 重复（20:30） | 同配置第 2 次 34/35 correct、35/35 作答、15/15 拒答、citations 34/35；逐题判决 35/35 一致；第 2 轮仍 h007/h017 | `eval/reports/tool_loop_repeat_v0.md` |
| holdout-B 回答层（21:00） | 14/15 correct（93.3%）、14/15 作答、引用支持 14/14；answer 20,067 / judge 11,387 tokens；b014 未作答（top5 只覆盖 2 个 gold 中的 1 个） | `eval/reports/answer_deepseek_holdout_b_v0.md` |
| holdout-B 第二评审（21:30） | 14 条已作答：correct 与 citations_support 均 14/14 一致（κ=1.0），tokens 12,240 | `eval/reports/answer_deepseek_holdout_b_judge2_v0.md` |
| holdout-B 不可回答 5 题（22:30） | bu001–bu005 语料外（Sentry / fastapi-pagination / i18n / TrustedHostMiddleware / Stripe webhook）→ **5/5 拒答**，tokens 6,918 | `eval/reports/holdout_b_v0.md` |
| holdout-B 重复（23:00） | 仍 14/15 correct、逐题判决 15/15 一致；answer 文本 9/15 同、cited ids 15/15 同；tokens 20,053 / 11,384 | `eval/reports/holdout_b_repeat_v0.md` |
| cross-encoder top-30 双池（22:00 / 23:30） | RRF(BM25,BGE) 池 MRR .757、hybrid_rerank 池 .752（各 1050 对）→ 都比各自对照低，未改善（CI 含 0） | `eval/reports/cross_encoder_top30_ab_holdout_v0.md` / `cross_encoder_hybridpool_top30_ab_holdout_v0.md` |
| docs 一致性回归 + CI 复核（00:00 / 00:30） | 新增 4 个 README↔report 一致性测试 → **39 passed**；main 最近 20 个 Actions runs 20/20 success（最新 run 50647519418） | `tests/test_docs_consistency.py`、`README.md` |

## 复现入口

- README 的“评测结果”与各 `eval/reports/*_v0.md`
- `eval/reports/tool_loop_v0.md` · `embedding_ab_holdout_v0.md` · `cross_encoder_ab_holdout_v0.md` · `holdout_b_v0.md` · `cost_latency_v0.md`
- `docs/reviews/llm_judge_spotcheck_v0.md`
