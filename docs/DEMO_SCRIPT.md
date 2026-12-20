# EvidenceAgent — 3 分钟演示脚本（v0.3，DeepSeek 版）

> 2026-12-20 晚注：脚本与成片是 v0.3 快照；v0.4–v1.0 的实验结果见 README / [portfolio/POST_V2_UPDATES.md](portfolio/POST_V2_UPDATES.md)。脚本里“下一步补第二评委”等说法已被第二评审及后续实验更新。

> 已录制 v1：[docs/demo/EvidenceAgent_3min_demo.mp4](demo/EvidenceAgent_3min_demo.mp4)（约 3:05，中文合成旁白 + 字幕；下面时间轴是目标稿，成片按实际语速略有出入）。

> 录屏前：`.venv\Scripts\evidence-agent.exe serve --port 8765`，浏览器打开 <http://127.0.0.1:8765>。Key 已配置在本地 .env；**录屏时不要打开或展示 .env**。
> 回答模式选「DeepSeek 生成 / 自动」，检索策略选「混合 + 特征重排」。

## 0:00–0:20 开场：不是给答案，是给证据

- 画面：首页标题「每个答案，都有证据。」左侧：40 篇文档 / 468 个证据块 / 50 道评测题；右上角「DeepSeek 已配置」。
- 口播：
  > “这是 EvidenceAgent，一个只依据 FastAPI 中文教程作答的知识库 Agent。它先检索证据，再让 DeepSeek 生成带引用的回答；引用可以点回原文，证据不足时会拒答。今天展示的是 v0.3，有 dev、独立 holdout 和真实回答层评测。”

## 0:20–0:55 一次带证据的回答

- 点击示例「Field 校验」，提交；展示结果区「有证据支持」、答案里的 [E#] 引用、body-fields.md 的证据卡。
- 口播：
  > “我问怎么用 Field 给 Pydantic 模型字段添加校验和元数据。系统从 468 个证据块中取 top 5，DeepSeek 只基于这些证据生成 JSON 回答，程序再校验引用编号：正文里的 E1/E2 必须和 cited_evidence 一致，否则拒答。引用卡里有来源文件、分数和原文链接。”
- 可展开「查看执行轨迹」：`search_docs → generate(deepseek) → validate`。

## 0:55–1:25 证据不足会拒答

- 点击橙色示例「不可回答示例」：“如何给 FastAPI 接口加限流……”。
- 画面：「证据不足 · 已拒答」。
- 口播：
  > “这个问题不在我收录的 FastAPI tutorial 范围内。真实 DeepSeek 模式下，在 holdout 的 15 道不可回答题上 15/15 都拒答了。离线抽取基线当时只有 9/15，所以这是回答模式改进最大的地方之一。”

## 1:25–2:15 真实评测数字

- 画面：左侧检索快照 / 打开 `eval/reports/retrieval_holdout_v0.md` 和 `answer_deepseek_holdout_v0.md`。
- 口播：
  > “评测分两层。检索层：BM25 MRR@10 0.842，混合+特征重排 0.855，差 0.013，配对 bootstrap 95% CI 是 -0.008 到 +0.046，包含 0，所以不能声称显著优于 BM25——这是真实结果。回答层：holdout 35 道可回答题里，33 道作答，32 道被 judge 判为正确，按 35 道算 91.4%；15 道不可回答题全部拒答；被引证据支持率 33/33。同一 judge 下，抽取式基线只对 11/35，也就是 31.4%。”
- 补充：
  > “注意这些是 LLM-as-judge：答题和判题都是同一个 deepseek-chat，不是人工金标。没有人工逐题复核，所以我在 README 里写清楚了这一局限。”

## 2:15–2:40 失败案例和根因

- 口播：
  > “3 道答错或拒答的可回答题，正好就是 3 道检索 top-5 没找到 gold 的题：h007、h017 被拒答，h023 被 judge 判为不完整。top-5 命中的 32 题则 32/32 回答正确。说明主要瓶颈还在检索，不在生成。”

## 2:40–3:00 局限与收尾

- 口播：
  > “局限也写在 README：向量基线是 TF-IDF→SVD，不是预训练 embedding；重排是透明特征规则，不是 cross-encoder；judge 是同模型自评，没有人工金标；n 小，Wilson 95% CI 很宽。下一步是人工抽检 judge、补第二评委一致性，再录一版演示。这个项目想证明的，是把检索、证据、引用、校验、评测的每一步做成可复现的东西。”

## 录屏检查表

- [ ] 不打开 `.env`、不在画面中显示 Key。
- [ ] 回答模式显示「DeepSeek 生成」，状态是「DeepSeek 已配置」；不要把旧离线截图当 DeepSeek 结果。
- [ ] 主要数字：holdout 回答 33/35 有作答、32/35 正确（91.4%）、32/33 among answered、15/15 拒答、33/33 引用支持（LLM judge）；抽取基线 11/35。
- [ ] 检索：BM25 0.842 vs rerank 0.855 MRR@10；CI [-0.008, +0.046] 含 0；Hit@5 0.914。
- [ ] 必须说：LLM-as-judge、同模型、非人工金标。不要把 91.4% 说成 97.0%，也不要把 96.97% 说成总体准确率。
- [ ] 展示 10–20 秒 README limitation 区。
