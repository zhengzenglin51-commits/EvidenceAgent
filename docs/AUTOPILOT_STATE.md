# AUTOPILOT_STATE

updated: 2026-12-20 18:03 +08:00

## 当前状态

- HEAD: c4c07b3（main == origin/main；本轮 state 记录随后另提交）
- GitHub：https://github.com/zhengzenglin51-commits/EvidenceAgent （public）
- 最新：v0.7 LLM judge 人工抽检表已生成：`docs/reviews/llm_judge_spotcheck_v0.{md,csv}`（15/33 judged：h023、h033 强制 + 13 条固定种子随机；含 question / reference / answer / 引用 excerpt / 主审+二审决定）。**人工栏 0/15 已填，未人工复核，不能称人工金标**。
- v0.6 cross-encoder 重排 A/B（缩减 top-10）：MRR .789（< .852 前值 / .855 现行）、Hit@1 .629、Hit@5 .971 → 无改善；top-30 双池尝试被终止无数字。
- v0.5 embedding A/B：BGE-small-zh embedding-only Hit@5 1.000 / MRR .713；探索性 RRF(BM25,BGE) MRR .852、nDCG .864（CI 含 0）。
- v0.4 tool loop（opt-in，单次）：holdout 32→34/35 correct、35/35 answered、15/15 refusal、citation support 33/33→34/35、answer tokens +68.6%、dev 35/35、第二评审 35/35 一致。**主口径仍是默认单轮 32/35**。
- Tests: 34 passed (27 + 7 tool-loop). 既有主结果未改：32/35 correct, 15/15 refusal, 主 judge 33/33 引用支持, 第二评审 32/33, BM25 不显著。
- 本文件所在 repo 的 `docs/AUTOPILOT.md` 是操作协议。
- 新调度：`schedule-526c1565-7d94-407a-b553-8e77882ba870`，active，`new_once` 专用会话，每 30 分钟。旧已完成的 GitHub 发布巡检 `schedule-e452f16f-a0e8-48e9-baca-f12808f07f49` 仍是 paused。

## 候选队列状态

- [x] 有界 tool loop（v0.4）— 实现 + 离线验证 + 真实 dev→holdout 首轮对比 + deepseek-reasoner 第二评审 35/35 一致
- [x] 真实 embedding / cross-encoder A/B — v0.5 embedding（未改默认）；v0.6 cross-encoder 缩减协议（无改善；top-30 未测）
- [x] LLM judge 人工抽检表 — 表已生成（0/15 已填）；**未做人工复核**
- [ ] 扩 holdout
- [ ] GitHub CI / 工程卫生
- [ ] 作品集/手册与 README 的过期口径清理
- [ ] 成本/延迟口径记录
- 建议下一步：需要真人填 v0.7 抽检表并 commit（不能代填）；或 tool-loop 重复运行一致性；或候选 #4/#5。

## 自动推进日志

- 2026-12-20 15:22 — 建立此自动推进状态并创建 30 分钟调度；第一次计划 15:30。
- 2026-12-20 15:30–15:36 — 第 1 轮：实现 opt-in 有界 `search_docs` tool loop v0.4（默认关闭）；34 pytest（27+7）；离线验证旧检索/抽取基线一致；oracle rewrite 3/3（不是成绩）。commit `c5d476e`；微信 15:35 确认。
- 2026-12-20 15:40（主会话）— 补充授权口径：可用现有 `.env` 的 DeepSeek key 小规模评测。
- 2026-12-20 16:00–16:08 — 第 2 轮：tool loop 真实对比。dev 34→35/35；holdout 32→34/35 correct（h007/h017 第2轮救回）、35/35 answered、15/15 refusal、citation support 33/33→34/35（h023 降）、answer tokens +68.6%、McNemar p=0.5 不显著。commit `79a84d1`；微信 16:06 确认。
- 2026-12-20 16:30–16:35 — 第 3 轮：tool loop holdout 第二评审 deepseek-reasoner，35/35 一致（correct 34、citations_support 34、κ=1.0），tokens 36,171。commit `9a756bd`；微信 16:32 确认。
- 2026-12-20 17:00–17:08 — 第 4 轮：v0.5 embedding A/B（BAAI/bge-small-zh-v1.5）：embedding-only Hit@5 1.000、MRR .713；RRF(BM25,BGE) MRR .852、nDCG .864（CI 含 0）。commit `2d7860d`；微信 17:07 确认。
- 2026-12-20 17:30–17:47 — 第 5 轮：v0.6 cross-encoder 缩减 A/B（bge-reranker-base 重排 frozen top-10）：MRR .852→.789、Hit@1 .743→.629、Hit@5 1.000→.971，无改善；top-30 双池 17:31 启动→17:42 无指标被 job_kill 终止。commit `4673585`；微信 17:44 确认。
- 2026-12-20 18:00–18:03 — 第 6 轮：v0.7 人工抽检表。`scripts/build_llm_judge_spotcheck.py` 生成 `docs/reviews/llm_judge_spotcheck_v0.csv`（UTF-8 BOM，15 行）+ `.md`（说明+抽样+rubric）。抽样 33→15：h023（主审 support=true、二审=false 的唯一分歧，两审 correct=false）、h033（边界偏宽）强制 + `random.Random(20261220).sample(31,13)` → h001,h003,h004,h009,h011,h013,h014,h020,h021,h022,h030,h032,h035。CSV 有 question/reference/answer/引用 excerpt/主审+二审决定，`human_correct`/`human_citations_support`/`human_notes`/`reviewer`/`reviewed_at` 全空 → **人工已填 0/15，不能称人工复核**。34 pytest passed。commit `c4c07b3` 已 push，`git ls-remote` == HEAD。微信 18:01 已发并截图确认，窗口切回原聊天（小瓜瓜）。
