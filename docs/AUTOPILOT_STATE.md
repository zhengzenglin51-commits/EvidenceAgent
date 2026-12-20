# AUTOPILOT_STATE

updated: 2026-12-20 19:33 +08:00

## 当前状态

- HEAD: c56e5be（main == origin/main；本轮 state 记录随后另提交）
- GitHub：https://github.com/zhengzenglin51-commits/EvidenceAgent （public）
- 最新：v1.0 成本/延迟口径 —— `eval/reports/cost_latency_v0.{md,json}` + `scripts/build_cost_latency_report.py`。默认 holdout answer 65,906 / judge 29,106 / 二审 33,385 tokens，延迟 P50/P95 786.6/1549.0ms；tool loop 111,125 (+68.6%) / 31,816 / 36,171，延迟 1080.4/1691.6ms；含 prompt/completion/cache 拆分、dev、检索延迟。**只报 token，不写货币价格**。
- v0.9 holdout-B：15 新可回答题，quote 15/15 可映射 gold；hybrid_rerank Hit@5 1.000 / MRR .900，BM25 .850，差 +.050 CI 含 0 不显著；非盲测、未人工复核。修 render 模板后 **35 passed**。
- v0.8 CI：Actions tests workflow success (run 50613687245) + badge。v0.7 抽检表 15/33 judged，人工栏 0/15；v0.6 cross-encoder 缩减无改善；v0.5 embedding Hit@5 1.000/MRR .713；v0.4 tool loop holdout 34/35、第二评审 35/35 一致。**主口径仍默认单轮 32/35**。
- 既有主结果未改：32/35 correct, 15/15 refusal, 主 judge 33/33 引用支持, 第二评审 32/33, BM25 不显著。
- 本文件所在 repo 的 `docs/AUTOPILOT.md` 是操作协议。
- 新调度：`schedule-526c1565-7d94-407a-b553-8e77882ba870`，active，`new_once` 专用会话，每 30 分钟。旧已完成的 GitHub 发布巡检 `schedule-e452f16f-a0e8-48e9-baca-f12808f07f49` 仍是 paused。

## 候选队列状态

- [x] 有界 tool loop（v0.4）
- [x] 真实 embedding / cross-encoder A/B
- [x] LLM judge 人工抽检表（表已生成，0/15 已填；未做人工复核）
- [x] 扩 holdout — holdout-B 15 道可回答新题 + 检索复评
- [x] GitHub CI / 工程卫生 — Actions workflow success + badge
- [ ] 作品集/手册与 README 的过期口径清理
- [x] 成本/延迟记录 — cost_latency_v0.md/json（只报 token）
- 建议下一步：作品集/手册与 README 的过期口径清理（#6，最后一个候选）；或请真人填 v0.7 抽检表 / 重复运行一致性。

## 自动推进日志

- 2026-12-20 15:22 — 建立此自动推进状态并创建 30 分钟调度；第一次计划 15:30。
- 2026-12-20 15:30–15:36 — 第 1 轮：opt-in 有界 search_docs tool loop v0.4；34 pytest；离线旧指标一致；oracle rewrite 3/3。commit c5d476e；微信 15:35。
- 2026-12-20 15:40（主会话）— 补充授权：可用现有 .env 的 DeepSeek key 小规模评测。
- 2026-12-20 16:00–16:08 — 第 2 轮：tool loop 真实对比：dev 35/35；holdout 32→34/35 correct、35/35 answered、15/15 refusal、citation support 34/35、answer tokens +68.6%、McNemar p=0.5 不显著。commit 79a84d1；微信 16:06。
- 2026-12-20 16:30–16:35 — 第 3 轮：tool loop holdout 第二评审 deepseek-reasoner 35/35 一致（κ=1.0），tokens 36,171。commit 9a756bd；微信 16:32。
- 2026-12-20 17:00–17:08 — 第 4 轮：v0.5 embedding A/B：embedding-only Hit@5 1.000、MRR .713；RRF(BM25,BGE) MRR .852、nDCG .864。commit 2d7860d；微信 17:07。
- 2026-12-20 17:30–17:47 — 第 5 轮：v0.6 cross-encoder 缩减 A/B：MRR .852→.789、Hit@1 .743→.629、Hit@5 1.000→.971，无改善；top-30 双池尝试被终止。commit 4673585；微信 17:44。
- 2026-12-20 18:00–18:03 — 第 6 轮：v0.7 人工抽检表（15/33 judged：h023/h033 + 13 random），人工栏 0/15。commit c4c07b3；微信 18:01。
- 2026-12-20 18:30–18:35 — 第 7 轮：v0.8 GitHub CI；workflow tests.yml，首次 Actions run 50613687245 success；commit 9d028bd,f9bca87；微信 18:33。
- 2026-12-20 19:00–19:04 — 第 8 轮：v0.9 扩 holdout（15 题 b001–b015），quote 校验通过，4 模式复评；修 render_report_md 计数写死 bug → 35 passed。commit 3304a6e；微信 19:03。
- 2026-12-20 19:30–19:33 — 第 9 轮：v1.0 成本/延迟口径。`scripts/build_cost_latency_report.py` 从已存报告汇总并写 `eval/reports/cost_latency_v0.json` + `.md`（token 定义、prompt/completion/cache 拆分、dev、检索层延迟）。默认 holdout answer 65,906（题均 1318.1）/ judge 29,106（33 判，882.0/判）/ 二审 33,385；tool loop 111,125（+68.6%，题均 2222.5）/ 31,816 / 36,171；延迟 P50/P95 786.6/1549.0 → 1080.4/1691.6 ms；命中 prompt cache hit 17,152（tool loop）。**只报 token，不写货币价格**。35 pytest passed。commit `c56e5be` 已 push，`git ls-remote` == HEAD。微信 19:31 已发并截图确认，窗口切回原聊天（小瓜瓜）。
