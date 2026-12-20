# AUTOPILOT_STATE

updated: 2026-12-20 15:36 +08:00

## 当前状态

- HEAD: c5d476e（main == origin/main；本轮 state 记录随后另提交）
- GitHub：https://github.com/zhengzenglin51-commits/EvidenceAgent （public）
- 最新：v0.4 有界 search_docs tool loop 已实现（默认关闭）+ 离线验证；**真实 LLM 对比未跑，无 loop 指标**（本轮无付费调用）。报告：`eval/reports/tool_loop_v0.md`。
- Tests: 34 passed (27 + 7 tool-loop). 既有口径未改：holdout 32/35 correct, 15/15 refusal, primary citation 33/33, second judge 32/33。
- 本文件所在 repo 的 `docs/AUTOPILOT.md` 是操作协议。
- 新调度：`schedule-526c1565-7d94-407a-b553-8e77882ba870`，active，`new_once` 专用会话，首次 2026-12-20 15:30 CST，之后每 30 分钟。旧已完成的 GitHub 发布巡检 `schedule-e452f16f-a0e8-48e9-baca-f12808f07f49` 仍是 paused，不参与本轮。

## 候选队列状态

- [~] 有界 tool loop（v0.4）— 实现 + 离线验证完成；待真实 LLM 的 dev→holdout 对比（本轮无付费调用）
- [ ] 真实 embedding / cross-encoder A/B
- [ ] LLM judge 人工抽检表（不可冒充人工完成）
- [ ] 扩 holdout
- [ ] GitHub CI / 工程卫生
- [ ] 作品集/手册与 README 的过期口径清理
- [ ] 成本/延迟口径记录

## 自动推进日志

- 2026-12-20 15:22 — 建立此自动推进状态并创建 30 分钟调度；第一次计划 15:30。自动推进尚未执行第一轮。
- 2026-12-20 15:30–15:36 — 第 1 轮：实现 opt-in 有界 `search_docs` tool loop（v0.4，默认关闭）：最多 2 轮检索 → LLM 按缺口改写 query → 第 2 次 search_docs → 证据去重合并 ≤10 条 → 复用引用校验；trace 新增 `tool_loop_decision` 与 `round`；CLI `--tool-loop`、API `tool_loop`、eval `--tool-loop`。验证：pytest **34 passed**（27+7）；离线重算 holdout 4 模式检索 summary 一致；extractive holdout 50 行逐行一致；oracle rewrite 探针 3/3 gold→rank 1（仅上限，不是成绩）；`deepseek` 对比未跑（无付费调用，不造数）。commit `c5d476e` 已 push，`git ls-remote` == HEAD。微信“文件传输助手”已发并截图确认（15:35），窗口已切回原聊天。下一步：真实 LLM 的 loop dev→holdout 对比（需要 API 预算许可），或候选 #2。

- 2026-12-20 15:40（主会话）— 补充授权口径：可使用现有 `.env` 的 DeepSeek key 做小规模本项目评测；不购买新服务、不进行大额支出。
