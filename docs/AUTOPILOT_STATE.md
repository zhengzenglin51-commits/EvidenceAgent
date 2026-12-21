# AUTOPILOT_STATE

updated: 2026-12-21 09:06 +08:00

## 当前状态

- HEAD: f4c06e3（main == origin/main；本轮 state 记录随后另提交）
- GitHub：https://github.com/zhengzenglin51-commits/EvidenceAgent （public）
- 最新：连续第 13 轮无新候选（08:30）—— 候选队列 1–19 全部完成，无新可验证任务，未改代码、未重跑测试；git 干净，HEAD=远端 `f4c06e3`；最新 CI run **50698021943** (f4c06e3) success。仍建议：可暂停该 30 分钟调度或给新方向；需人工：真人填 v0.7 抽检表（0/15）、真声重录。
- 主口径仍默认单轮：**32/35 correct、15/15 拒答、主 judge 33/33 引用支持、第二评审 32/33、BM25 不显著**。tool-loop v0.4：34/35；holdout-B 回答层 14/15、重复一致、二审 14/14；holdout-B 不可回答 5/5 拒答；CE 两个 top-30 池均 negative。
- 候选队列 1–19 全部 [x]。仍未做/待人工：真人填 v0.7 抽检表（0/15 已填）、真声重录；人工金标仍没有。
- Tests: 42 passed. 本文件所在 repo 的 `docs/AUTOPILOT.md` 是操作协议。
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
- [x] cross-encoder top-30 双池 — RRF .757、hybrid .752，均未改善
- [x] holdout-B 不可回答 5 题 — 5/5 拒答（errors 0，tokens 6,918）
- [x] holdout-B 回答层重复运行 — 14/15 一致，逐题判决 15/15 一致
- [x] 全仓数据一致性回归 — docs consistency 4 tests → 39 passed
- [x] GitHub Actions 最新状态复核 — main 最近 20 runs 20/20 success；最新 run 50647519418 success
- [x] 作品集文档晚补 — portfolio README / POST_V2_UPDATES / INTERVIEW_QA md+html 同步 20:30 后结果
- [x] 零分母 rate 返回 null — answer_eval fix + 3 报告 metrics + 1 测试 → 40 passed
- [x] 仓库卫生回归 — repo hygiene 2 tests → 42 passed
- **当前无待做候选**：候选队列清空；需人工决定/执行：真人填 v0.7 抽检表（0/15）、真声重录。
- 建议下一步：有新任务再做；不建议重复已完成的实验或继续无目标加测试。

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
- 23:30–23:40 — 第 17 轮：cross-encoder hybrid_rerank top-30 池（MRR .752，未改善；双池完结）；commit 02ce46a；微信 23:37。
- 2026-12-21 00:00–00:05 — 第 18 轮：全仓数据一致性回归；39 passed；commit a8c4b6d；微信 00:01。
- 2026-12-21 00:30–00:36 — 第 19 轮：GitHub Actions 最新状态复核（20/20 success）；commit db95136；微信 00:31。
- 2026-12-21 01:00–01:05 — 第 20 轮：作品集文档晚补；commit bfedf62 / cb32860 / 3de0886；微信 01:01。
- 2026-12-21 01:30–01:35 — 第 21 轮：修 `summarize_answer_rows` 零分母 rate 0→None；3 报告 metrics 同步；新增测试 → 40 passed；commit 7cd5634 / 28cf950；微信 01:31。
- 2026-12-21 02:00–02:04 — 第 22 轮：仓库卫生回归；42 passed；commit e8ff8e3 / 6282ad2；微信 02:01。
- 2026-12-21 02:30–02:35 — 第 23 轮：轻量验证。候选队列 1–19 全部完成、无新可验证候选；未改代码。重跑 pytest 42 passed；CI 最新 run 50660355144（6282ad2）success。只写 state；微信 02:30 已发并截图确认→切回小瓜瓜→UIA 最小化。
- 2026-12-21 03:00–03:05 — 第 24 轮：连续第 2 轮无新候选（非技术故障）。未改代码；pytest 42 passed；CI 最新 run 50663548630（fec05f1）success。汇报中建议可暂停 30 分钟调度或给新方向，仍需人工填抽检表 0/15 / 真声重录。只写 state；微信 03:00 已发并截图确认→切回小瓜瓜→UIA 最小化。
- 2026-12-21 03:30–03:36 — 第 25 轮：连续第 3 轮无新候选；未改代码、未重跑测试；git 干净、HEAD=远端 555d3d6；最新 CI run 50666722889 success。仍建议暂停调度或给新方向；待人工项同上。只写 state；微信 03:30 已发并截图确认→切回小瓜瓜→UIA 最小化。
- 2026-12-21 04:00–04:06 — 第 26 轮：连续第 4 轮无新候选；未改代码、未重跑测试；git 干净、HEAD=远端 1bc2647；最新 CI run 50669935391 success。仍建议暂停调度或给新方向；待人工项同上。只写 state；微信 04:00 已发并截图确认→切回小瓜瓜→UIA 最小化。
- 2026-12-21 04:30–04:36 — 第 27 轮：连续第 5 轮无新候选；未改代码、未重跑测试；git 干净、HEAD=远端 be0d523；最新 CI run 50673012228 success。仍建议暂停调度或给新方向；待人工项同上。只写 state；微信 04:30 已发并截图确认→切回小瓜瓜→UIA 最小化。
- 2026-12-21 05:00–05:06 — 第 28 轮：连续第 6 轮无新候选；未改代码、未重跑测试；git 干净、HEAD=远端 1e5f705；最新 CI run 50676215853 success。仍建议暂停调度或给新方向；待人工项同上。只写 state；微信 05:00 已发并截图确认→切回小瓜瓜→UIA 最小化。
- 2026-12-21 05:30–05:36 — 第 29 轮：连续第 7 轮无新候选；未改代码、未重跑测试；git 干净、HEAD=远端 b133759；最新 CI run 50679310857 success。仍建议暂停调度或给新方向；待人工项同上。只写 state；微信 05:30 已发并截图确认→切回小瓜瓜→UIA 最小化。
- 2026-12-21 06:00–06:06 — 第 30 轮：连续第 8 轮无新候选；未改代码、未重跑测试；git 干净、HEAD=远端 eb7b6eb；最新 CI run 50682554356 success。仍建议暂停调度或给新方向；待人工项同上。只写 state；微信 06:00 已发并截图确认→切回小瓜瓜→UIA 最小化。
- 2026-12-21 06:30–07:06 — 第 31 轮：连续第 9 轮无新候选；未改代码、未重跑测试；git 干净、HEAD=远端 539e43e；最新 CI run 50685677149 success。仍建议暂停调度或给新方向；待人工项同上。只写 state；微信 06:30 已发并截图确认→切回小瓜瓜→UIA 最小化。
- 2026-12-21 07:00–07:36 — 第 32 轮：连续第 10 轮无新候选；未改代码、未重跑测试；git 干净、HEAD=远端 76fdf26；最新 CI run 50688880635 success。仍建议暂停调度或给新方向；待人工项同上。只写 state；微信 07:00 已发并截图确认→切回小瓜瓜→UIA 最小化。
- 2026-12-21 07:30–08:06 — 第 33 轮：连续第 11 轮无新候选；未改代码、未重跑测试；git 干净、HEAD=远端 c615752；最新 CI run 50691944076 success。仍建议暂停调度或给新方向；待人工项同上。只写 state；微信 07:30 已发并截图确认→切回小瓜瓜→UIA 最小化。
- 2026-12-21 08:00–08:36 — 第 34 轮：连续第 12 轮无新候选；未改代码、未重跑测试；git 干净、HEAD=远端 10baf8f；最新 CI run 50695046920 success。仍建议暂停调度或给新方向；待人工项同上。只写 state；微信 08:00 已发并截图确认→切回小瓜瓜→UIA 最小化。
- 2026-12-21 08:30–09:06 — 第 35 轮：连续第 13 轮无新候选；未改代码、未重跑测试；git 干净、HEAD=远端 f4c06e3；最新 CI run 50698021943 success。仍建议暂停调度或给新方向；待人工项同上。只写 state；微信 08:30 已发并截图确认→切回小瓜瓜→UIA 最小化。
