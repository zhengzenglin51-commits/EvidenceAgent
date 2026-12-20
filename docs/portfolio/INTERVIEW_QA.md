# EvidenceAgent 面试问答手册

> 配套作品：EvidenceAgent — 可验证的 RAG 知识库问答 Agent
> 适用：AI Agent / LLM 应用开发工程师 · 郑增林
> 用法：先背 Q1 的 90 秒版；其余按「要点 → 参考回答」过，只引用 holdout，主动交代 judge 边界。
>
> **2026-12-20 晚注（v2 后更新）**：本文是 v2 快照；之后新增 v0.4 有界 tool loop、v0.5 embedding A/B、v0.6 缩减 cross-encoder、v0.7 抽检表（人工栏 0/15 未填）、v0.8 Actions CI、v0.9 holdout-B、v1.0 token 口径。文中「没有 tool loop / 未做 embedding A/B / 下一步」等旧说法以 [POST_V2_UPDATES.md](POST_V2_UPDATES.md) 与根 README 为准。**2026-12-21 00:30 补注**：之后还补了 tool-loop 重复、holdout-B 回答层/不可回答/第二评审/重复、cross-encoder top-30 双池、docs 一致性回归（39 passed）；见 POST_V2_UPDATES.md。

## 数字速记：先把口径说对

- 语料：FastAPI 中文 tutorial **40 篇**（commit `be154114…`）→ 展开 **233 处 include → 164 个 docs_src 文件** → **468 个证据块**（max 1100 字符，overlap 120，平均 504.6）。
- 评测：dev 与 holdout **各 50 题**（35 可回答 + 15 不可回答）；holdout 在方案固定后另写，未调参。
- 检索 holdout：BM25 MRR@10 **0.842**、Hit@5 **0.914**；混合+特征重排 MRR@10 **0.855**、Hit@1 0.800、Hit@5 0.914；MRR 差 **+0.0132**，配对 bootstrap 95% CI **[−0.0082, +0.0456]**，2 胜 2 负 31 平 → **不能声称显著优于 BM25**。
- 回答 holdout（deepseek-chat，LLM-as-judge）：33/35 有作答（94.3%）；**32/35 = 91.4%** 判对；**32/33 = 97.0%** 是 among answered；**15/15 拒答**；**33/33 引用支持（主 judge；第二评审 32/33）**；P50/P95 786.6/1549.0 ms；answer/judge tokens 65,906 / 29,106。
- 同 judge 抽取基线：**11/35 = 31.4%**（11/31 = 35.5% among answered），拒答 9/15 = 60%，引用支持 24/31 = 77.4%。
- 3 个失败 = 3 个 top-5 miss（h007、h017 被拒答；h023 判不完整/错误）；top-5 命中的 32 题 **32/32** 判对。
- Wilson 95% CI：32/35 → 77.6–97.0%；33/33 → 89.6–100%；15/15 → 79.6–100%。
- 复核：31 条无争议；**h033 边界偏宽**（漏 SSE 内部格式），严格可降为 **31/33 = 88.6%**。
- **第二评审（2026-12-20）**：`deepseek-reasoner` 同 rubric 重判 33 条已作答：correct 一致 **33/33**（均 32/33，κ=1.0）；citations_support **32/33** 一致——唯一分歧 h023（主审 true、二审 false；两审均判 correct=false）。

## 一、项目深挖（Q1–Q7）

### Q1. 请用 90 秒介绍 EvidenceAgent。

**答题要点：** 定位 → 规模与检索 → 回答与校验 → 关键数字 → 局限与下一步。

**参考回答：**

> EvidenceAgent 是一个只依据 FastAPI 官方中文教程回答问题的可验证 RAG 知识库 Agent：先检索证据，再让模型带编号引用作答，证据不足就拒答，引用能点回原文。
>
> 我固定 40 篇文档、展开 164 个示例文件后切成 468 个证据块；对比 BM25、TF-IDF→SVD 向量、RRF 混合与特征重排。独立 holdout 的 35 道可回答题上，重排 MRR@10 是 0.855，BM25 是 0.842，只高 0.013，bootstrap 95% CI 含 0，所以我不声称显著优于 BM25。
>
> 回答层用 deepseek-chat 输出 JSON，程序校验 [E#] 引用，不合法就拒答。holdout 上 32/35 判对（91.4%）、15/15 拒答、33/33 引用支持；这是同模型 LLM-as-judge，不是人工金标。3 个失败全部对应 3 个检索 top-5 miss，所以下一步先改检索。

### Q2. 为什么做这个项目？它和直接问 ChatGPT 有什么区别？

**答题要点：** 可追溯、会拒答、可量化。

**参考回答：** 三个问题：答案能不能追溯、证据不足会不会胡编、效果能不能量化。直接问 ChatGPT 没有固定语料边界，引用不可核验，也没法用同一套题公平比较检索与回答策略。EvidenceAgent 把范围锁在 40 篇 tutorial，只把 top-5 证据给模型，输出必须带 [E#]，校验不过就拒答；再用 dev / holdout 分层量化。核心是把 RAG 做成可复现、可审计的工程。

### Q3. 端到端链路是什么？每一步失败会怎样？

**答题要点：** 检索 → 证据编号 → 生成 → 校验 → 拒答；fail closed；trace 可解释。

**参考回答：** 主链路：`search_docs` 取 top-5 → 把 `[E1]`…`[E5]` 证据和问题一起给模型 → 模型只返回 JSON（`sufficient`、`answer`、`cited_evidence`）→ 程序校验 → 返回 answer、citations、evidence、trace。整体 fail closed：没有 hit、`sufficient` 不是 true、`cited_evidence` 非法、编号越界、正文 `[E#]` 与 cited 不一致、答案为空，任何一条都走统一拒答。API 有 `/api/ask`、`/api/ask/stream`、`/api/health`、`/api/stats`，Web console 展示证据卡与 trace。离线 extractive 走同一接口，是对照 baseline。

### Q4. 引用校验具体怎么做？JSON mode 为什么不够？

**答题要点：** JSON mode + prompt + 程序校验三层；字段严格校验；fail closed；confidence 只记录。

**参考回答：** 请求设 `temperature=0` 与 `response_format={"type":"json_object"}`；解析容忍 ``` 围栏和前后杂文，失败就抛 `LLMError`（API 502、SSE error），不把异常文本当答案。解析成功还要校验：顶层必须是 dict；`sufficient` 必须严格是布尔 true；`cited_evidence` 必须是列表，元素不能是 bool、必须在 1..k 内、重复会被去重；`answer` 必须是非空字符串；正文 `[E#]` 集合必须非空且等于 cited 集合。任一不满足就拒答，reasons 写进 `citation_validation`。`confidence` 只记录，不参与放行。

### Q5. 拒答是怎么实现的？deepseek 和 extractive 有什么不同？

**答题要点：** 拒答是产品能力；生成式靠 sufficient + 校验；抽取式靠词覆盖度门控。

**参考回答：** 拒答是产品能力：宁可说不知道，也不无证据作答。deepseek 有两条路：模型给 `sufficient=false`，或任何校验不通过；holdout 的 15 道不可回答题 15/15 全部拒答。extractive 不调模型：取 top-3 证据，问题 token 被证据（含标题路径）覆盖的最高比例低于 `0.40` 就拒答；阈值在 dev 上选，holdout 未再调。holdout 上它答 31/35（4 个误拒）、拒答 9/15（6 个误答），门控准确率 0.8。回答层正式数字用 deepseek，extractive 只作 baseline。

### Q6. 语料为什么选 FastAPI tutorial？切片怎么切出 468 块？

**答题要点：** 官方、可固定版本、代码例子多；include 展开；标题感知 + 边界感知滑窗。

**参考回答：** 选 FastAPI 中文 tutorial 是因为官方、质量高、版本可固定（commit `be154114…`，0.168.3，MIT），代码例子对问答也关键。构建时先把 233 处 `{* docs_src/... *}` include 展开成 164 个去重源码文件，否则示例只剩占位符；再按标题切 section（不切进 fenced code），记录 source_file、heading_path、官网 URL；Markdown 转纯文本后按句子/换行边界滑窗，max 1100 字符、overlap 120 → 40 篇 468 块，平均 504.6 字符。只收 tutorial 一级目录，不含 advanced/reference/dependencies。

### Q7. 这个项目里你踩过最深刻的 bug 是什么？

**答题要点：** tokenizer ASCII 重复计数 → BM25 失真；连带修延迟、gold 映射、引用校验。

**参考回答：** 是 tokenizer：`tokenize` 先用正则抽 ASCII 词，jieba 又把整段中文切了一遍，把 ASCII 词二次加进 token 列表，导致 tf 与文档长度翻倍，BM25 长度归一化被带偏。修复为「jieba 只补中文 token」，所有检索指标重跑、README 更新。同一轮复核还修了：vector 延迟多算一次 BM25、延迟改暖机后 3 次取中位数、gold 映射限定到本题 source_files、引用校验补 12 个负例。教训是：指标是代码算出来的，先审实现再信结论。

## 二、LLM 基础（Q8–Q10）

### Q8. temperature=0 就能保证结果可复现吗？

**答题要点：** 不能保证完全确定性；固定 prompt / top_k / 数据指纹；单次评测的边界。

**参考回答：** 不能当保证。temperature=0 让采样趋向贪心，但服务端模型版本、推理实现、批处理等仍可能带来差异；我也没做多次重复运行的一致性检验。能固定的是：检索确定性（固定语料、种子 42），prompt、top_k=5、`deepseek-chat`、temperature=0 固定，报告存数据集 sha256。所以这只是我这一轮评测的结果，不是稳定能力上界；下一步同题跑 3 次报方差，并固定模型快照。

### Q9. 什么是 LLM-as-judge？有什么风险？你为什么还用它？

**答题要点：** 固定 rubric；可审计的代理指标，不是人工金标。

**参考回答：** LLM-as-judge 是让模型按固定 rubric 打分：同一个 `deepseek-chat` 看问题、作者 `reference_answer`、候选答案和候选实际引用的 excerpt，输出 `correct`、`citations_support`、`rationale`。风险：答题与判题同模型同 endpoint，可能偏宽；reference 是作者/AI 初稿，不是真值；主判只有一次 judge；后补 deepseek-reasoner 同 rubric 第二评审（correct 一致 33/33；引用支持 32/33 一致），仍无人工复核、第三方金标或多次运行一致性；`citations_support` 只看被引 excerpt 是否支持关键事实，不评引用最优/完整，只覆盖 33 条作答、不覆盖拒答。我用它是因为可批量、可复核；但只当可审计的代理指标，对外说「LLM judge 判为正确」。

### Q10. 什么是幻觉？RAG 怎么降低幻觉？证据里如果有指令怎么办？

**答题要点：** 幻觉与残留风险；注入边界。

**参考回答：** 幻觉是听起来合理但无依据的断言。RAG 把回答约束在 evidence 上，再加强制 `[E#]` 引用、程序校验和拒答；但只是降低：top-5 没命中就答不好（3 个失败全是 top-5 miss），证据不完整或模型误解也会出错；`citations_support` 主 judge 33/33（第二评审 32/33）只说明被引 excerpt 支持关键事实，不等于引用最优/完整，更不等于答案正确。prompt injection：语料是固定官方文档，模型不接写工具，爆炸半径小；但我没做注入分类器，不声称完全防御——语料不可信时需来源白名单、证据转义、工具权限最小化、写操作人工确认。

## 三、RAG 与检索（Q11–Q15）

### Q11. 四种检索配置分别是什么？结果如何？

**答题要点：** BM25 / 字符 n-gram TF-IDF→SVD / RRF 混合 / 特征重排；holdout 数字。

**参考回答：** 四种都在 468 个 chunk 上：① BM25，jieba 中文 + ASCII 词，k1=1.5、b=0.75；② 向量：char_wb 2–4 gram TF-IDF（3 万特征）→ TruncatedSVD 128 维 → L2 归一化 → 余弦；③ RRF 混合：对两路全量排名做 `1/(60+rank)` 融合；④ 混合 top-30 上用 `0.60×BM25_norm + 0.30×vector_norm + 0.10×heading_overlap` 重排取 top-5。Holdout 35 题 MRR@10 依次 0.842 / 0.682 / 0.800 / 0.855，Hit@5 依次 0.914 / 0.857 / 0.914 / 0.914。向量基线是 TF-IDF+SVD，不是预训练 embedding；重排是透明特征规则，不是 cross-encoder。

### Q12. RRF 公式是什么？权重怎么来的？为什么不用 embedding 或 cross-encoder？

**答题要点：** RRF 避免分数尺度不可比；k=60 常用默认；权重评测前固定；离线条件限制。

**参考回答：** RRF 是 `score = 1/(k + rank_BM25) + 1/(k + rank_vec)`，k=60。只看排名，避免 BM25 与余弦分数尺度不可比，也对单路偶然高分稳健；k=60 是常用默认，不是调出来的。重排权重 0.60/0.30/0.10 在首轮评测前固定、没做超参搜索。没用预训练 embedding 或 cross-encoder，是因为当时本机不能拉 Hugging Face 模型、也没有缓存；先用完全离线方案建可复现 baseline。（2026-12-20 晚更新：已做真实 embedding 与缩减 cross-encoder A/B，见 `POST_V2_UPDATES.md`；embedding-only Hit@5 1.000 但 MRR .713，cross-encoder 缩减协议无改善。）

### Q13. 检索指标 Hit@5、Recall@5、MRR@10、nDCG@10 分别是什么？gold 怎么来？

**答题要点：** 定义 + gold 由 quote 派生 + 只看 retrieval；延迟口径。

**参考回答：** Gold chunk 由每题的 `evidence_quotes` 归一化后子串匹配得到，限定在该题 `source_files` 内；一条 quote 跨多块就映射多个 gold。Hit@1 / Hit@5：第一个 gold 是否在第 1 / 前 5；Recall@5：前 5 覆盖的 gold 比例；MRR@10：第一个 gold 排名倒数的均值（只看前 10）；nDCG@10：二元相关性按 log2 折损再除以理想 DCG。Hit@5 0.914 是 32/35，不是「准确率」。延迟是暖机后每条 3 次进程内检索的中位数，不含约 1.5 s 索引构建、生成与网络。

### Q14. BM25 这么强，你的混合+重排真的更好吗？

**答题要点：** 只高 0.0132，CI 含 0，2 胜 2 负 31 平；BM25 是强 baseline。

**参考回答：** 不能声称更好。holdout 上重排 MRR@10 0.855，BM25 0.842，差 +0.0132；配对 bootstrap（5000 次）95% CI [−0.0082, +0.0456] 包含 0；2 胜 2 负 31 平。Hit@5 都是 0.914（32/35），Hit@1 28/35 对 27/35，nDCG@10 0.841 对 0.839。dev 更乐观（Hit@5 1.000）而 holdout 0.914，所以我只引用 holdout。结论：BM25 是强 baseline，重排只是当前最高点估计，统计上无法与 BM25 区分；上线若追求简单，BM25 是很好的默认。

### Q15. 三个失败案例说明什么？下一步怎么改？

**答题要点：** h007/h017/h023；恰是 3 个 top-5 miss；top-5 命中 32/32 对；先改检索。

**参考回答：** h007（SQLite `check_same_thread`）与 h017（deprecated）被拒答，h023（路径参数可选）被判不完整/错误；它们正好是仅有的 3 个 top-5 未命中 gold 的题，h007 连 top-10 都没进；top-5 命中的 32 题 32/32 判对。说明主要瓶颈在检索，不在生成。下一步：查询改写、标题/代码块切片、预训练 embedding 或 cross-encoder 重排，再扩题量。但 n=35 很小，只能说明这批失败与检索有关，不能证明「所有错误都来自检索」。（2026-12-20 晚更新：已做 embedding / 缩减 cross-encoder A/B 与 holdout-B；opt-in tool loop 第 2 轮改写救回 h007/h017 → 34/35，但单次、不显著，h023 仍错；主口径仍 32/35。）

## 四、Tool Calling 与 Agent 工作流（Q16–Q18）

### Q16. 你这个算 Agent 吗？为什么不用 ReAct、Multi-Agent、MCP 或长期记忆？

**答题要点：** 更准确叫「带工具的单 Agent 工作流」；不自称 ReAct。

**参考回答：** 更准确是「带工具的单 Agent 工作流」或 grounded QA pipeline：有工具 `search_docs`、有状态与 trace、有「答还是拒答」的决策、有程序校验；但不是自主规划、自主选工具的 ReAct Agent，也没有多轮记忆。没为「Agent 味」硬上 Multi-Agent：一次检索 + 一次生成就够，多 Agent 只会增加延迟、成本和不可测性。若任务变成多文档、多 API、要写操作，我会引入 planner、工具路由、记忆与预算，并用端到端任务成功率评测。

### Q17. 你用了 tool calling 吗？search_docs 的输入输出是什么？怎么扩展第二个工具？

**答题要点：** 当前是固定编排，不是 function calling；trace 记录；扩工具时的 schema、权限、预算、评测。

**参考回答：** 当前没有让模型自主 function calling：编排器固定调 `search_docs` → generate → validate，trace 记录 `step=retrieve`、`tool=search_docs`、`input={query, mode, top_k}`、`output={chunk_ids, scores}`。只有一个工具时这样更可控、可测。若扩多工具：用 JSON Schema 定义 name / description / 参数；执行前校验并设白名单；只读优先，写操作人工确认；超时、重试、最大步数、token 预算；返回带证据 id 的结构化 observation；记完整 trace；评工具选择准确率与端到端成功率。 （2026-12-20 晚注：v0.4 已增 opt-in 有界 `search_docs` tool loop，默认关闭；最多 2 轮，模型可返回 `action=search` 改写 query；holdout 32→34/35，单次不显著、answer tokens +68.6%。）

### Q18. 你的 SSE 是真正流式输出吗？

**答题要点：** 不是逐 token；是计算完成后按阶段发 status → evidence → answer → trace → done；为什么；真流式怎么做。

**参考回答：** 不是逐 token 流式。当前是后端算完整条结果后，按 `status → evidence → answer → trace → done` 依次发 SSE 阶段事件；用 FastAPI `StreamingResponse`，加 `Cache-Control: no-cache` 与 `X-Accel-Buffering: no`。因为答案要整段通过引用校验后才放心展示，逐 token 会把未校验内容提前暴露；所以我叫它「阶段事件」，不叫「流式生成」。要做真流式，可以流式输出草稿、校验后替换，或先展示阶段事件、校验完成后一次性展示答案。

## 五、工程可靠性（Q19–Q20）

### Q19. 你怎么做测试和异常处理？API Key 怎么管？

**答题要点：** 27 个 pytest；负例覆盖非法引用；异常转 502/error；Key 只放 .env，空时不编数字。

**参考回答：** 27 个 pytest 覆盖 tokenizer、切片、四路检索、引用校验与拒答、评测指标、API 与 SSE 等；引用校验补了 12 个负例：坏 JSON、`sufficient` 非 true、`cited_evidence` 非列表/越界/含 bool、正文 marker 与 cited 不一致等。`LLMError` 在普通 API 返回 502、SSE 发 error 事件，不会静默降级成编造答案。Key 只在本地 `.env`（已 gitignore），`.env.example` 给模板，日志不打印；Key 为空时 deepseek 模式 400 并提示改用 extractive。写简历也一样：Key 没配好那天，我没写任何回答层数字。

### Q20. 延迟和性能怎么样？怎么测的？能扛高并发吗？

**答题要点：** 检索 P50 1.17–5.98 ms；回答 P50/P95 786.6/1549.0 ms；吞吐未测。

**参考回答：** 检索延迟（holdout，暖机后每条 3 次取中位数）：BM25 P50 1.17 ms、向量 4.21、混合 5.90、重排 5.98 ms；P95 2.04–6.62 ms。回答含检索与模型请求，P50 786.6 ms、P95 1549.0 ms；索引构建约 1.5 s，不在检索延迟内。单机、468 chunks、无向量库，只作参考；我没做压测，不能给 QPS。要扩：启动期预构建索引、多 worker 各持只读索引、检索服务独立、异步 LLM 调用与超时重试；再往上换搜索引擎/向量库。

## 六、评测与统计（Q21–Q24）

### Q21. dev 和 holdout 怎么设计？怎么避免「自己出题自己夸」？

**答题要点：** 各 50 题、35+15；dev 调参，holdout 另写；仍非人工复核。

**参考回答：** 两套各 50 题：35 可回答、15 不可回答，覆盖 fact / how_to / compare / behavior / multi_section。dev 用来找问题、调 prompt、选 0.40 门控阈值；holdout 在方案固定后另写，写题的人没看 eval/reports，也没用它调阈值，对外只引用 holdout。dev 更乐观：Hit@5 1.000 vs 0.914，回答 34/35 vs 32/35，不拿 dev 当泛化成绩。也承认：两套题与 quote 都是 AI 起草、程序校验可命中，没经人工逐题复核；「holdout 未用于调参」是流程约束，不是双盲。题量 35 也小，CI 很宽。

### Q22. 为什么同时报 32/35 和 32/33？Wilson 区间说明什么？

**答题要点：** 35=全体可回答题（拒答计错）；33=among answered；Wilson 对小样本更稳。

**参考回答：** 主报 **32/35 = 91.4%**：分母是 35 道可回答题，2 道被拒答按错算；**32/33 = 97.0%** 是 among answered，只统计有作答的 33 道，不能叫总体准确率，两个数要一起讲清分母。Wilson 95% CI 是二项比例的区间估计，小样本或比例接近 0/1 时比正态近似稳：32/35 → 77.6–97.0%；33/33 → 89.6–100%；15/15 → 79.6–100%。33/33 好看，但下界只有 89.6%，说明 n=35 的点估计不能当稳定能力，也不能说「100% 准确」。

### Q23. 同模型 LLM-as-judge 的 caveat 是什么？独立复核发现了什么？

**答题要点：** 同模型主判、temp 0、单次；已补 deepseek-reasoner 同 rubric 二审（correct 33/33 一致，引用 32/33 一致）；无人工金标；h033 → 31/33 = 88.6%。

**参考回答：** Caveat 主动说全：答题与判题是同一个 `deepseek-chat` endpoint、temperature 0、每问单次；没有人工逐题复核或第三方独立金标；主判只有一次，2026-12-20 已补 deepseek-reasoner 同 rubric 第二评审（correct 一致 33/33；引用支持 32/33，唯一分歧 h023；两审均判 correct=false）；`reference_answer` 是作者/AI 初稿，不是客观真值；`citations_support` 只看被引 excerpt 是否支持关键事实，不评引用最优/完整，只覆盖 33 条作答、不覆盖拒答。独立只读复核对 33 条 judged：31 条无争议；h033 偏宽——漏了 SSE 事件内部格式，严格可降为 **31/33 = 88.6%**；未发现明确错判。下一步：人工抽检、第三方独立评委、重复运行一致性（Cohen's kappa）。

### Q24. 抽取基线只有 11/35，它说明了什么？

**答题要点：** 同 judge 同 holdout 的对照组；无生成、覆盖度选句 + 0.40 门控；引用支持 24/31；结论有限。

**参考回答：** 抽取 baseline 是同一 holdout、同一 judge 下的对照组：不调模型，按问题词覆盖度从证据选 1–2 句并附 `[E#]`，用 0.40 覆盖度门控拒答。结果：正确 11/35 = 31.4%；31/35 有作答，among answered 11/31 = 35.5%；拒答 9/15 = 60%；引用支持 24/31 = 77.4%。引用编号按构造一致，不是独立质量指标。它说明「检索到证据」离「组织成正确回答」还有距离；但它不是公平的完整系统对比，不能拿 91.4% − 31.4% 说「提升了 60 个点」。

## 七、系统设计（Q25–Q26）

### Q25. 如果将 468 个 chunk 扩到 10 万或百万级，架构怎么改？

**答题要点：** 内存索引 → 倒排 + 向量库；分片、增量、多租户；两阶段检索；评测口径不变。

**参考回答：** 现在 468 chunks 全放内存、约 1.5 s 建索引，够用。到 10 万+：BM25 换 Elasticsearch/OpenSearch 倒排，向量用预训练 embedding 存 Qdrant / pgvector / FAISS；两阶段检索：召回 top-50~100 → cross-encoder 重排 top-5；索引离线构建、增量更新、带语料版本号；多租户用 metadata filter 隔离 + ACL 与配额；热查询缓存；评测仍用同一 holdout 分层回归。再往上加 shard、副本、异步队列。原则：先证明新增组件在同一评测集真有收益，再引入。

### Q26. 如果上线，你怎么做可观测性、回归评测、灰度和成本控制？

**答题要点：** 请求级 trace + 指标；golden set 回归；prompt/索引/模型版本化与灰度回滚；成本 = token + judge 只在评测。

**参考回答：** 还没上线，说设计思路。可观测性：每请求 trace_id，记录检索分数、top-5、是否作答、拒答/校验失败原因、各阶段延迟、token；聚合看拒答率、无命中率、引用校验失败率、P95 与成本。质量：固定 golden set 做 CI 回归，LLM judge 抽样 + 人工抽检；点踩与失败样本回流。变更：prompt、索引、模型都版本化，小流量灰度，指标不退化再放量，留一键回滚。成本：限制 top_k 与 prompt 长度、缓存高频问题、按 token 记账；judge tokens 只在离线评测产生；设预算与限流。

## 八、行为面（Q27–Q28）

### Q27. 讲一次你发现并修复自己错误的经历。

**答题要点：** STAR：tokenizer ASCII 重复计数 → BM25 tf / 文档长度失真 → 修复 → 全量重跑 → 先审实现。

**参考回答：** 独立复核时发现 tokenizer 把 ASCII 词重复计数：`tokenize` 先正则抽 ASCII 词，jieba 又把整段文本切了一遍，把 ASCII 词二次加进 token 列表，导致 tf 和文档长度翻倍、BM25 长度归一化被带偏。修复为「jieba 只补中文 token」后，所有检索指标重跑、README 更新。同轮还修了 vector 延迟多算 BM25、延迟改 3 次取中位数、gold 映射限定 source_files、引用校验补 12 个负例。教训：看到漂亮数字先审实现；口径写清比数字好看更重要。

### Q28. 讲一次你如实承认负面结果、或被挑战后修正判断的经历。

**答题要点：** BM25 不显著就改口径；Key 空就不写回答数字；独立复核 judge 后主动加 h033 caveat。

**参考回答：** 两件。第一，重排 MRR@10 看似高于 BM25，但配对 bootstrap 95% CI [−0.0082, +0.0456] 含 0，我就把 README、简历与口述统一改成「不能声称显著优于 BM25」，不写提升百分比。第二，Key 还没配好时，回答层指标是空的，我拒绝估数、不写进简历，只把 harness 准备好，等 Key 到位再跑 dev + holdout。后来独立复核 judge 发现 h033 偏宽，也主动把「严格可降为 31/33 = 88.6%」写进 README。原则：负面结果和局限不是减分项，藏起来才是。

## 附：被问住时的通用答题框架

1. **先澄清**：确认边界（「您问的是检索召回还是端到端准确率？」）。
2. **说已知**：区分「我做过」和「我了解的」。
3. **给方案**：说清假设、取舍与验证步骤（同集 A/B、指标、失败判据）。
4. **承认不知道**：不编数字、不编经历，补一句「我回去会用 xx 验证」。
5. **例**：被问 cross-encoder——「没用过；理解是 query-passage 成对打分，放在召回后重排。验证会在同一 holdout 上替换现特征重排，比 MRR@10 的配对 bootstrap。」

## 面试前 7 天练习清单

- **Day 1：** 背 Q1 与「数字速记」；录音 3 遍，检查分母（35、33、15、50）都说对。
- **Day 2：** 白板画 Q3 链路，不看稿讲 5 分钟；讲清「校验失败 → 拒答」与 trace。
- **Day 3：** 跑一次 `pytest` 和检索评测脚本，亲眼看 `eval/reports/retrieval_holdout_v0.md` 的 CI 与 2/2/31。
- **Day 4：** 手写解释 Hit@5、MRR@10、nDCG@10、Wilson CI、paired bootstrap；用 30 秒讲清「为什么不显著」。
- **Day 5：** 用「最容易被追问的 10 个点」自问自答，每题 30 秒；找朋友当「恶意面试官」。
- **Day 6：** 练 Q25–Q26 系统设计和 Q27–Q28 行为面的 STAR 叙述，每段 90 秒内。
- **Day 7：** 全真模拟 30 分钟：90 秒开场 → 3 个项目深挖 → 1 个系统设计 → 1 个行为面；只引用 holdout，复盘录音。

## 最容易被追问的 10 个点

1. **「91.4% 是准确率吗？」** 是 LLM-as-judge 判对，不是人工准确率；也别把 97% 当总体。
2. **「97.0% 怎么回事？」** 32/33 是 among answered，2 条拒答不在分母；主报 32/35。
3. **「同模型 judge 不自说自话？」** 同 endpoint、temp 0、单次，无人工金标；已补 deepseek-reasoner 同 rubric 二审（correct 一致 33/33；引用支持 32/33 一致）；h033 偏宽，严格 31/33 = 88.6%。
4. **「rerank 显著吗？」** +0.0132 MRR，CI [−0.0082, +0.0456] 含 0，2 胜 2 负 31 平。
5. **「100% 靠谱吗？」** 15/15、主 judge 33/33（第二 judge 32/33）；Wilson 下界 79.6% / 89.6%；引用支持只看被引 excerpt 支持关键事实，只覆盖 33 条作答。
6. **「3 个失败是什么？」** h007/h017 被拒答、h023 判不完整；恰是 3 个 top-5 miss（h007 还不在 top-10）；top-5 命中的 32 题 32/32 判对。
7. **「抽取基线为何只有 11/35？」** 无生成的句子覆盖度 baseline + 0.40 门控；答 31/35、拒答 9/15、引用 24/31。
8. **「为什么不用 embedding / cross-encoder？」** 本机离线、无 HF 缓存；先用可复现 baseline；重排是透明规则，权重评测前固定；下一步同集 A/B。
9. **「用了 tool calling 吗？」** 没有自主 function calling；是固定 `search_docs → generate → validate` 工作流；trace 记 tool 字段；扩多工具再加 schema/权限/预算。
10. **「SSE 是流式吗？」** 不是逐 token；是算完后按 `status → evidence → answer → trace → done` 发阶段事件；校验后再展示更安全。
