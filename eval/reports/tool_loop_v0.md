# EvidenceAgent — 有界 `search_docs` tool loop（v0.4 实验）

- 日期：2026-12-20（15:30 离线验证；16:00 真实 DeepSeek dev→holdout 首轮对比）
- 状态：**已实现 + 离线验证 + 真实 LLM dev→holdout 单次对比 + deepseek-reasoner 第二评审**
- 相关：`src/evidence_agent/answer.py`（`tool_loop=True`）、`tests/test_answer.py`、`scripts/run_tool_loop_probe.py`
- 原始结果：`eval/reports/answer_deepseek_tool_loop_dev_v0.{json,md}` · `eval/reports/answer_deepseek_tool_loop_holdout_v0.{json,md}`

> 这是 **opt-in 实验**的独立报告。默认单轮路径与既有主结果（holdout 32/35 等）没有改。下面「真实 LLM 对比」是同一个 `deepseek-chat` LLM judge 的**单次**结果，不是人工金标，也**不显著**；不能把 34/35 当成稳定泛化结论。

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

## 真实 LLM 对比（2026-12-20 16:00，本轮）

同一 `deepseek-chat`、同一 rubric、temperature 0、**单次运行**，没有人工复核（第二评审见下）。prompt/实现对 dev 与 holdout 相同（dev 结果出来后未改）。

### Holdout（35 可回答 + 15 不可回答，锁定题集）

| 指标 | 默认单轮（主结果，沿用已存报告） | tool_loop=True（本轮） |
|---|---:|---:|
| 回答正确（35 可回答为分母） | 32/35 = 91.4% | **34/35 = 97.1%** |
| 有作答 | 33/35 = 94.3% | 35/35 = 100% |
| 已作答中正确 | 32/33 = 97.0% | 34/35 = 97.1% |
| 不可回答拒答 | 15/15 = 100% | 15/15 = 100% |
| 被引证据支持（已作答） | 33/33 = 100% | **34/35 = 97.1%** |
| answer tokens | 65,906 | 111,125（+68.6%） |
| judge tokens | 29,106 | 31,816 |
| 延迟 P50 / P95（ms） | 786.6 / 1549.0 | 1080.4 / 1691.6 |

### Dev（调试用，不作泛化数字）

| 指标 | 默认单轮 | tool_loop=True |
|---|---:|---:|
| 回答正确（35 可回答） | 34/35 = 97.1% | 35/35 = 100% |
| 有作答 | 35/35 | 35/35 |
| 不可回答拒答 | 15/15 | 15/15 |
| 被引证据支持（已作答） | 35/35 | 35/35 |
| answer tokens | 65,311 | 109,524（+67.7%） |
| judge tokens | 33,206 | 34,648 |
| 延迟 P50 / P95（ms） | 846.8 / 1850.5 | 1042.5 / 2421.9 |

### 变化来自哪里

- Holdout：**只有 h007、h017** 在可回答题中触发第 2 轮，均由「拒答」变为 judged correct：
  - h007 改写：`SQLite check_same_thread False 多线程 FastAPI 每个请求不同线程` → 找回 `sql-databases::008`（baseline top10 未见）；
  - h017 改写：`路径操作装饰器 deprecated 参数 标记已弃用` → 找回 `path-operation-configuration::008`（baseline rank 7）。
- h023 仍为 incorrect（第 1 轮就作答，未触发第 2 轮），且 `citations_support` 从 true 变 false（新答案更武断地写「给它加默认值（如 = None）才是让参数非必填的方式」，引用只支持查询参数）→ 这就是引用支持 33/33 → 34/35 的来源。
- Dev：唯一变化是 q001（baseline incorrect → judged correct）；第 2 轮改写找回 `first-steps::001`，补上了 main.py 与 `uv run fastapi dev`。
- 第 2 轮触发率（可回答题）：dev 1/35、holdout 2/35；两套的 15/15 不可回答题都走了第 2 轮并仍拒答。

### 统计与成本

- Holdout 正确数 32 → 34：2 得 0 失；exact McNemar two-sided **p=0.5**（n=35，单次），**不显著**。
- 代价：holdout answer tokens 65,906 → 111,125（**+68.6%**，+45,219）；judge tokens +9.3%；P50 延迟 +37.4%；dev answer tokens +67.7%。
- 运行前粗估：按字符数放大，round-1-only ≈ 69.9k prompt tokens，最坏全 50 题都走第 2 轮 ≈ 190.9k；实际 answer tokens dev 109,524 / holdout 111,125。没有批量重试，errors=0。

### 第二评审（deepseek-reasoner，同 rubric，16:30）

`scripts/run_second_judge.py --report eval/reports/answer_deepseek_tool_loop_holdout_v0.json --stem answer_deepseek_tool_loop_holdout_judge2_v0`。

- 35 条已作答可回答样本全部复判：correct 判定 34 vs 34、**一致 35/35**，Cohen's κ=1.0；citations_support 34 vs 34、**一致 35/35**，κ=1.0；分歧 id 为空；errors=0。
- h007、h017 的第二评审都是 correct=True / citations_support=True；h023 是 False/False（与主审一致）。
- 第二评审 tokens 36,171（运行前按字符比例粗估 ≈36.2k，实际一致）；仍为同一 provider 家族的 LLM judge，不是人工金标。
- 原件：`eval/reports/answer_deepseek_tool_loop_holdout_judge2_v0.{json,md}`。

### Caveats（不能省）

- 答题和主判都是 `deepseek-chat`，temperature 0，每问单次；已补 `deepseek-reasoner` 第二评审（correct 与 citations_support 均 35/35 一致，κ=1.0），但**没有重复运行一致性**，也不是人工金标。
- holdout 未用于调 prompt/实现：loop 的 prompt 与代码在上一轮固定，dev 跑完未改即跑 holdout。但 dev 数字只用于调试，不是泛化成绩。
- 34/35 是 opt-in 变体在本 35 题上的一次观测，n 小且不显著；主结果口径仍保留默认单轮的 32/35。
- 第 2 轮只在模型自己返回 `action=search` 时触发；可回答题里触发率很低（dev 1/35、holdout 2/35）。
- 引用支持下降了 1 题（h023），不是「全面变好」；成本 +68.6% answer tokens。

## 离线验证（15:30 轮次，仍成立）

- `pytest -q`：**34 passed**（原有 27 + 新增 7）；新增覆盖：
  - 默认路径仍是 1 次 `search_docs` + 1 次 LLM 调用，trace 无 `round`/`tool_loop`；
  - 一次 rewrite → 第 2 次 `search_docs` → 去重合并 → 引用仍指回原 chunk；usage 合计；
  - 达到 2 轮后不再检索，按 insufficient 拒答并记 `search_limit_reached`；
  - loop 中坏引用仍被拒；
  - `tool_loop` 只允许 deepseek、`max_search_rounds` 只能 1–2；API `extractive + tool_loop` → 400。
- 旧评测不退化（离线重算、未改存储报告）：
  - `evaluate_retrieval` 重算 holdout：4 个模式 summary 与 `retrieval_holdout_v0.json` 全一致（hybrid_rerank Hit@5 0.914、MRR@10 0.855）；
  - `extractive` holdout 50 题重跑：`answered` / `answer` / `citation_markers` / `cited_chunk_ids` 与 `answer_extractive_holdout_v0.json` 逐行一致。

## Oracle rewrite 上限探针（**不是成绩**）

3 个 hybrid_rerank holdout top-5 miss 上，看过 miss 与参考答案后**手写**一条 rewrite，再 `search_docs` 一次：

| id | baseline gold rank (top10) | oracle rewrite | rewrite 后 gold rank (top5) |
|---|---:|---|---:|
| h007 | 未进 top10 | `check_same_thread=False 不同线程 同一个 SQLite 数据库` | 1 |
| h017 | 7 | `路径操作 弃用 deprecated 参数 API 文档` | 1 |
| h023 | 9 | `路径参数 可选 None 默认值 Path 必需` | 1 |

- 3/3 恢复 top-5 命中，只说明「如果 rewrite 理想，第二轮 `search_docs` 有救回 gold 的 headroom」；这些 query 是人类写的（oracle），**不是 LLM 生成的**。
- 复现：`python scripts/run_tool_loop_probe.py` → `eval/reports/tool_loop_oracle_probe_v0.json`。

## 复现命令

```powershell
.\.venv\Scripts\python.exe scripts\run_answer_eval.py --questions eval\questions.jsonl --stem answer_deepseek_tool_loop_dev_v0 --tool-loop
.\.venv\Scripts\python.exe scripts\run_answer_eval.py --questions eval\test_questions.v0.jsonl --stem answer_deepseek_tool_loop_holdout_v0 --tool-loop
```

## 重复运行一致性（20:30）

同配置重跑一次 holdout（`answer_deepseek_tool_loop_holdout_rep2_v0.json`，同一 `deepseek-chat` 主判，没有重跑第二评审）：

- **逐题判决一致**：correct 35/35 一致（34/35）、citations_support 35/35 一致（34/35）、answered/refused 相同；第 2 轮触发仍是 h007、h017 + 15 个不可回答题（33 题 1 轮 / 17 题 2 轮）。
- 文本不是确定的：50 条 answer 只有 22 条逐字相同、45/50 cited_chunk_ids 相同；17 条 rewrite query 中 6 条措辞不同，但 h007 两次都召回 gold。
- 第 2 次 answer tokens 110,283（−0.8%）、judge 31,344；延迟 P50/P95 1,099.2/2,562.5 ms（P95 更高，延迟会波动）。
- 只有 2 次运行、n=35，不能声称“稳定”；也不改变主口径。详见 `eval/reports/tool_loop_repeat_v0.md`。

## 还没做 / 下一步

- 重复运行一致性已做 2 次（以上）；第二评审已做；都没有人工金标。
- 研究是否收紧「按缺口触发第 2 轮」的判定（现在模型很少对可回答题主动再搜），以及 +68.6% token 的成本是否值得。
- 34/35 仍是 opt-in、单次不显著（重复一致也不等于显著）的结果；不把它写成新的主结论。
