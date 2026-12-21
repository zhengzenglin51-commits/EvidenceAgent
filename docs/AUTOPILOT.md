# EvidenceAgent · 30 分钟自主推进协议

> 2026-12-20，郑增林明确授权：每 30 分钟自主思考、执行下一步、把改动 push 到 GitHub，并把简短汇报发到电脑微信的“文件传输助手”。
> 本文件给每次定时触发的 agent 读；当前状态看 `AUTOPILOT_STATE.md`。

## 固定边界

- 仓库：`D:\edgu\evidence-agent`；公开仓库：https://github.com/zhengzenglin51-commits/EvidenceAgent （main）；**Gitee 镜像（国内）**：https://gitee.com/zzl44021/EvidenceAgent （main，2026-12-21 由用户要求创建）。
- 可修改仓库内的代码/文档/评测/作品集；可运行测试、git commit。每轮提交后 **push origin main，然后 push gitee main**（本地已配置 `gitee` remote；两端 SHA 应一致）。
- **不做**：不读/打印/提交 `.env` 和 Key；不给其他人发消息；不删仓库、不改 private；不重写 git 历史；不编造指标；不把 LLM judge 称人工金标；不购买新服务/订阅或大额支出。
- **可以**：使用 `.env` 中已有的 DeepSeek Key 做小规模本项目评测（先粗估 token，控制在少量调用；不批量重试）。
- 每个 30 分钟轮次尽量在 10–20 分钟内完成一个「小而完整、可验证」的改进。做不完的记入 state，不要留半坏状态。
- 不确定、需要用户决定的事写进汇报；不要反问用户。没有可做的新工作，就做一次轻量验证并如实汇报。

## 每轮流程（按顺序）

1. 读 `docs/AUTOPILOT_STATE.md`、`git status --short`、`git log --oneline -5`、`git ls-remote origin main`。先确认上轮改动与全绿测试真的成立。
2. 从 state 的「候选队列」挑最高优先级、未完成、可在一轮内验证的一项。先读相关 README/报告原文，保护真实数字与 caveat。
3. 执行：小步修改 → 跑相关测试/脚本 → 有指标就写入 report/README → 更新 `AUTOPILOT_STATE.md` 的日志（做了什么、commit、验证、下一步）。
4. 若有文件变更：`git add -A` 前确认 `.env`、`.venv`、Key 未入库；`git commit` → `git push origin main` → 用 `git ls-remote origin main` 与 `git rev-parse HEAD` 确认一致。没有改动就不做空提交，但要更新 state 或说明。
5. 向郑增林发微信汇报（见下）。
6. 写回 state：本轮结果、下一步候选。若某条新发现需要改现有结论（口径变化），同步 README/作品集相关 caveat 与测试，并在汇报中说明。

## 微信汇报（必须做）

- 先完整读取 `computer-use` skill，再调用 CUA。只操作本机微信 `D:\微信\Weixin\Weixin.exe` 的**文件传输助手**。不要点其他联系人/群。
- 当前电脑微信可能最小化；先 `getCapabilities()`、`listApps()`、`getApp(...)`、`getWindows()`。需要时用 `window.show()` 在后台恢复；若用户正在其他聊天/其他窗口，不要碰其他内容。
- 找到左侧列表里的「文件传输助手」（常显示截断为「文件传...」；确认顶部标题为 文件传输助手）。若不在该聊天，点它的列表项切换。
- 把「汇报文本」用 cua 的窗口 `paste` 或 `typeText` 放进输入框，然后按 Enter / 点绿色 发送。**不要发文件附件，除非本轮特别要发新 PDF；发前确认路径**。
- 发送后截图确认消息出现在“文件传输助手”里。发送/确认后，如窗口是本次从最小化恢复的，用 UIA `Window.SetWindowVisualState('Minimized')` 恢复最小化；若用户本来开着就留着。
- 若发送失败：最多重试一次；把失败原因写入 state 和会话回复，不空称“已发”。可以在下一次继续尝试。

### 汇报文本模板（≤300 中文字符，1–4 行）

```text
【EvidenceAgent 半小时推进 · 12月20日 15:30】
本轮：<做了什么，可验证的结果>
验证：<测试/数字/远端 commit SHA>
下一步：<下一项>
```

第一行方括号里要用当前真实时间（北京时间）。不要写 API Key、不要贴敏感信息。

## 候选队列（每轮更新 done 状态）

1. [x] **有界 tool loop（v0.4）**：实现 + 离线验证（15:30）→ 真实 LLM dev→holdout 首轮对比（16:00）：holdout 32/35→**34/35 correct**（h007/h017 被第 2 轮救回），35/35 作答，15/15 拒答，引用支持 33/33→**34/35**（h023 降），answer tokens **+68.6%**；dev 34/35→35/35。**主判 deepseek-chat、单次、exact McNemar p=0.5 不显著；16:30 补 deepseek-reasoner 第二评审：correct 与引用支持均 35/35 一致（κ=1.0），仍非人工金标、无重复运行。** 报告 `eval/reports/tool_loop_v0.md`，原始报告 `answer_deepseek_tool_loop_{dev,holdout}_v0.*`，第二评审 `answer_deepseek_tool_loop_holdout_judge2_v0.*`。**下一步：重复运行一致性；暂不改默认主口径。**
2. [x] **真实 embedding / cross-encoder A/B**：17:00 embedding（BAAI/bge-small-zh-v1.5）：embedding-only Hit@5 1.000 / MRR .713 < hybrid_rerank .855；探索性 RRF(BM25,BGE) Hit@5 1.000 / MRR .852 / nDCG .864（CI 含 0）。17:30 cross-encoder（bge-reranker-base，**缩减协议：只重排 RRF top-10**）：MRR .789、Hit@1 .629、Hit@5 .971 → **无改善**；top-30 双池尝试 CPU >11 分钟无数字已终止。报告 `embedding_ab_holdout_v0.md` / `cross_encoder_ab_holdout_v0.md`。未调参、未改默认。
3. [x] **LLM judge 复核**：2026-12-20 18:00 轮次 —— 可人工填抽检表已生成：`docs/reviews/llm_judge_spotcheck_v0.{md,csv}`。15/33 judged（强制 h023、h033 + `random.Random(20261220).sample(31,13)` → h001,h003,h004,h009,h011,h013,h014,h020,h021,h022,h030,h032,h035），含 question / reference / answer / 引用 excerpt / 主审+二审决定；**人工栏 0/15 已填，未做人工复核，不能称人工金标**；h023、h033 分歧已记录。生成脚本 `scripts/build_llm_judge_spotcheck.py`。
4. [x] **扩 holdout**：2026-12-20 19:00 轮次 —— 新增 `eval/test_questions.holdout_b_v0.jsonl` 15 道可回答题（b001–b015，fact 5 / how_to 6 / behavior 4）；`validate_questions.py` → questions 15 failures 0、quotes without chunk match 0、gold 全映射；115 条题面 unique 115。4 模式检索复评 `retrieval_holdout_b_v0`：hybrid_rerank Hit@1 .800 / Hit@5 1.000 / MRR .900 / nDCG .910；BM25 1.000 / .850；差 +.0500 CI [+.0000,+.1333] 含 0，不显著；n=15。**AI 起草、非盲测、未人工复核、不含拒答题、未做回答层** → 不替换主 holdout。另修 `render_report_md` 写死 35/50 题的问题，pytest 35 passed。
5. [x] **GitHub CI / 工程卫生**：2026-12-20 18:30 轮次 —— 新增 `.github/workflows/tests.yml`（push/PR：Python 3.12 → pip install -e ".[dev]" → python -m evidence_agent.cli build → python -m pytest -q）。**首次 Actions 运行 success**（run 50613687245，commit 9d028bd；install / rebuild chunks / pytest 步骤都 success）。本地先模拟：删除 chunks.jsonl 后 build 哈希一致 + 34 passed。README 已加 badge（有真实 run 支撑）。
6. [x] **作品集/手册小修**：2026-12-20 20:00 轮次 —— 新增 `docs/portfolio/POST_V2_UPDATES.md`（v2 后 4 个改口 + v0.4–v1.0 更新 + 仍未做）；修 README 方法段的“没有第二评委”旧说法；更新 `docs/portfolio/README.md`（不再说还没做 tool loop/embedding/扩题）、INTERVIEW_QA.md/.html 的 Q12/Q15/Q17 + 顶部晚注；DEMO_SCRIPT/demo README 加 v0.3 快照说明；portfolio.html 加注释指向更新。**v2 PDF 未改**（仍 11/10 页快照；没有重生成）。
7. [x] **成本/延迟记录**：2026-12-20 19:30 轮次 —— `eval/reports/cost_latency_v0.{md,json}` + `scripts/build_cost_latency_report.py`：默认 holdout answer 65,906 / judge 29,106 / 二审 33,385 tokens，延迟 P50/P95 786.6/1549.0ms；tool loop 111,125 (+68.6%) / 31,816 / 36,171，延迟 1080.4/1691.6ms；含 prompt/completion/cache 拆分、dev、检索延迟。**只报 token，不写货币价格**。
8. [x] **tool-loop 重复运行一致性**：2026-12-20 20:30 轮次 —— 同配置重跑 `answer_deepseek_tool_loop_holdout_rep2_v0`：correct 34/35、35/35 作答、15/15 拒答、citations_support 34/35，逐题判决与第 1 次 **35/35 一致**；第 2 轮触发同 h007/h017；answer tokens 110,283；P50/P95 1099.2/2562.5ms；文本非确定（22/50 answer 逐字同）。**仅 2 次运行，不能声称稳定；没重跑第二评审；不改主口径**。报告 `eval/reports/tool_loop_repeat_v0.md`。
9. [x] **holdout-B 回答层复评**：2026-12-20 21:00 轮次 —— `answer_deepseek_holdout_b_v0`（默认单轮，deepseek-chat judge）：14/15 correct（93.3%）、14/15 作答、among answered 14/14、citations_support 14/14；answer 20,067 / judge 11,387 tokens；P50/P95 681.7/1185.0ms。唯一未作答 b014（gold 2 个 chunk，top5 只命中 020）。同 judge、单次、无第二评审/重复、非盲测、未人工复核 → 不改主口径。
10. [x] **holdout-B 第二评审**：2026-12-20 21:30 轮次 —— `run_second_judge.py --report eval/reports/answer_deepseek_holdout_b_v0.json --stem answer_deepseek_holdout_b_judge2_v0`：14 条已作答，correct 14 vs 14、citations_support 14 vs 14，**均 14/14 一致（κ=1.0）**，无分歧 id，errors=0，tokens 12,240；b014 未作答不进二审。非人工金标。
11. [x] **cross-encoder top-30 单池重试**：2026-12-20 22:00 轮次 —— 只跑 RRF(BM25,BGE) top-30 池（`run_cross_encoder_top30_ab.py`；35×30=1050 对，bge-reranker-base CPU 12.4 min）：**MRR .757、Hit@1 .571、Hit@5 .971、nDCG .787、misses 1** → 比 top-10 CE (.789) 更差、未改善；vs hybrid_rerank MRR −.0977 CI [−.2095,+.0243] 含 0（不显著，方向负）。**hybrid_rerank top-30 池仍未做**（不再尝试全双池）。报告 `cross_encoder_top30_ab_holdout_v0.md`。
12. [x] **holdout-B 不可回答 5 题**：2026-12-20 22:30 轮次 —— `eval/test_questions.holdout_b_unanswerable_v0.jsonl`（bu001–bu005，Sentry / fastapi-pagination / i18n / TrustedHostMiddleware / Stripe webhook；40 篇语料从词检索 0 命中）；`validate_questions` failures 0。默认单轮 `run_answer_eval --no-judge` → **5/5 拒答**、errors 0、answer tokens 6,918、P50/P95 424.4/1203.2ms。仅 5 题、AI 起草、未人工复核、非盲测、无 judge → 不改变主 holdout 15/15。报告 `answer_deepseek_holdout_b_unanswerable_v0.*`。
13. [x] **holdout-B 回答层重复运行**：2026-12-20 23:00 轮次 —— 同配置第 2 次 `answer_deepseek_holdout_b_rep2_v0`：仍 **14/15 correct**、14/15 作答、引用支持 14/14；逐题判决 **15/15 一致**（仍 b014 未作答）；answer 文本 9/15 逐字同、cited ids 15/15 同；tokens 20,053 / judge 11,384；P50/P95 1081.9/2365.1ms。仅 2 次、n=15，不能称稳定；未重跑二审。报告 `holdout_b_repeat_v0.md`。
14. [x] **cross-encoder hybrid_rerank top-30 池**：2026-12-20 23:30 轮次 —— `run_cross_encoder_hybridpool_top30_ab.py`（pool=`retriever.search(q,'hybrid_rerank',top_k=30)`，35×30=1050 对，bge-reranker-base CPU 287.96s/5.8min）：**MRR .752、Hit@1 .571、Hit@5 .971、nDCG .784、misses 1** → 比同 pool baseline .855 低，未改善；vs baseline MRR −.1025 CI [−.2175,+.0213]（5胜11负19平）含 0。**两个 top-30 池都测完，均 negative**。报告 `cross_encoder_hybridpool_top30_ab_holdout_v0.md`。
15. [x] **全仓数据一致性回归**：2026-12-21 00:00 轮次 —— 新增 `tests/test_docs_consistency.py`（4 tests）：README 主 holdout 32/35、15/15、33/33、65,906、29,106、延迟；tool loop 34/35、111,125、延迟；holdout-B 14/15、20,067、5/5 拒答；检索 0.855/0.842/0.914、holdout-B .900/1.000、embedding .713 都与 `eval/reports/*.json` 对齐；README 39 个相对链接都存在。**pytest 39 passed**（35 + 4）。
16. [x] **GitHub Actions 最新状态复核**：2026-12-21 00:30 轮次 —— main 最近 20 个 runs **20/20 success**；最新 run 50647519418（head `26103cd`，attempt 1）success，job `pytest` 各步骤 success（Checkout → Python 3.12 → install → Rebuild chunks → Run tests）。无 token 日志下载 403，未读 CI 日志；本地 pytest 39 passed。只在 README/状态里记录，无代码变更。
17. [x] **作品集晚补：20:30 之后结果同步**：2026-12-21 01:00 轮次 —— 修 `docs/portfolio/README.md` 过时「还没做」（tool-loop 重复、top-30 双池已完成，删去）；`POST_V2_UPDATES.md` 标题时间扩至 12-21 00:30，修「其余项未重复」「top-30 未完成」，加 20:30–00:30 结果表（tool-loop 第二评审/重复、holdout-B 回答/二审/不可回答/重复、CE top-30 双池、docs consistency + CI 复核）；`INTERVIEW_QA.md`/`.html` 顶部加 00:30 补注。无新数字、未改 PDF/HTML 作品集 v2 快照；39 passed。
18. [x] **零分母 rate 返回 null（小 bug）**：2026-12-21 01:30 轮次 —— `src/evidence_agent/answer_eval.py` 的 `summarize_answer_rows` 原来在 `n_answerable==0` 或 `n_unanswerable==0` 时把对应 rate 写成 `0`（像真的 0%）；改回 `None`。更新 3 份已存 holdout-B 报告的 metrics（`answer_deepseek_holdout_b_v0` / `_rep2` 的 unanswerable_refusal_rate；`holdout_b_unanswerable_v0` 的 answerable_answered_rate），无关数字未动。新增 `tests/test_answer_eval.py::test_summarize_answer_rows_zero_denominator_rates_are_none` → pytest **40 passed**。
19. [x] **仓库卫生回归**：2026-12-21 02:00 轮次 —— 新增 `tests/test_repo_hygiene.py`（2 tests）：`.env` 不在 `git ls-files`，`.venv/` 无 tracked 文件，且 `.env`/`.venv/x` 被 git check-ignore；tracked 文本（327 files ≤2MB、跳过二进制）无 `sk-…`/`ghp_…`/PRIVATE KEY 常见模式 → pytest **42 passed**。

## 保护清单（任何轮次都不变）

- 命中 holdout：32/35 = 91.4%（LLM judge correct）；32/33 = 97.0%（among answered）；15/15 拒答；主 judge 33/33 引用支持、第二评审 32/33；h023 是主审 correct=false 且引用支持分歧；h033 边界偏宽。
- BM25 MRR@10 0.842，rerank 0.855，差 +0.013，bootstrap 95% CI 含 0，不能声称显著优于 BM25；3 个回答失败 = 3 个 top-5 miss。
- 42 pytest（2026-12-21：27 原有 + 7 tool-loop + 1 render 测试 + 4 docs 一致性测试 + 1 零分母 rate 测试 + 2 repo hygiene 测试）；40 篇文档；468 chunks；233 includes/164 docs_src。
- v0.4 tool loop（opt-in，2026-12-20 单次）：holdout **34/35 correct（+2）**、35/35 作答、15/15 拒答、引用支持 **34/35**、dev 35/35；主判 deepseek-chat 非人工、**不显著**；成本 answer tokens **+68.6%**；deepseek-reasoner 第二评审 correct/引用支持均 **35/35 一致（κ=1.0）**。不要把 34/35 写成主结果或稳定结论。
- v0.5 embedding A/B（holdout，单次）：BGE-small-zh embedding-only Hit@5 35/35、MRR@10 .713 < hybrid_rerank .855；RRF(BM25,BGE) MRR .852（CI 含 0）、Hit@5 35/35、nDCG .864；不得声称显著优于现行。
- v0.6 cross-encoder（holdout，缩减 top-10）：bge-reranker-base 重排 RRF(BM25,BGE) top-10 → MRR .789（低于前值 .852 / 现行 .855）、Hit@1 .629、Hit@5 .971 → **未改善**；top-30 双池尝试无数字被终止。不得声称 cross-encoder 有提升。
- v0.7 人工抽检表（2026-12-20）：`docs/reviews/llm_judge_spotcheck_v0.{md,csv}`，15/33 judged（h023、h033 + 13 random seed 20261220）；**人工栏 0/15，未人工复核，不得称人工金标**；填完并 commit 前不报人工结论。
- v0.8 CI（2026-12-20）：GitHub Actions `tests` 首次运行 success（run 50613687245，commit 9d028bd）；workflow 先重建 chunks 再 pytest；本地模拟 34 passed。badge 有真实 run 支撑。
- v0.9 holdout-B（2026-12-20，15 新可回答题，AI 起草+quote 程序校验）：hybrid_rerank Hit@5 1.000 / MRR .900；BM25 1.000 / .850；差 +.050 CI [+.000,+.133] 含 0 → 不得称显著；n=15、仅检索、非盲测、未人工复核、不含拒答题，**不得替代原 holdout**。
- v1.0 token 口径（2026-12-20）：默认 holdout answer 65,906 + 主判 29,106 + 二审 33,385；tool loop 111,125 (+68.6%) + 31,816 + 36,171；延迟见 `eval/reports/cost_latency_v0.md`。**只报 token，不折算货币价格**。
- v2 后口径（2026-12-20 晚）：`docs/portfolio/POST_V2_UPDATES.md` 是 v2 PDF 之后的权威更新；v2 PDF/HTML 是快照，未重生成。旧“没有第二评委 / 没有 tool loop / 未做 embedding A/B / 还没扩 holdout”已经过时；主口径仍 32/35。
- v0.4 重复运行（2026-12-20 20:30）：第 2 次 holdout 逐题 correct/citations_support 与第 1 次 35/35 一致（均 34/35）、15/15 拒答、35/35 作答；tokens 110,283；延迟 1099.2/2562.5ms。只有 2 次、n=35，不得称“稳定”；未重跑第二评审。
- v0.9b holdout-B 回答层（2026-12-20 21:00，默认单轮，n=15）：**14/15 correct**、14/15 作答、citations_support 14/14；b014 未作答（gold 2 个 chunk、top5 只 1 个）。同 judge、单次、非盲测、未人工复核；不得与原 holdout 32/35 并表当主结果。
- v0.9b holdout-B 第二评审（2026-12-20 21:30）：14 条已作答，correct 与 citations_support 均 14/14 一致（κ=1.0），tokens 12,240；仍非人工金标；b014 未作答未审。
- v0.7 CE top-30 单池重试（2026-12-20 22:00，仅 RRF 池）：MRR .757、Hit@1 .571、Hit@5 .971 → 未改善，比 top-10 CE 更差；vs hybrid_rerank −.0977 CI [−.2095,+.0243] 含 0。hybrid_rerank top-30 池未做。
- v0.9b holdout-B 不可回答 5 题（2026-12-20 22:30）：5/5 拒答，errors 0，tokens 6,918；仅 5 题、AI 起草、未人工复核、非盲测、无 judge，不改主 holdout 15/15。
- holdout-B 回答层重复（2026-12-20 23:00）：第 2 次仍 14/15 correct、14/15 作答、引用支持 14/14；逐题判决 15/15 一致，b014 仍未作答；仅 2 次、n=15，不能称稳定；未重跑二审。
- v0.8 CE hybrid_rerank top-30 pool（2026-12-20 23:30）：MRR .752、Hit@1 .571、Hit@5 .971 → 未改善；vs baseline .855 −.1025 CI [−.2175,+.0213] 含 0；两个 top-30 池都 negative，不得声称 CE 提升。
- 不要把 RAG 说成自主规划 Agent；不要声称生产级、真实用户、人工金标。
