# EvidenceAgent 作品集包（v2 PDF + 2026-12-20 晚后续更新）

> GitHub 仓库：<https://github.com/zhengzenglin51-commits/EvidenceAgent>

> 目标岗位：AI 应用开发 / LLM 应用 / RAG 工程 / Agent 应用（初级—1–3 年）
> 核心定位：**一个可验证的 RAG 知识库问答 Agent + 一次诚实的评测复盘。**

## 文件

- `EvidenceAgent_作品集_郑增林_v2.pdf` — 11 页作品集（2026-12-20 更新）：一页 brief、问题定义、架构、检索、回答与引用、回答层评测、工程化、复盘、能力对照、30 天计划、展示方式。v2 加入真实 GitHub / 视频链接、发布完成状态与第二评审 caveat。v1 仅留在 Git 历史。
- `Agent开发工程师_面试问答手册_郑增林_v2.pdf` — 10 页（封面 + 9 页正文）：数字速记、28 道问题（项目深挖 / LLM / RAG / Tool Calling / 工程 / 评测 / 系统设计 / 行为面）、7 天练习清单、最容易被追问的 10 个点。v2 加入第二评审结果（correct 一致 33/33；引用支持 32/33）并更新旧 caveat。
- `portfolio.html` — 作品集的可编辑 HTML 源。
- `INTERVIEW_QA.md` / `INTERVIEW_QA.html` — 面试问答手册的 Markdown 源 / 排版 HTML。

## 设计逻辑：作品集不是链接集合，而是证据链

- **L0 · 1 页 proof**：作品集第 2 页。HR / 技术负责人 30 秒扫完：问题 → 结果 → 三个真实发现 → 可信度。
- **L1 · 项目 dossier**：作品集 3–9 页。问题定义、架构、数据与检索、引用契约、评测、工程、复盘。
- **L2 · 可验证**：[GitHub repo](https://github.com/zhengzenglin51-commits/EvidenceAgent) + README + 原始评测 JSON + 3 分钟演示视频 + 可复跑命令。
- 招聘方读作品集的 6 个问题：问题是否定义清楚 / 是否端到端可运行 / 评测是否可信 / 能否解释失败与取舍 / 是否可复现 / 是否诚实标注边界。

## 使用方式

1. 先用 90 秒版（手册 Q1）背项目；数字只引用 holdout 口径。
2. 作品集第 2 页放投递材料 / GitHub README 首屏。
3. 面试前按手册 7 天清单练：白板画链路 → 追问 10 点 → 系统设计 → 行为面。

## 当前就绪度

- 已完成：作品集 v2、面试问答手册、GitHub 公开仓库（代码、评测、作品集）、EvidenceAgent v0.3 评测、[3 分钟演示视频](../../docs/demo/EvidenceAgent_3min_demo.mp4)、简历 GitHub 链接，以及 `deepseek-reasoner` 同 rubric 第二评审（correct 一致 33/33；引用支持 32/33）。
- v2 之后（2026-12-20 15:30–12-21 00:30）又完成 18 轮：v0.4 tool loop（+ 第二评审、重复）、v0.5 BGE embedding、v0.6 cross-encoder（top-10 缩减与 top-30 双池，均未改善）、v0.7 人工抽检表（**待填 0/15**）、v0.8 GitHub Actions CI、v0.9 holdout-B（检索、回答层、不可回答 5 题、第二评审、重复）、v1.0 token 口径、docs 一致性回归（39 passed）与 CI 状态复核。**最新数字与 caveat 见 [POST_V2_UPDATES.md](POST_V2_UPDATES.md) 和根 README**。
- 还没做：真人填 v0.7 抽检表（0/15 已填）；真声重录；人工金标。
- **v2 的两个 PDF 与 HTML 是 2026-12-20 白天快照，未重新生成**；后续更新只在本文件 + `POST_V2_UPDATES.md` + README。
- 没有真实用户、没有生产监控；不要把项目说成“生产级自主 Agent”。

## 更新记录

- `00:30`（2026-12-21）：把 20:30–00:30 的重复运行、holdout-B 回答层/不可回答/第二评审、cross-encoder top-30 双池、docs 一致性回归与 CI 复核同步进 POST_V2_UPDATES.md；本文件「还没做」删去已完成的 tool-loop 重复与 top-30 双池。
- `晚`（2026-12-20 20:00）：v2 后口径同步 `POST_V2_UPDATES.md`（tool loop / embedding / cross-encoder / 抽检表 / CI / holdout-B / token）；未重生成 PDF。
- `v2`（2026-12-20）：写入 GitHub 与演示链接、发布状态；加入第二评审（`eval/reports/answer_deepseek_holdout_judge2_v0.md`）与引用支持 32/33 的 caveat。
- `v1`（2026-12-19）：首次随作品集和面试问答手册交付（已发送微信文件传输助手）。
