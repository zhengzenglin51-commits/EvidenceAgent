# AUTOPILOT_STATE

updated: 2026-12-20 17:47 +08:00

## 当前状态

- HEAD: 4673585（main == origin/main；本轮 state 记录随后另提交）
- GitHub：https://github.com/zhengzenglin51-commits/EvidenceAgent （public）
- 最新：v0.6 cross-encoder 重排 A/B（**缩减协议**：bge-reranker-base 只重排 v0.5 RRF(BM25,BGE) 的 frozen top-10）：MRR@10 0.852→0.789、Hit@1 0.743→0.629、Hit@5 1.000→0.971 → **本轮没有改善**。原 top-30 双池尝试 CPU >11 分钟无指标已终止（不是结果）。未调参、未改默认。
- v0.5 embedding A/B：BGE-small-zh embedding-only Hit@5 1.000 但 MRR .713 < hybrid_rerank .855；探索性 RRF(BM25,BGE) MRR .852、nDCG .864（CI 含 0，不显著）。
- v0.4 tool loop（opt-in，单次）：holdout 32→34/35 correct，35/35 answered，15/15 refusal，citation support 33/33→34/35，answer tokens +68.6%；dev 35/35；第二评审 35/35 一致。**主口径仍是默认单轮 32/35**。
- Tests: 34 passed (27 + 7 tool-loop). 既有主结果未改：32/35 correct, 15/15 refusal, 主 judge 33/33 引用支持, 第二评审 32/33, BM25 不显著。
- 本文件所在 repo 的 `docs/AUTOPILOT.md` 是操作协议。
- 新调度：`schedule-526c1565-7d94-407a-b553-8e77882ba870`，active，`new_once` 专用会话，每 30 分钟。旧已完成的 GitHub 发布巡检 `schedule-e452f16f-a0e8-48e9-baca-f12808f07f49` 仍是 paused。

## 候选队列状态

- [x] 有界 tool loop（v0.4）— 实现 + 离线验证 + 真实 dev→holdout 首轮对比 + deepseek-reasoner 第二评审 35/35 一致（见 `eval/reports/tool_loop_v0.md`）
- [x] 真实 embedding / cross-encoder A/B — embedding A/B 完成（v0.5）；cross-encoder 缩减协议 A/B 完成（v0.6，无改善；top-30 未测）
- [ ] LLM judge 人工抽检表（不可冒充人工完成）
- [ ] 扩 holdout
- [ ] GitHub CI / 工程卫生
- [ ] 作品集/手册与 README 的过期口径清理
- [ ] 成本/延迟口径记录
- 建议下一步：换 reranker/池大小要在 dev 上选再回 holdout 验证；或 tool-loop 重复运行一致性；或候选 #3。

## 自动推进日志

- 2026-12-20 15:22 — 建立此自动推进状态并创建 30 分钟调度；第一次计划 15:30。自动推进尚未执行第一轮。
- 2026-12-20 15:30–15:36 — 第 1 轮：实现 opt-in 有界 `search_docs` tool loop（v0.4，默认关闭）：最多 2 轮检索 → LLM 按缺口改写 query → 第 2 次 search_docs → 证据去重合并 ≤10 条 → 复用引用校验；trace 新增 `tool_loop_decision` 与 `round`；CLI `--tool-loop`、API `tool_loop`、eval `--tool-loop`。验证：pytest **34 passed**（27+7）；离线重算 holdout 4 模式检索 summary 一致；extractive holdout 50 行逐行一致；oracle rewrite 探针 3/3 gold→rank 1（仅上限，不是成绩）；`deepseek` 对比未跑（无付费调用，不造数）。commit `c5d476e` 已 push，`git ls-remote` == HEAD。微信“文件传输助手”已发并截图确认（15:35），窗口已切回原聊天。
- 2026-12-20 15:40（主会话）— 补充授权口径：可使用现有 `.env` 的 DeepSeek key 做小规模本项目评测；不购买新服务、不进行大额支出。
- 2026-12-20 16:00–16:08 — 第 2 轮：用现有 DeepSeek key 跑 v0.4 tool loop 真实对比。dev：34→35/35 correct、35/35 answered、15/15 refusal、引用支持 35/35、65,311→109,524 answer tokens。holdout：32→34/35 correct、33→35 answered、15/15 refusal、引用支持 33/33→34/35（h023 `citations_support` 翻 false）、65,906→111,125 answer tokens（+68.6%）、P50 786.6→1080.4 ms。h007/h017 经第 2 轮改写救回；h023 未触发第 2 轮仍错。**单次、同一 `deepseek-chat` judge、无第二评审/重复运行、McNemar p=0.5 不显著**。commit `79a84d1` 已 push。微信 16:06 确认。
- 2026-12-20 16:30–16:35 — 第 3 轮：补 v0.4 tool loop holdout 的 deepseek-reasoner 第二评审（同 rubric，35 条已作答，tokens 36,171）：correct 34 vs 34、citations_support 34 vs 34，**均 35/35 一致、κ=1.0**、分歧 0、errors=0。报告 `answer_deepseek_tool_loop_holdout_judge2_v0.*`。commit `9a756bd` 已 push。微信 16:32 确认。
- 2026-12-20 17:00–17:08 — 第 4 轮：v0.5 真实 embedding A/B。安装 sentence-transformers 6.3.0 + torch 2.16.0+cpu（.venv，ignored），BAAI/bge-small-zh-v1.5：embedding-only Hit@5 1.000（35/35，救回 h007/h017/h023 rank 3/2/3）、Recall@5 .924、MRR@10 .713、nDCG .756；MRR 低于 hybrid_rerank .855（配对 CI [−.248,−.041]）。探索性 RRF(BM25,BGE)：Hit@5 1.000、MRR .852、nDCG .864（CI 含 0）。commit `2d7860d` 已 push。微信 17:07 确认。
- 2026-12-20 17:30–17:47 — 第 5 轮：v0.6 cross-encoder 重排 A/B。先跑 top-30 × 双池（RRF(BM25,BGE) top30 与 hybrid_rerank top30，2100 对）：17:31 启动，17:42 仍无指标且 CPU >11 分钟 → `job_kill` 终止（`pwsh-24a21f3de4e444a5` killed），**无数字**。改跑缩减协议：bge-reranker-base 重排 v0.5 RRF(BM25,BGE) frozen top-10（35×10=350 对，ce load 5.48s，predict 89.96s，每 query 中位 2665ms）：Hit@1 .629（前 .743）、Hit@5 .971（前 1.000，h007 1→8）、Recall@5 .943、MRR@10 .789（前 .852 / 现行 .855）、nDCG .821（前 .864）→ **无改善**；vs hybrid_rerank MRR 差 −.0656 CI [−.176,+.053]（不显著，方向负），vs RRF 前 −.0631 CI [−.169,+.043]。未调参、未改默认、未跑回答层。34 pytest passed。报告 `eval/reports/cross_encoder_ab_holdout_v0.md`。commit `4673585` 已 push，`git ls-remote` == HEAD。微信 17:44 确认；窗口切回原聊天（小瓜瓜）。
