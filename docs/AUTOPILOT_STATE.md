# AUTOPILOT_STATE

updated: 2026-12-20 22:34 +08:00

## 当前状态

- HEAD: 6c83cbb（main == origin/main；本轮 state 记录随后另提交）
- GitHub：https://github.com/zhengzenglin51-commits/EvidenceAgent （public）
- 最新：holdout-B 不可回答 5 题（22:30）—— `eval/test_questions.holdout_b_unanswerable_v0.jsonl`（bu001–bu005：Sentry / fastapi-pagination / i18n / TrustedHostMiddleware / Stripe webhook；40 篇语料词检索 0 命中）；`validate_questions` failures 0；默认单轮 `run_answer_eval --no-judge` → **5/5 拒答**、errors 0、answer tokens 6,918、P50/P95 424.4/1203.2ms。仅 5 题、AI 起草、未人工复核、非盲测、无 judge → 不改主 holdout 15/15。
- 主口径仍默认单轮：**32/35 correct、15/15 拒答、主 judge 33/33 引用支持、第二评审 32/33、BM25 不显著**。tool-loop v0.4：34/35、重复逐题一致、第二评审一致，不显著/非主口径。holdout-B 回答层 14/15、二审 14/14 一致；holdout-B 不可回答 5/5 拒答。
- 上一轮：cross-encoder top-30 单池重试 MRR .757（未改善）；hybrid_rerank top-30 池未做。
- 候选队列 1–12 全部 [x]。仍未做：真人填 v0.7 抽检表（0/15 已填）、hybrid_rerank top-30 池 CE、holdout-B 重复运行、真声重录；人工金标仍没有。
- Tests: 35 passed. 本文件所在 repo 的 `docs/AUTOPILOT.md` 是操作协议。
- 新调度：`schedule-526c1565-7d94-407a-b553-8e77882ba870`，active，`new_once` 专用会话，每 30 分钟。旧已完成的 GitHub 发布巡检 `schedule-e452f16f-a0e8-48e9-baca-f12808f07f49` 仍是 paused。

## 候选队列状态

- [x] 有界 tool loop（v0.4）
- [x] 真实 embedding / cross-encoder A/B
- [x] LLM judge 人工抽检表（表已生成，0/15 已填；未做人工复核）
- [x] 扩 holdout — holdout-B 15 道可回答新题 + 检索复评
- [x] GitHub CI / 工程卫生 — Actions workflow success + badge
- [x] 作品集/手册与 README 的过期口径清理 — POST_V2_UPDATES + 多文件同步（v2 PDF 未改）
- [x] 成本/延迟记录 — cost_latency_v0.md/json（只报 token）
- [x] tool-loop 重复运行一致性 — 第 2 次 34/35 与逐题判决 35/35 一致
- [x] holdout-B 回答层复评 — 14/15 correct，b014 未作答
- [x] holdout-B 第二评审 — 14/14 一致（κ=1.0），tokens 12,240
- [x] cross-encoder top-30 单池重试 — MRR .757，未改善；hybrid_rerank top-30 池未做
- [x] holdout-B 不可回答 5 题 — 5/5 拒答（errors 0，tokens 6,918）
- 建议下一步：真人填 v0.7 抽检表（0/15）；holdout-B 重复运行；真声重录。

## 自动推进日志

- 2026-12-20 15:22 — 建立此自动推进状态并创建 30 分钟调度；第一次计划 15:30。
- 15:30–15:36 — 第 1 轮：opt-in 有界 search_docs tool loop v0.4；commit c5d476e；微信 15:35。
- 16:00–16:08 — 第 2 轮：tool loop 真实对比：holdout 32→34/35 correct；commit 79a84d1；微信 16:06。
- 16:30–16:35 — 第 3 轮：tool loop holdout 第二评审 35/35 一致；commit 9a756bd；微信 16:32。
- 17:00–17:08 — 第 4 轮：v0.5 embedding A/B（Hit@5 1.000 / MRR .713）；commit 2d7860d；微信 17:07。
- 17:30–17:47 — 第 5 轮：v0.6 cross-encoder 缩减 top-10 A/B（无改善）；commit 4673585；微信 17:44。
- 18:00–18:03 — 第 6 轮：v0.7 人工抽检表（15/33 judged，0/15 已填）；commit c4c07b3；微信 18:01。
- 18:30–18:35 — 第 7 轮：v0.8 GitHub CI success（run 50613687245）；commit 9d028bd,f9bca87；微信 18:33。
- 19:00–19:04 — 第 8 轮：v0.9 holdout-B 15 题 + 检索复评；修 render 模板；commit 3304a6e；微信 19:03。
- 19:30–19:33 — 第 9 轮：v1.0 成本/延迟口径；commit c56e5be；微信 19:31。
- 20:00–20:04 — 第 10 轮：v2 后口径清理；commit d90a068；微信 20:02。
- 20:30–20:35 — 第 11 轮：tool-loop 重复运行一致性；commit 2753c78；微信 20:33。
- 21:00–21:05 — 第 12 轮：holdout-B 回答层 14/15 correct；commit c9260b9；微信 21:02。
- 21:30–21:34 — 第 13 轮：holdout-B 第二评审 14/14 一致；commit 01d0e3f；微信 21:31。
- 22:00–22:18 — 第 14 轮：cross-encoder top-30 单池重试（MRR .757，未改善）；commit 7af1d1f；微信 22:15。
- 22:30–22:34 — 第 15 轮：holdout-B 不可回答 5 题。新文件 `eval/test_questions.holdout_b_unanswerable_v0.jsonl`（bu001–bu005）；语料 0 命中；validator failures 0；`run_answer_eval --no-judge` → **5/5 拒答**、errors 0、tokens 6,918、P50/P95 424.4/1203.2ms。无 judge。更新 README/holdout_b_v0.md/AUTOPILOT。35 pytest passed。commit `6c83cbb` 已 push，`git ls-remote` == HEAD。窗口从最小化由 show() 后台恢复 → 22:31 微信已发并截图确认 → 切回小瓜瓜 → UIA 最小化。
