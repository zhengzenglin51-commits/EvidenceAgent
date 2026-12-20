# EvidenceAgent — 回答层 token / 延迟口径（v1.0 记录，2026-12-20）

来源：已保存的回答层评测报告（`eval/reports/answer_deepseek*.json`、`answer_extractive_holdout_v0.json`）和 `eval/reports/cost_latency_v0.json`；由 `scripts/build_cost_latency_report.py` 汇总。

## 口径（先看定义）

- `total_answer_tokens`：一次 run 中 50 题的 `model_usage.total_tokens` 之和，**只有回答模型**（`deepseek-chat`），含 prompt + completion；含拒答题；tool loop 的多次调用按 `model_usage` 已合计。
- `total_judge_tokens`：只对 `answerable=true` 且 `answered=true` 的题跑 judge，`judge.usage.total_tokens` 之和。
- 第二评审 tokens 来自 `answer_deepseek*_judge2_v0.json` 的 `summary.second_judge_tokens`（`deepseek-reasoner`，仅已作答可回答题）。
- **不折算货币**：不写价格/￥/$；价格随供应商和缓存策略变化。这里只报 token 数和请求延迟。
- 延迟是单机端到端 `latency_ms`（`EvidenceAgent.answer`：检索 + 模型请求）；会随网络/机器波动。检索侧另有 stored p50/p95。

## Holdout 回答层 token（35 可回答 + 15 不可回答，n=50）

| 运行 | answer tokens（总） | prompt | completion | 题均 answer | 已作答题均 answer | judge tokens | judge 题均 | 第二评审 tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 默认单轮 holdout（主结果 32/35） | 65,906 | 61,308 | 4,598 | 1,318.1 | 1,997.2（33 作答） | 29,106（33 判） | 882.0 | 33,385（33 判） |
| tool loop holdout（34/35） | 111,125 | 104,882 | 6,243 | 2,222.5 | 3,175.0（35 作答） | 31,816（35 判） | 909.0 | 36,171（35 判） |

- tool loop answer tokens **+45,219 = +68.6%**；answer+主judge 合计 95,012 → 142,941（+50.4%）；再加第二评审 128,397 → 179,112（+39.5%）。
- tool loop 的 prompt tokens 里 `prompt_cache_hit_tokens` 17,152、miss 87,730（报告原值）；默认单轮 cache hit 0。**这不改变只报 token 的口径**，不据此猜价格。
- dev（调试，不作泛化）：默认单轮 65,311 answer tokens；tool loop 109,524（+67.7%）；judge 33,206 vs 34,648。

## 回答延迟（单次运行，毫秒，端到端：检索 + 模型请求；非重复压测）

| 运行 | P50 | P95 | mean | max |
|---|---:|---:|---:|---:|
| 默认单轮 holdout | 786.6 | 1,549.0 | 830.7 | 1,586.3 |
| tool loop holdout | 1,080.4 | 1,691.6 | 1,100.6 | 1,784.3 |
| 默认单轮 dev | 846.8 | 1,850.5 | 929.1 | 2,858.6 |
| tool loop dev | 1,042.5 | 2,421.9 | 1,168.5 | 2,662.6 |
| extractive 离线基线 holdout（无 LLM 回答） | 27.8 | 43.5 | 28.0 | 57.4 |

- 相对默认单轮，tool loop holdout P50 +37.4%、P95 +9.2%；dev P50 +23.1%、P95 +30.9%。只作观测，不把延迟差当稳定结论。
- 检索层独立计时（`retrieval_holdout_v0.json` 的每问 3 次中位，ms）：BM25 1.17 / 2.04；TF-IDF 向量 4.21 / 4.50；混合 RRF 5.90 / 6.62；混合+特征重排 5.98 / 6.60（P50 / P95）。不含索引构建（约 1.5 s）。

## 成本口径的 caveats

- token 统计来自存储报告，未重新调用 API；数字与 README 的主表一致（65,906 / 29,106 / 111,125 / 31,816 等）。
- 主 judge / 第二评审都是 LLM-as-judge，不是人工复核；token 不代表质量。没有价格估算、没有按 token 折算人民币或美元。
- 延迟只是一次运行的单机数字，网络和状态会波动；不能当作 SLA。

## 复现

```powershell
.\.venv\Scripts\python.exe scripts\build_cost_latency_report.py
```
