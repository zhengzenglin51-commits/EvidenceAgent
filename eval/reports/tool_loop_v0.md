# EvidenceAgent — 有界 `search_docs` tool loop（v0.4 实验）

- 日期：2026-12-20
- 状态：**已实现 + 离线验证；真实 LLM 对比尚未跑（本轮没有付费 API 调用）**
- 相关：`src/evidence_agent/answer.py`（`tool_loop=True`）、`tests/test_answer.py`、`scripts/run_tool_loop_probe.py`

> 这份文档记录 v0.4 的开关、边界、trace 和离线验证。它不是一张成绩表：下面的 oracle 探针是手写 query 的上限检查，不是模型成绩，不能写进 README 主结果。

## 开关（opt-in，默认关闭）

| 入口 | 用法 |
|---|---|
| Python | `EvidenceAgent(retriever, mode="deepseek", llm=..., tool_loop=True)`（`max_search_rounds` 只允许 1–2，默认 2） |
| CLI | `evidence-agent ask "..." --mode deepseek --tool-loop` |
| API | `POST /api/ask`，body 加 `"tool_loop": true`（仅 `deepseek` 模式；否则 400） |
| 评测脚本 | `python scripts/run_answer_eval.py --tool-loop --questions ... --stem ...` |

`tool_loop=False`（默认）完全走原来的单轮 `search → generate → validate`，prompt、schema、trace 不变。

## 循环（最多 2 轮检索）

1. round 1：`search_docs(question)` → top-5 证据 `[E1]…[E5]`。
2. LLM 读证据后只回 JSON：
   - `{"action":"search","query":"<按缺口改写的 query>","reason":"缺什么"}` → 进入第 2 轮；
   - `{"action":"answer", "sufficient":…, "answer":…, "cited_evidence":…}` → 直接最终答案。
3. round 2：`search_docs(rewrite)` → 新结果按 `chunk_id` 去重追加到原证据（总数 ≤10）→ 重新编号 `[E1]…[Ek]` → LLM 最终作答。
4. round 2 后检索次数用尽：必须给最终 JSON；若仍返回 `action=search`，按 insufficient 拒答，`citation_validation.reasons` 记 `search_limit_reached`。
5. 最终答案走与默认路径**同一套** `_validate_deepseek_payload`：`sufficient=true`、`cited_evidence` 合法、正文 `[E#]` 与 `cited_evidence` 一致，否则拒答。

## trace 与结果字段

- 默认：`retrieve → generate → validate`（不变）。
- `tool_loop=True`：`retrieve(round=1) → tool_loop_decision → retrieve(round=2) → generate → validate`；第二轮 retrieve 的 `input.query` 是改写后的 query。
- `result["tool_loop"] = {"enabled": true, "search_rounds": 2, "max_search_rounds": 2, "rewritten_queries": [...]}`。
- `model_usage` 是循环内所有 LLM 调用的 token 合计（2 次调用就相加）。

## 离线验证（本轮实际跑过的）

- `pytest -q`：**34 passed**（原有 27 + 新增 7）；新增覆盖：
  - 默认路径仍是 1 次 `search_docs` + 1 次 LLM 调用，trace 无 `round`/`tool_loop`；
  - 一次 rewrite → 第 2 次 `search_docs` → 去重合并 → 引用仍指回原 chunk；usage 合计；
  - 达到 2 轮后不再检索，按 insufficient 拒答并记 `search_limit_reached`；
  - loop 中坏引用仍被拒；
  - `tool_loop` 只允许 deepseek、`max_search_rounds` 只能 1–2；API `extractive + tool_loop` → 400。
- 旧评测不退化（离线重算、未改存储报告）：
  - `evaluate_retrieval` 重算 holdout：4 个模式 summary 与 `retrieval_holdout_v0.json` 全一致（hybrid_rerank Hit@5 0.914、MRR@10 0.855）；
  - `extractive` holdout 50 题重跑：`answered` / `answer` / `citation_markers` / `cited_chunk_ids` 与 `answer_extractive_holdout_v0.json` 逐行一致；
  - `deepseek` 的旧评测没有重跑（需要真实 API 调用，本轮不做付费调用）；重构后默认路径的 prompt 与校验逻辑未变，由原有 27 条测试 + 新回归断言覆盖。

## Oracle rewrite 上限探针（**不是成绩**）

3 个 hybrid_rerank holdout top-5 miss 上，看过 miss 与参考答案后**手写**一条 rewrite，再 `search_docs` 一次：

| id | baseline gold rank (top10) | oracle rewrite | rewrite 后 gold rank (top5) |
|---|---:|---|---:|
| h007 | 未进 top10 | `check_same_thread=False 不同线程 同一个 SQLite 数据库` | 1 |
| h017 | 7 | `路径操作 弃用 deprecated 参数 API 文档` | 1 |
| h023 | 9 | `路径参数 可选 None 默认值 Path 必需` | 1 |

- 3/3 恢复 top-5 命中，只说明「如果 rewrite 理想，第二轮 `search_docs` 有救回 gold 的 headroom」。
- 这些 query 是人类看到答案后写的（oracle），**不是 LLM 生成的**，不能声称 tool loop 提升了指标，也不能写成 35/35。
- 复现：`python scripts/run_tool_loop_probe.py` → `eval/reports/tool_loop_oracle_probe_v0.json`。

## 还没做 / 下一步

- 没有真实 `deepseek-chat` 的 tool-loop dev/holdout 对比：目前 **没有任何 loop 的准确率/Hit@5/成本数字**。
- 下一步（需要一次真实 API 运行）先用 dev 试：`python scripts/run_answer_eval.py --tool-loop --questions eval/questions.jsonl --stem answer_deepseek_tool_loop_dev_v0`，确认 trace、成本（多一次 LLM 调用/token）与错误后再决定是否跑 holdout；跑完才有资格写对比。
