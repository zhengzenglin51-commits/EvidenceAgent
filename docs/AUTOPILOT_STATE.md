# AUTOPILOT_STATE

updated: 2026-12-20 18:35 +08:00

## 当前状态

- HEAD: f9bca87（main == origin/main；本轮 state 记录随后另提交）
- GitHub：https://github.com/zhengzenglin51-commits/EvidenceAgent （public）
- 最新：v0.8 GitHub Actions `tests` workflow 已上线并首次运行 **success**（run 50613687245，commit 9d028bd）：Python 3.12 → `pip install -e ".[dev]"` → `python -m evidence_agent.cli build` → `python -m pytest -q`（install / rebuild / pytest 步骤均 success）。README 已加真实 badge。
- 本地模拟同步骤：删除 chunks.jsonl → build 468 chunks（hash 与原来一致）→ 34 passed。
- v0.7 人工抽检表：`docs/reviews/llm_judge_spotcheck_v0.{md,csv}`，15/33 judged，**人工栏 0/15，未人工复核**。
- v0.6 cross-encoder 缩减：无改善；v0.5 embedding A/B：Hit@5 1.000、MRR .713；v0.4 tool loop：holdout 34/35、第二评审 35/35 一致。**主口径仍默认单轮 32/35**。
- Tests: 34 passed (27 + 7 tool-loop). 既有主结果未改：32/35 correct, 15/15 refusal, 主 judge 33/33 引用支持, 第二评审 32/33, BM25 不显著。
- 本文件所在 repo 的 `docs/AUTOPILOT.md` 是操作协议。
- 新调度：`schedule-526c1565-7d94-407a-b553-8e77882ba870`，active，`new_once` 专用会话，每 30 分钟。旧已完成的 GitHub 发布巡检 `schedule-e452f16f-a0e8-48e9-baca-f12808f07f49` 仍是 paused。

## 候选队列状态

- [x] 有界 tool loop（v0.4）
- [x] 真实 embedding / cross-encoder A/B
- [x] LLM judge 人工抽检表（表已生成，0/15 已填；未做人工复核）
- [ ] 扩 holdout
- [x] GitHub CI / 工程卫生 — Actions workflow 上线，首次运行 success + badge
- [ ] 作品集/手册与 README 的过期口径清理
- [ ] 成本/延迟记录
- 建议下一步：扩 holdout（候选 #4）；或成本/延迟记录（#7）；或请真人填 v0.7 抽检表。

## 自动推进日志

- 2026-12-20 15:22 — 建立此自动推进状态并创建 30 分钟调度；第一次计划 15:30。
- 2026-12-20 15:30–15:36 — 第 1 轮：opt-in 有界 `search_docs` tool loop v0.4（默认关闭）；34 pytest；离线旧指标一致；oracle rewrite 3/3（不是成绩）。commit `c5d476e`；微信 15:35 确认。
- 2026-12-20 15:40（主会话）— 补充授权：可用现有 `.env` 的 DeepSeek key 小规模评测。
- 2026-12-20 16:00–16:08 — 第 2 轮：tool loop 真实对比：dev 35/35；holdout 32→34/35 correct（h007/h017 第2轮救回）、35/35 answered、15/15 refusal、citation support 34/35、answer tokens +68.6%、McNemar p=0.5 不显著。commit `79a84d1`；微信 16:06。
- 2026-12-20 16:30–16:35 — 第 3 轮：tool loop holdout 第二评审 deepseek-reasoner 35/35 一致（κ=1.0），tokens 36,171。commit `9a756bd`；微信 16:32。
- 2026-12-20 17:00–17:08 — 第 4 轮：v0.5 embedding A/B（BAAI/bge-small-zh-v1.5）：embedding-only Hit@5 1.000、MRR .713；RRF(BM25,BGE) MRR .852、nDCG .864（CI 含 0）。commit `2d7860d`；微信 17:07。
- 2026-12-20 17:30–17:47 — 第 5 轮：v0.6 cross-encoder 缩减 A/B（bge-reranker-base 重排 frozen top-10）：MRR .852→.789、Hit@1 .743→.629、Hit@5 1.000→.971，无改善；top-30 双池尝试 CPU >11 分钟无数字被终止。commit `4673585`；微信 17:44。
- 2026-12-20 18:00–18:03 — 第 6 轮：v0.7 人工抽检表（15/33 judged：h023/h033 强制 + 13 random seed 20261220），人工栏 0/15。commit `c4c07b3`；微信 18:01。
- 2026-12-20 18:30–18:35 — 第 7 轮：v0.8 GitHub CI。新增 `.github/workflows/tests.yml`（push/PR/workflow_dispatch；ubuntu-latest，Python 3.12，pip install -e ".[dev]" → build chunks → pytest）；本地先验证 YAML、删 chunks 后 build 哈希一致、34 passed。push 后首次 Actions run 50613687245（commit 9d028bd）**completed/success**，9 步中 install / rebuild chunks / pytest 都 success。README 加真实 badge + CI 说明；commit `9d028bd`（workflow+README）与 `f9bca87`（记录 success+badge）。`git ls-remote` == HEAD。微信 18:33 已发并截图确认，窗口切回原聊天（小瓜瓜）。
