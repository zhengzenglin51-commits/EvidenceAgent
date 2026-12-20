# AUTOPILOT_STATE

updated: 2026-12-20 17:08 +08:00

## 当前状态

- HEAD: 2d7860d（main == origin/main；本轮 state 记录随后另提交）
- GitHub：https://github.com/zhengzenglin51-commits/EvidenceAgent （public）
- 最新：v0.5 真实预训练 embedding A/B（holdout）完成：`BAAI/bge-small-zh-v1.5` embedding-only Hit@5 **1.000（35/35）** 但 MRR@10 **0.713 < 0.855**；探索性 RRF(BM25,BGE) Hit@5 1.000、MRR@10 0.852、nDCG@10 0.864（MRR CI 含 0，不显著）。未调参、未改默认检索；**cross-encoder 未做**。
- v0.4 tool loop（opt-in，16:00 单次）：holdout **32/35→34/35 correct**（h007/h017 第 2 轮改写救回），35/35 answered，15/15 refusal，citation support 33/33→34/35（h023 降），answer tokens +68.6%；dev 34→35/35；McNemar p=0.5 不显著；deepseek-reasoner 第二评审 35/35 一致（κ=1.0）。**主口径仍是默认单轮 32/35**。
- Tests: 34 passed (27 + 7 tool-loop). 既有主结果未改：32/35 correct, 15/15 refusal, 主 judge 33/33 引用支持, 第二评审 32/33, BM25 不显著。
- 本文件所在 repo 的 `docs/AUTOPILOT.md` 是操作协议。
- 新调度：`schedule-526c1565-7d94-407a-b553-8e77882ba870`，active，`new_once` 专用会话，每 30 分钟。旧已完成的 GitHub 发布巡检 `schedule-e452f16f-a0e8-48e9-baca-f12808f07f49` 仍是 paused。

## 候选队列状态

- [x] 有界 tool loop（v0.4）— 实现 + 离线验证 + 真实 dev→holdout 首轮对比 + deepseek-reasoner 第二评审 35/35 一致（见 `eval/reports/tool_loop_v0.md`）
- [~] 真实 embedding / cross-encoder A/B — embedding A/B 完成（v0.5，`eval/reports/embedding_ab_holdout_v0.md`）；**cross-encoder 待做**
- [ ] LLM judge 人工抽检表（不可冒充人工完成）
- [ ] 扩 holdout
- [ ] GitHub CI / 工程卫生
- [ ] 作品集/手册与 README 的过期口径清理
- [ ] 成本/延迟口径记录
- 建议下一步：cross-encoder 重排 A/B（同 holdout）；或 tool-loop 重复运行一致性。

## 自动推进日志

- 2026-12-20 15:22 — 建立此自动推进状态并创建 30 分钟调度；第一次计划 15:30。自动推进尚未执行第一轮。
- 2026-12-20 15:30–15:36 — 第 1 轮：实现 opt-in 有界 `search_docs` tool loop（v0.4，默认关闭）：最多 2 轮检索 → LLM 按缺口改写 query → 第 2 次 search_docs → 证据去重合并 ≤10 条 → 复用引用校验；trace 新增 `tool_loop_decision` 与 `round`；CLI `--tool-loop`、API `tool_loop`、eval `--tool-loop`。验证：pytest **34 passed**（27+7）；离线重算 holdout 4 模式检索 summary 一致；extractive holdout 50 行逐行一致；oracle rewrite 探针 3/3 gold→rank 1（仅上限，不是成绩）；`deepseek` 对比未跑（无付费调用，不造数）。commit `c5d476e` 已 push，`git ls-remote` == HEAD。微信“文件传输助手”已发并截图确认（15:35），窗口已切回原聊天。
- 2026-12-20 15:40（主会话）— 补充授权口径：可使用现有 `.env` 的 DeepSeek key 做小规模本项目评测；不购买新服务、不进行大额支出。
- 2026-12-20 16:00–16:08 — 第 2 轮：用现有 DeepSeek key 跑 v0.4 tool loop 真实对比（先按字符粗估 token：round-1-only ≈69.9k prompt，最坏全 50 题两轮 ≈190.9k；不批量重试，errors=0）。dev：34→35/35 correct、35/35 answered、15/15 refusal、引用支持 35/35、65,311→109,524 answer tokens。holdout：32→34/35 correct、33→35 answered、15/15 refusal、引用支持 33/33→34/35（h023 `citations_support` 翻 false）、65,906→111,125 answer tokens（+68.6%）、P50 786.6→1080.4 ms。h007/h017 经第 2 轮改写救回；h023 未触发第 2 轮仍错。**单次、同一 `deepseek-chat` judge、无第二评审/重复运行、McNemar p=0.5 不显著**。commit `79a84d1` 已 push，`git ls-remote` == HEAD。微信“文件传输助手”16:06 已发并截图确认，窗口切回原聊天（小瓜瓜）。
- 2026-12-20 16:30–16:35 — 第 3 轮：补 v0.4 tool loop holdout 的 deepseek-reasoner 第二评审（同 rubric，35 条已作答；运行前按字符比例粗估 ≈36.2k tokens，实际 36,171）：correct 34 vs 34、citations_support 34 vs 34，**均 35/35 一致、Cohen's κ=1.0**、分歧 id 空、errors=0；h007/h017 二审 True/True，h023 二审 False/False。报告 `answer_deepseek_tool_loop_holdout_judge2_v0.{json,md}`；README/AUTOPILOT/`tool_loop_v0.md` 已同步第二评审口径。commit `9a756bd` 已 push，`git ls-remote` == HEAD。微信“文件传输助手”16:32 已发并截图确认，窗口切回原聊天（小瓜瓜）。下一步：重复运行一致性；或 candidate #2。
- 2026-12-20 17:00–17:08 — 第 4 轮：v0.5 真实 embedding A/B。先查：联网可用，venv 无 torch/sentence-transformers → 在 `.venv`（ignored）装 sentence-transformers 6.3.0 + torch 2.16.0+cpu，下载 BAAI/bge-small-zh-v1.5（512 维，CPU，cosine，max_seq_length 512）。同 locked holdout 35 题、同一 gold：embedding-only Hit@5 **1.000**（35/35，救回 h007/h017/h023，rank 3/2/3）、Recall@5 .924、MRR@10 .713、nDCG .756、misses 0；MRR 低于 hybrid_rerank .855（paired bootstrap −.142 CI [−.248,−.041]）。探索性 RRF(BM25,BGE)：Hit@5 1.000、MRR .852（vs .855 diff −.0025 CI [−.093,.094]，不显著）、nDCG .864。未调参、未改默认；query embed 中位 9.6ms / P95 12.7ms，468 chunks 编码 15.03s。34 pytest。commit `2d7860d` 已 push，`git ls-remote` == HEAD。微信“文件传输助手”17:07 已发并截图确认，窗口切回原聊天（小瓜瓜）。下一步：cross-encoder 重排 A/B。
