# EvidenceAgent — Extractive Baseline Diagnostic v0

Offline extractive mode. **Gate behavior only; not answer accuracy and not a held-out result.**

| Metric | Value |
|---|---:|
| n_total | 50 |
| n_answerable | 35 |
| n_unanswerable | 15 |
| answerable_answered | 31 |
| answerable_coverage | 0.8857 |
| unanswerable_refused | 7 |
| unanswerable_refusal_rate | 0.4667 |
| gate_accuracy | 0.76 |
| latency_p50_ms | 10.7 |
| latency_p95_ms | 13.8 |

The 0.40 evidence-coverage gate was chosen after inspecting this same 50-question draft set. Treat as diagnostic; need a separate dev/test split later.

Extractive citation markers are derived from the same used-evidence list by construction; citation consistency is not an independent quality metric. No semantic answer accuracy was judged here.

False negatives (answerable but refused):
- q001 · 我刚装好 uv，想从零建一个最小的 FastAPI 项目并跑起来：需要执行哪些命令、把示例代码放在哪里、启动后交互式 API 文档在哪个地址？
- q011 · 我在路径操作里把 `session_id` 声明成普通参数（没有用 `Cookie`），结果它被当成了查询参数。这是为什么？
- q013 · 用户相关的数据模型为什么要拆成多个（例如输入模型、输出模型、数据库模型）？密码字段在这几个模型里分别该怎么安排？
- q026 · 我想用 FastAPI 实现 SSE 流式响应，应该使用哪个 response class，怎么在路径操作里声明？

False positives (unanswerable but not refused):
- q038 · 怎么用 `Depends` 声明可复用的依赖项，并在多个路径操作之间共享同一个 `get_db` 依赖？
- q044 · 怎么用 pytest fixture 在多个测试之间复用同一个 `TestClient` 实例？
- q045 · 如何用 pytest-asyncio 为 async 路径操作函数编写异步测试？
- q046 · 怎么用 Jinja2 模板渲染 HTML 页面，并从路径操作返回模板响应？
- q047 · 如何配置 FastAPI 的日志，例如自定义日志级别和输出格式？
- q048 · 如何在路径操作里获取客户端 IP 地址？
- q049 · 如何用 Alembic 初始化迁移环境，并自动生成、执行数据库迁移脚本？
- q050 · 如何在 FastAPI 中集成 GraphQL（例如使用 Strawberry）并定义查询？
