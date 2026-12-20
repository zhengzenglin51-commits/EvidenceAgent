# AUTOPILOT_STATE

updated: 2026-12-20 21:05 +08:00

## 当前状态

- HEAD: c9260b9（main == origin/main；本轮 state 记录随后另提交）
- GitHub：https://github.com/zhengzenglin51-commits/EvidenceAgent （public）
- 最新：holdout-B 回答层复评（21:00，默认单轮，deepseek-chat judge）：**14/15 correct（93.3%）**、14/15 作答、among answered 14/14、citations_support 14/14；answer 20,067 / judge 11,387 tokens；P50/P95 681.7/1185.0ms。唯一未作答 **b014**：gold 2 个 chunk（`query-params-str-validations::019`、`::020`），top5 只命中 `::020` → 证据不足拒答。同 judge、单次、无第二评审/重复、非盲测、未人工复核；**不改主口径**。
- 上一轮：tool-loop 重复运行一致性（20:30）—— 第 2 次仍 34/35 correct、35/35 作答、15/15 拒答、citation support 34/35；逐题判决 35/35 一致、第 2 轮仍 h007/h017；answer tokens 110,283；22/50 answer 逐字同。仅 2 次、n=35，不能称稳定；未重跑二审。
- 主口径仍默认单轮：**32/35 correct、15/15 拒答、主 judge 33/33 引用支持、第二评审 32/33、BM25 不显著**。
- 候选队列 1–9 全部 [x]。仍未做：真人填 v0.7 抽检表（0/15 已填）、cross-encoder top-30 双池完整 A/B、holdout-B 不可回答题/第二评审/重复、真声重录；人工金标仍没有。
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
- 建议下一步：真人填 v0.7 抽检表（0/15）；cross-encoder top-30 双池重试；holdout-B 的不可回答题/第二评审/重复；新题回答层已经跑过。

## 自动推进日志

- 2026-12-20 15:22 — 建立此自动推进状态并创建 30 分钟调度；第一次计划 15:30。
- 15:30–15:36 — 第 1 轮：opt-in 有界 search_docs tool loop v0.4；34 pytest；离线旧指标一致；oracle rewrite 3/3。commit c5d476e；微信 15:35。
- 15:40（主会话）— 补充授权：可用现有 .env 的 DeepSeek key 小规模评测。
- 16:00–16:08 — 第 2 轮：tool loop 真实对比：dev 35/35；holdout 32→34/35 correct、35/35 answered、15/15 refusal、citation support 34/35、answer tokens +68.6%、McNemar p=0.5 不显著。commit 79a84d1；微信 16:06。
- 16:30–16:35 — 第 3 轮：tool loop holdout 第二评审 deepseek-reasoner 35/35 一致（κ=1.0），tokens 36,171。commit 9a756bd；微信 16:32。
- 17:00–17:08 — 第 4 轮：v0.5 embedding A/B：embedding-only Hit@5 1.000、MRR .713；RRF(BM25,BGE) MRR .852、nDCG .864。commit 2d7860d；微信 17:07。
- 17:30–17:47 — 第 5 轮：v0.6 cross-encoder 缩减 A/B：MRR .852→.789、Hit@1 .743→.629、Hit@5 1.000→.971，无改善；top-30 双池尝试被终止。commit 4673585；微信 17:44。
- 18:00–18:03 — 第 6 轮：v0.7 人工抽检表（15/33 judged），人工栏 0/15。commit c4c07b3；微信 18:01。
- 18:30–18:35 — 第 7 轮：v0.8 GitHub CI；workflow tests.yml，首次 Actions run 50613687245 success；commit 9d028bd,f9bca87；微信 18:33。
- 19:00–19:04 — 第 8 轮：v0.9 扩 holdout（15 题 b001–b015），quote 校验通过，4 模式复评；修 render_report_md 计数 bug → 35 passed。commit 3304a6e；微信 19:03。
- 19:30–19:33 — 第 9 轮：v1.0 成本/延迟口径；cost_latency_v0.md/json；只报 token。commit c56e5be；微信 19:31。
- 20:00–20:04 — 第 10 轮：v2 后过期口径清理（POST_V2_UPDATES 等）。commit d90a068；微信 20:02。
- 20:30–20:35 — 第 11 轮：tool-loop 重复运行一致性。第 2 次 34/35、逐题判决 35/35 一致；tokens 110,283、P50/P95 1099.2/2562.5ms。commit 2753c78；微信 20:33。
- 21:00–21:05 — 第 12 轮：holdout-B 回答层。`run_answer_eval.py --questions eval/test_questions.holdout_b_v0.jsonl --stem answer_deepseek_holdout_b_v0`（默认单轮，deepseek-chat judge）：14/15 correct、14/15 作答、among answered 14/14、citations_support 14/14；answer 20,067 / judge 11,387 tokens；P50/P95 681.7/1185.0ms；b014 拒答（gold 2 chunk、top5 只有 ::020）。同 judge、单次、无二审/重复、非盲测；不改主口径。更新 README/holdout_b_v0.md/AUTOPILOT。35 pytest passed。commit `c9260b9` 已 push，`git ls-remote` == HEAD。**窗口本轮一开始是最小化 → 用 window.show() 后台恢复 → 发完后已用 UIA Window.SetWindowVisualState('Minimized') 恢复最小化**；微信 21:02 已发并截图确认。
