# EvidenceAgent — Extractive Baseline Diagnostic v0

Offline extractive mode. **Gate behavior diagnostic on the locked holdout set; not answer semantic accuracy.**

| Metric | Value |
|---|---:|
| n_total | 50 |
| n_answerable | 35 |
| n_unanswerable | 15 |
| answerable_answered | 31 |
| answerable_coverage | 0.8857 |
| unanswerable_refused | 9 |
| unanswerable_refusal_rate | 0.6 |
| gate_accuracy | 0.8 |
| latency_p50_ms | 10.5 |
| latency_p95_ms | 15.3 |

The 0.40 evidence-coverage gate was chosen after inspecting the dev set. Holdout diagnostic only; not answer semantic accuracy.

Extractive citation markers are derived from the same used-evidence list by construction; citation consistency is not an independent quality metric. No semantic answer accuracy was judged here.

False negatives (answerable but refused):
- h003 · 我有个耗时字段想直接用 `datetime.timedelta` 声明。按文档，它在请求和响应里默认会换算成什么类型和单位？Pydantic 还支持哪种表示方式？
- h014 · 我想统一修改请求数据校验失败时的响应格式，应该注册哪个异常的处理器？处理器里怎样拿到客户端发来的无效请求体？
- h017 · 有一个旧接口暂时还不能删除，但我希望自动文档把它清楚地标为已弃用，应该在路径操作装饰器上传什么参数？
- h026 · `BackgroundTasks` 和 `BackgroundTask` 有什么区别？如果我只想单独用一个后台任务，该怎么做？

False positives (unanswerable but not refused):
- h038 · 如何用 `pydantic-settings`（或 `BaseSettings`）从 `.env` 文件读取应用配置？
- h043 · 如何用 SQLAlchemy 的 `AsyncSession` / `create_async_engine` 把 SQLModel 示例改造成异步数据库访问？
- h045 · 把应用部署在 Nginx 反向代理的子路径（例如 /api）下时，如何设置 `root_path` 让文档和路由正确生成？
- h046 · 如何为 GET 响应设置 ETag，并在客户端带 `If-None-Match` 时返回 304？
- h048 · 怎样给某个路径操作设置请求超时，例如处理超过 5 秒就自动中断并返回 504？
- h050 · 如何用 passlib 和 bcrypt 对用户密码做安全哈希后再存入数据库？
