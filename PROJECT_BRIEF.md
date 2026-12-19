# EvidenceAgent — 项目说明书 v0.1

> 更新：2026-12-19 · 节奏：每天约 2 小时 · 阶段：Day 1 基础搭建

## 一句话

EvidenceAgent 是一个**可验证的知识库问答 Agent**：回答 FastAPI 官方中文教程里的问题，强制附上来源引用；证据不足时明确拒答。用一套包含“不可回答题”的评测集，对比不同检索与回答策略。

## 为什么做这个项目

- 现有简历有企业项目和医疗毕设，但缺少能公开、能复现、带真实指标的旗舰作品。
- 用真实实现补齐高价值关键词：RAG、混合检索、rerank、工具调用、引用校验、评测、trace、FastAPI。
- 不编造：简历里出现的每个数字与能力，都必须能在本仓库复现或解释。

## 语料（已固定）

- 内容：FastAPI 官方中文文档 `tutorial` 的 40 篇 Markdown。
- 仓库：<https://github.com/fastapi/fastapi>
- 版本：FastAPI 0.168.3，固定 commit `be154114d8e42cb8700f6da5e674581ee45acca0`（2026-12-17）。
- 获取日期：2026-12-19；许可：MIT。
- 原始文件：`data/raw/fastapi-zh/`；源清单：`data/raw/source_manifest.json`。
- 首版范围仅 `tutorial` 一级目录（40 篇）。`advanced/`、`reference/`、`dependencies/` 子目录暂不收录。

## v0.1 范围

1. 标题感知的 Markdown 切片：记录文件、标题路径、官网链接，支持扩大上下文。
2. 检索：BM25、字符 n-gram TF-IDF 向量、RRF 混合检索、启发式特征重排（非 cross-encoder，README 会写清）。
3. 回答：离线 extractive baseline；设置 `DEEPSEEK_API_KEY` 后启用 DeepSeek 生成 + 引用编号校验 + 拒答。
4. 服务：FastAPI 接口 + SSE 阶段流 + 单页 Web UI + CLI。
5. 评测：50 题分层评测集（35 可回答 + 15 不可回答），可重复跑 retrieval 对比。
6. 工程：JSONL 数据、确定性随机种子、测试、README、架构图、评测报告。

## 非目标（v0.1 不做）

- 不做联网搜索、PDF 解析、多租户权限、长期记忆、模型微调、复杂 Multi-Agent。
- 不为了“Agent 味”虚构 ReAct、Multi-Agent、RAG 或指标；每个词都必须有对应实现。
- 不把规则重排包装成 cross-encoder；不把 135 个账号写成 135 个活跃用户。

## v0 验收标准

- `python -m evidence_agent.cli build` 可重建 chunks；chunk id 唯一，元数据完整。
- `python -m evidence_agent.cli ask "..."` 返回答案、引用、证据与 trace；无证据时拒答。
- 可对 4 种检索配置跑同一份评测集，输出 JSON + Markdown 报告。
- Web UI 本地可打开：提问、引用卡片、阶段事件、模式切换可见。
- 全部测试通过；README 的运行命令可从干净环境复现。

## 评分指标（以实际结果为准）

- 可回答题：Hit@1、Hit@5、Recall@5、MRR@10、nDCG@10、检索延迟。
- 不可回答题：拒答率。
- 回答层（接入模型后）：引用支持率、回答正确率、拒答准确率、P95 延迟、单题成本。
- 对比配置：BM25 baseline / TF-IDF 向量 / RRF 混合 / 混合 + 特征重排。

## 2 小时/天的里程碑

- **Day 1（本次）**：项目说明书、语料固定、切片、BM25 baseline、评测题初稿。
- **Day 2**：向量与混合检索、第一轮评测报告、修补切片与评测集。
- **Day 3**：回答链路（引用、拒答、校验）、DeepSeek 接入、trace。
- **Day 4**：Web UI + SSE、截图/录屏素材、失败案例分析。
- **Day 5**：README、架构图、评测报告、3 分钟演示脚本、简历条目（只写实测结果）。

## 协作方式

- AI：写代码、数据流程、测试、报告与文档，先交付可运行增量。
- 郑增林：确认范围、每天验收一个可运行增量、提供真实反馈、决定是否继续加码。
- API Key 只放本机 `.env`，不进 Git，不在对话里粘贴。

## 真实性闸门

1. 没有测过的数字不写进简历。
2. 没有实现的能力不写进简历。
3. 报告中区分 baseline、改进与局限；失败案例保留。
4. 最终简历只使用本项目可复现的结果。
