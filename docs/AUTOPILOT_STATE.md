# AUTOPILOT_STATE

updated: 2026-12-20 23:40 +08:00

## 当前状态

- HEAD: 02ce46a（main == origin/main；本轮 state 记录随后另提交）
- GitHub：https://github.com/zhengzenglin51-commits/EvidenceAgent （public）
- 最新：cross-encoder hybrid_rerank top-30 池（23:30）—— 补完 top-30 双池的另一半：**MRR .752、Hit@1 .571、Hit@5 .971、nDCG .784、misses 1**（vs 同 pool baseline .855，−.1025 CI [−.2175,+.0213]，5/11/19）。**未改善；两个 top-30 池都测完，都 negative**（RRF 池 .757 / hybrid 池 .752）。
- 主口径仍默认单轮：**32/35 correct、15/15 拒答、主 judge 33/33 引用支持、第二评审 32/33、BM25 不显著**。tool-loop v0.4：34/35；holdout-B 回答层 14/15、重复一致、二审 14/14；holdout-B 不可回答 5/5 拒答。
- 候选队列 1–14 全部 [x]。仍未做：真人填 v0.7 抽检表（0/15 已填）、真声重录；人工金标仍没有。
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
- [x] cross-encoder top-30 单池重试 — RRF 池 MRR .757 未改善；hybrid_rerank 池 23:30 也测完（.752，未改善）
- [x] holdout-B 不可回答 5 题 — 5/5 拒答（errors 0，tokens 6,918）
- [x] holdout-B 回答层重复运行 — 14/15 一致，逐题判决 15/15 一致
- [x] cross-encoder hybrid_rerank top-30 池 — MRR .752，未改善；双池均 negative
- 建议下一步：真人填 v0.7 抽检表（0/15）；真声重录；或做一次全仓数据一致性回归。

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
- 22:00–22:18 — 第 14 轮：cross-encoder top-30 RRF 池重试（MRR .757，未改善）；commit 7af1d1f；微信 22:15。
- 22:30–22:34 — 第 15 轮：holdout-B 不可回答 5 题（5/5 拒答）；commit 6c83cbb；微信 22:31。
- 23:00–23:04 — 第 16 轮：holdout-B 回答层重复运行（14/15 一致，逐题 15/15）；commit 8c93bba；微信 23:01。
- 23:30–23:40 — 第 17 轮：cross-encoder hybrid_rerank top-30 池。pool=`retriever.search(q,'hybrid_rerank',top_k=30)`（35×30=1050 对，bge-reranker-base，CPU）：**MRR .752、Hit@1 .571、Hit@5 .971、nDCG .784、misses 1**；vs 同 pool baseline .855，−.1025 CI [−.2175,+.0213]，5/11/19. 时间：pool build 0.27s、CE load 6.42s、CE predict 287.96s、每 query 中位 8.38s。补完 top-30 双池（RRF 池 .757 + hybrid 池 .752），都 negative。更新 README/两旧报告/AUTOPILOT；35 pytest passed。commit `02ce46a` 已 push，`git ls-remote` == HEAD。窗口从最小化 `show()` → 23:37 微信已发截图确认 → 切回小瓜瓜 → UIA 最小化。
