# EvidenceAgent

[![tests](https://github.com/zhengzenglin51-commits/EvidenceAgent/actions/workflows/tests.yml/badge.svg)](https://github.com/zhengzenglin51-commits/EvidenceAgent/actions/workflows/tests.yml)

> **GitHub 仓库**：<https://github.com/zhengzenglin51-commits/EvidenceAgent>
> **Gitee 镜像（国内）**：<https://gitee.com/zzl44021/EvidenceAgent>（main 同步；主仓仍是 GitHub）
> **作品集**：[EvidenceAgent 作品集（11 页 PDF）](docs/portfolio/EvidenceAgent_作品集_郑增林_v2.pdf) · **面试问答手册**：[Agent 开发工程师面试问答手册（10 页 PDF）](docs/portfolio/Agent开发工程师_面试问答手册_郑增林_v2.pdf)
> **3 分钟演示**：[观看 EvidenceAgent 演示视频](docs/demo/EvidenceAgent_3min_demo.mp4)（1280×720 · 约 3:05 · 中文合成旁白与字幕）

**每个答案，都有证据。** 一个面向 FastAPI 官方中文教程的可验证 RAG 知识库 Agent：先检索证据，再组织回答；引用可点回原文，证据不足就拒答。

![EvidenceAgent 首页](docs/screenshots/home-v0.png)

> 状态：v0.3 / Day 3 可运行增量。评测时配置了本地 `DEEPSEEK_API_KEY`，用 `deepseek-chat` 完成 dev + holdout 回答层评测；判分来自同模型 LLM-as-judge，不是人工金标。检索与回答分开汇报。
>
> v0.4（2026-12-20）：**opt-in 有界 `search_docs` tool loop 实验**（默认关闭）已实现并完成 dev→holdout 首轮真实 LLM 对比：holdout 32/35→34/35 correct（主判 deepseek-chat，第二评审 deepseek-reasoner 35/35 一致；单次、不显著），answer tokens +68.6%；主结果口径仍是默认单轮的 32/35。见 [tool_loop_v0.md](eval/reports/tool_loop_v0.md)。
>
> v0.5（2026-12-20）：**真实预训练 embedding A/B（holdout）**：BGE-small-zh embedding-only Hit@5 1.000（35/35）但 MRR@10 0.713，低于现行 hybrid_rerank 0.855；探索性 RRF(BM25,BGE) MRR 0.852（CI 含 0，不显著）、Hit@5 1.000。未改默认检索（cross-encoder 另见 v0.6）。见 [embedding_ab_holdout_v0.md](eval/reports/embedding_ab_holdout_v0.md)。
>
> v0.6（2026-12-20）：**cross-encoder 重排 A/B（缩减 top-10 协议）**：`bge-reranker-base` 重排 v0.5 的 RRF(BM25,BGE) frozen top-10 后，MRR@10 0.852→0.789、Hit@1 0.743→0.629、Hit@5 1.000→0.971 → **本轮没有改善**；原 top-30 双池运行 CPU >11 分钟无结果，已终止。见 [cross_encoder_ab_holdout_v0.md](eval/reports/cross_encoder_ab_holdout_v0.md)。
>
> v0.9（2026-12-20）：**扩 holdout**：新增 15 道可回答的 holdout-B 题（quote 程序校验 15/15 映射 gold，题面无重复），4 模式复评 **hybrid_rerank Hit@5 1.000 / MRR@10 0.900**、BM25 1.000 / 0.850（差 +0.050，CI 含 0，不显著）；**非盲测、未人工复核、不替换主结果**。见 [holdout_b_v0.md](eval/reports/holdout_b_v0.md)。
>
> v0.9 回答层（21:00）：holdout-B 默认单轮 **14/15 correct**（93.3%）、14/15 作答、引用支持 14/14；b014 因 top-5 只覆盖 2 个 gold 中的 1 个而拒答。主判 deepseek-chat + 第二评审 deepseek-reasoner 14/14 一致（κ=1.0）；单次、非盲测、未人工复核。
>
> v0.9 不可回答（22:30）：新增 5 道语料外问题 → **5/5 拒答**（Sentry / fastapi-pagination / i18n / TrustedHostMiddleware / Stripe webhook）。仅 5 题、AI 起草、未人工复核。

## 现在有什么

- **固定语料**：FastAPI 官方中文文档 `tutorial` 40 篇，commit `be154114d8e42cb8700f6da5e674581ee45acca0`（0.168.3），40 篇文档切为 **468 个证据块**（标题感知；展开 233 处 include、164 个去重 docs_src 文件）。
- **四种可对比检索**：BM25、字符 n-gram TF-IDF → SVD 向量、RRF 混合、特征重排。v0.5 另做了 BGE-small-zh 真实 embedding 的 holdout A/B（检索侧实验，未改默认检索）。
- **真实评测**：两套各 50 题（dev + 独立 holdout，各 35 可回答 + 15 不可回答）；检索侧有 Hit@1/5、Recall@5、MRR@10、nDCG@10、P50/P95 延迟。
- **回答编排**：`检索 → 证据 → 回答 → 引用校验 → 拒答`；产出答案、引用 JSON、证据列表与 trace。
 - **v0.4 有界 tool loop（实验，默认关闭）**：可选 `tool_loop=True`，最多 2 轮 `search_docs`，LLM 判断证据缺口 → 改写 query → 新证据去重合并（≤10 条）→ 同一套引用校验。首次实测（holdout 32/35→34/35 correct，引用支持 33/33→34/35，answer tokens +68.6%；第二评审 35/35 一致；单次、不显著）见 [tool_loop_v0.md](eval/reports/tool_loop_v0.md)。
- **两种回答模式**：`extractive` 离线抽取基线（无需 Key，可复现）；`deepseek` JSON 生成 + 引用编号校验（需要 Key）。
- **可演示界面**：EvidenceAgent Console（默认 `serve` 端口 8000；本次运行截图临时用 8765），支持 SSE 阶段事件、证据卡片、引用点击、执行轨迹。
- **GitHub Actions 测试（2026-12-20）**：`.github/workflows/tests.yml` 在 push / PR 时跑 Python 3.12 → `pip install -e ".[dev]"` → `python -m evidence_agent.cli build`（`chunks.jsonl` 不入库，从 pinned 语料重建 468 chunks）→ `python -m pytest -q`。本地已按同步骤模拟（重建 hash 一致、34 passed）；首次 GitHub Actions 运行 **success**（[run 50613687245](https://github.com/zhengzenglin51-commits/EvidenceAgent/actions/runs/50613687245)，2026-12-20，commit `9d028bd`，install / rebuild / pytest 步骤都 success）。2026-12-21 00:00 新增 `tests/test_docs_consistency.py`：README 核心数字与存储报告一致 + README 相对链接均存在 → 当时 **39 passed**。2026-12-21 01:30 修 `summarize_answer_rows` 零分母 rate 返回 0→None，加 1 个回归测试 → **40 passed**。2026-12-21 02:00 新增 2 个仓库卫生测试（`.env`/`.venv` 未 tracked 且被 ignore；tracked 文本无常见 secret 模式）→ **42 passed**。2026-12-21 00:30 复核：最近 20 次 main 的 GitHub Actions runs **20/20 success**；最新为 [run 50647519418](https://github.com/zhengzenglin51-commits/EvidenceAgent/actions/runs/50647519418)（`26103cd`，pytest job 的 Rebuild chunks / Run tests 步骤 success；日志下载 403 未读，未核对 CI 的 39 数字）。

![EvidenceAgent 回答页](docs/screenshots/answer-deepseek-v0.png)

<sub>上图：真实 `deepseek-chat` 回答；校验通过的 [E#] 引用在正文中显示为浅绿色可点击小标签。</sub>

## 快速开始

要求：Python 3.12。以下命令适用于 Windows PowerShell（本项目在 Windows 上验证；macOS/Linux 请改用 `.venv/bin/` 下的对应命令）。首次安装依赖约需几分钟。

```powershell
git clone https://github.com/zhengzenglin51-commits/EvidenceAgent.git
cd EvidenceAgent
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\evidence-agent.exe build
.\.venv\Scripts\evidence-agent.exe eval
.\.venv\Scripts\evidence-agent.exe ask "怎么用 Field 给 Pydantic 模型字段添加校验和元数据？" --mode deepseek
.\.venv\Scripts\evidence-agent.exe serve --port 8000
```

打开 <http://127.0.0.1:8000>。若要在浏览器里自动提问，可加 `?q=你的问题&mode=deepseek&retrieval=hybrid_rerank`。

### 启用 DeepSeek 生成 / 复现回答层评测

Key 只放本地 `.env`（已在 `.gitignore`）；**不要把 Key 提交或贴在对话里**。首次使用时把 `.env.example` 复制为 `.env`，填入你自己的 `DEEPSEEK_API_KEY`；没有 Key 时可用 `extractive` 离线模式，`serve` 后在 Key 存在时默认 `auto → deepseek`。

```powershell
# dev：调试 prompt（只用于迭代，不作为泛化数字）
.\.venv\Scripts\python.exe scripts\run_answer_eval.py --questions eval\questions.jsonl --stem answer_deepseek_v0
# holdout：锁定后验证（未用于调参）
.\.venv\Scripts\python.exe scripts\run_answer_eval.py --questions eval\test_questions.v0.jsonl --stem answer_deepseek_holdout_v0
```

脚本逐题调用 `deepseek-chat`（temperature=0，top_k=5）生成答案，再用同一个 `deepseek-chat` 按固定 rubric 做 LLM-as-judge，对照作者写的 `reference_answer` 与被引 excerpt。**这不是人工金标**：同模型自评可能偏宽，reference 也是作者/AI 初稿。主判是 `deepseek-chat`；已补 `deepseek-reasoner` 同 rubric 第二评审（holdout 33 条：correct 一致 33/33、引用支持 32/33），仍不是人工逐题复核（人工抽检表 0/15 已填）。结果见下方“回答层”。

## 评测结果（真实数字，2026-12-19）

**检索与回答分开汇报。** 两套各 50 题（35 可回答 + 15 不可回答）：**dev** 用于找问题与选方案（不是最终数字）；**holdout** 是方案固定后另写的新题，未用于调参、未用于选阈值，引用成绩以它为主。两套题与 quote 都是 AI 起草并程序校验，仍需要人工复核。

### 回答层 · DeepSeek holdout（LLM-as-judge，非人工金标）

配置本地 Key 后，`deepseek-chat` 对 holdout 逐题作答，再由同一个 `deepseek-chat` 按固定 rubric 判分（对照作者参考答案 + 被引 excerpt）。另用 `deepseek-reasoner` 按同一 rubric 复判 33 条已作答样本，作为第二评审。

| 指标 | 结果 |
|---|---:|
| 可回答题有作答 | 33/35 = 94.3% |
| 回答正确（按 35 道可回答题；2 条拒答计错） | **32/35 = 91.4%** |
| 回答正确（已作答的 33 条中） | 32/33 = 97.0% |
| 不可回答题拒答 | **15/15 = 100%** |
| 被引证据支持率（33 条已作答） | **33/33 = 100%**（主 judge；第二评审 32/33） |
| 回答延迟 P50 / P95（含检索与模型请求） | 786.6 / 1549.0 ms |
| answer tokens / judge tokens | 65,906 / 29,106 |

- **失败全部与检索有关**：3 道 top-5 未命中 gold 的可回答题正是全部失败（h007、h017 被模型拒答；h023 被 judge 判为不完整/错误）。检索 top-5 命中的 32 道可回答题：**32/32 judged correct**。
- Wilson 95% CI：32/35 ≈ 77.6–97.0%；33/33 引用支持 ≈ 89.6–100%；15/15 拒答 ≈ 79.6–100%。n 很小，点估计不能当稳定能力。
- 独立只读复核通读 33 条 judged：31 条无争议；边界偏宽的 h033（漏 SSE 事件内部格式）严格可降为 31/33 ≈ 88.6%；未发现明确错判。
- **第二评审一致性（2026-12-20）**：`deepseek-reasoner` 用同一 rubric 重判 33 条已作答样本：correct 判定 **33/33 一致**（均 32/33，Cohen's κ=1.0）；citations_support **32/33 一致**——唯一分歧 h023（主审 true、二审 false；两审仍均判 correct=false）。主审 33/33 引用支持不能当作稳定结论。
- 同 judge 的离线抽取基线（holdout）：回答正确 **11/35 = 31.4%**（among answered 11/31 = 35.5%），拒答 9/15 = 60%，引用支持 24/31 = 77.4%。
- **LLM-as-judge caveats**：答题和主判都用 `deepseek-chat` 同一 endpoint、temperature 0、每问单次；已加同 rubric 的 `deepseek-reasoner` 第二评审（correct 一致 33/33，引用支持 32/33），但仍是同一 provider、同一作者/AI reference；没有人工逐题复核、第三方独立金标或重复运行一致性指标；`citations_support` 只看被引 excerpt 是否支持关键事实，不评引用是否最优或完整，且只覆盖 33 条作答，不覆盖拒答。
- **人工抽检表（待填，0/15）**：从 33 条 judged 取 15（h023、h033 强制 + 13 条固定种子随机；含 question / reference / answer / 引用 / 主审+二审决定），人工栏留空。见 [llm_judge_spotcheck_v0.md](docs/reviews/llm_judge_spotcheck_v0.md) / [CSV](docs/reviews/llm_judge_spotcheck_v0.csv)。**尚未人工复核，不能称人工金标**。

完整结果：[answer_deepseek_holdout_v0.md](eval/reports/answer_deepseek_holdout_v0.md) · [第二评审报告](eval/reports/answer_deepseek_holdout_judge2_v0.md) · [answer_extractive_holdout_v0.md](eval/reports/answer_extractive_holdout_v0.md)（同 judge 基线）。**dev 回答层**：34/35 正确（97.1%）、15/15 拒答、35/35 引用支持（[answer_deepseek_v0.md](eval/reports/answer_deepseek_v0.md)）——只用于调试，泛化引用只取 holdout。

### v0.4 有界 tool loop · opt-in 首轮实测（2026-12-20，主判 + 第二评审）

`tool_loop=True`（默认关闭）允许最多 2 轮 `search_docs`：首轮证据不够时，模型按缺口改写 query 再搜。用同一 `deepseek-chat` rubric 判分、dev + holdout 各 50 题、**首轮单次运行**（dev 跑完未改 prompt 即跑 holdout）：

| 指标（holdout） | 默认单轮（主结果） | tool_loop=True |
|---|---:|---:|
| 回答正确（35 可回答） | 32/35 = 91.4% | **34/35 = 97.1%** |
| 有作答 | 33/35 | 35/35 |
| 不可回答拒答 | 15/15 | 15/15 |
| 被引证据支持（已作答） | 33/33 | **34/35 = 97.1%** |
| answer tokens | 65,906 | 111,125（+68.6%） |
| 延迟 P50 / P95 ms | 786.6 / 1549.0 | 1080.4 / 1691.6 |

- 改善来自 **h007、h017**：首轮证据不足 → 第 2 轮改写 query → 找回 gold → judged correct。**h023 仍 incorrect**，且 `citations_support` 由 true 变 false → 引用支持 33/33→34/35（不是全面变好）。
- dev 同步 34/35→35/35 correct（只用于调试，不作泛化）；可回答题中只有 1/35（dev）、2/35（holdout）真的触发第 2 轮，15/15 不可回答题都走了第 2 轮并仍拒答。
- **单次、同一 LLM judge、非人工金标**：正确数 32→34（2 得 0 失），exact McNemar p=0.5，**不显著**；成本 +68.6% answer tokens。32/35 的默认单轮口径不变，34/35 是 opt-in 变体的首轮观测。详见 [tool_loop_v0.md](eval/reports/tool_loop_v0.md)。
- **第二评审（16:30）**：`deepseek-reasoner` 同 rubric 复判 35 条已作答：correct 34/35、citations_support 34/35，均与主审 **35/35 一致**（Cohen's κ=1.0），分歧 id 空；h007/h017 二审 True/True，h023 二审 False/False；tokens 36,171。仍是同 provider 家族的 LLM judge，非人工金标。
- **重复运行（20:30）**：同配置再跑一次 holdout，**逐题判决与第 1 次一致**（correct 35/35 一致，均 34/35；citations_support 35/35 一致；第 2 轮触发 h007/h017 相同）；answer tokens 110,283，P50/P95 1,099.2/2,562.5 ms。文本非逐字确定（22/50 answer 相同）；只有 2 次、n=35，不能声称稳定，也没重跑第二评审。见 [tool_loop_repeat_v0.md](eval/reports/tool_loop_repeat_v0.md)。

### 成本 / 延迟口径（2026-12-20，只报 token，不写价格）

- Holdout 默认单轮：answer **65,906** tokens（题均 1,318.1；已作答题均 1,997.2）+ 主 judge 29,106 + 第二评审 33,385；端到端延迟 P50/P95 **786.6 / 1,549.0 ms**。
- Holdout tool loop：answer **111,125** tokens（+68.6%，题均 2,222.5）+ 主 judge 31,816 + 第二评审 36,171；延迟 **1,080.4 / 1,691.6 ms**。
- 完整定义、prompt/completion 拆分、cache hit、dev 与检索层延迟见 [cost_latency_v0.md](eval/reports/cost_latency_v0.md) / [JSON](eval/reports/cost_latency_v0.json)。**不折算货币价格**。

### 检索层 · holdout 主结果（35 道可回答题）

| 模式 | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 | P50 / P95 延迟 |
|---|---:|---:|---:|---:|---:|---:|
| BM25 | 0.771 | 0.914 | 0.862 | 0.842 | 0.839 | 1.17 / 2.04 ms |
| TF-IDF 向量（SVD 128d） | 0.543 | 0.857 | 0.757 | 0.682 | 0.694 | 4.21 / 4.50 ms |
| 混合 RRF | 0.686 | 0.914 | 0.862 | 0.800 | 0.806 | 5.90 / 6.62 ms |
| 混合 + 特征重排 | 0.800 | 0.914 | 0.862 | 0.855 | 0.841 | 5.98 / 6.60 ms |

Holdout 上：混合 + 特征重排的 MRR@10 0.855，BM25 0.842，差 +0.013；Hit@1 28/35 vs 27/35；Hit@5 都是 32/35。配对 bootstrap（5000 次）的 MRR 差 95% CI 为 [-0.008, +0.046]，2 胜 2 负 31 平——**不能声称显著优于 BM25**。3 道题 gold 不在 top 5（h007 / h017 / h023），其中 h007 不在 top 10。**BM25 是强 baseline，这就是结果。** 这不是通用能力证明，也不是回答准确率。

完整报告：[eval/reports/retrieval_holdout_v0.md](eval/reports/retrieval_holdout_v0.md)。

### 真实 embedding A/B · holdout（v0.5 实验，2026-12-20）

`BAAI/bge-small-zh-v1.5`（512 维，CPU，cosine；文本构造与 TF-IDF 相同）在同一 locked holdout 35 题上对比现行检索（未调参、未改默认模式）：

| 模式 | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 |
|---|---:|---:|---:|---:|---:|
| 混合 + 特征重排（现行主结果） | 0.800 | 0.914 | 0.862 | 0.855 | 0.841 |
| **BGE-small-zh embedding-only** | 0.514 | **1.000** | 0.924 | 0.713 | 0.756 |
| RRF(BM25, BGE)（探索） | 0.743 | **1.000** | 0.962 | 0.852 | 0.864 |

- embedding-only 把 3 个 top-5 miss 全拉回 top-5（Hit@5 35/35；h007/h017/h023 排第 3/2/3），但 Hit@1 18/35 vs 28/35、MRR@10 0.713 vs 0.855 → **不能声称胜过现行 hybrid_rerank**（配对 bootstrap CI [−0.248, −0.041] 全在 0 以下）。
- 探索性 RRF(BM25, BGE) 的 MRR 0.852 与现行 0.855 持平（差 −0.0025，CI 含 0，不显著），Hit@5 35/35、nDCG@10 0.864 更高（+3 的 Hit@5 提升 exact McNemar p=0.25，也不显著）。**未接默认模式、未做回答层评测**（cross-encoder 另见 v0.6）。
- 延迟粗测：query embedding 中位 9.6 ms（P95 12.7 ms）；468 chunks 编码 15.03 s。详见 [embedding_ab_holdout_v0.md](eval/reports/embedding_ab_holdout_v0.md)。

### cross-encoder 重排 A/B · holdout（v0.6 实验，2026-12-20）

`BAAI/bge-reranker-base`（CrossEncoder，CPU，max_length 512）只重排 v0.5 `RRF(BM25,BGE)` 的 frozen top-10（缩减协议；**top-30 双池运行在产出前被终止，无数字**）：

| 模式 | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 |
|---|---:|---:|---:|---:|---:|
| 混合 + 特征重排（现行主结果） | 0.800 | 0.914 | 0.862 | 0.855 | 0.841 |
| RRF(BM25, BGE) top-10（重排前） | 0.743 | 1.000 | 0.962 | 0.852 | 0.864 |
| + bge-reranker-base 重排 top-10 | 0.629 | 0.971 | 0.943 | 0.789 | 0.821 |

- **本轮没有改善**：MRR 0.852→0.789，Hit@1 0.743→0.629，Hit@5 1.000→0.971（h007 从 rank 1 掉到 8）。vs hybrid_rerank 的 MRR 差 −0.0656，CI [−0.176, +0.053] 含 0（不显著，方向为负）。
- 每 query CE 重排中位 2665 ms（P95 2983 ms）。未调参、未改默认检索、未跑回答层。详见 [cross_encoder_ab_holdout_v0.md](eval/reports/cross_encoder_ab_holdout_v0.md)。
- **top-30 单池重试（22:00）**：只补跑 RRF(BM25,BGE) top-30 池（1050 对，CE 12.4 min），MRR@10 **0.757**、Hit@1 0.571、Hit@5 0.971 → 比 top-10 CE 还低，未改善（vs hybrid_rerank MRR −0.0977，CI [−0.2095, +0.0243]，含 0）。详见 [cross_encoder_top30_ab_holdout_v0.md](eval/reports/cross_encoder_top30_ab_holdout_v0.md)。
- **hybrid_rerank top-30 池（23:30）**：补完双池的另一半，同法 CE → MRR **0.752**、Hit@1 0.571、Hit@5 0.971（vs 同 pool baseline −0.1025，CI [−0.2175, +0.0213]，含 0）→ 未改善。**两个 top-30 池都测完、都 negative**。详见 [cross_encoder_hybridpool_top30_ab_holdout_v0.md](eval/reports/cross_encoder_hybridpool_top30_ab_holdout_v0.md)。

### 开发集检索（用于找问题，不用来吹成绩）

| 模式 | Hit@5 | MRR@10 |
|---|---:|---:|
| BM25 | 1.000 | 0.843 |
| TF-IDF 向量 | 0.857 | 0.623 |
| 混合 RRF | 1.000 | 0.829 |
| 混合 + 特征重排 | 1.000 | 0.855 |

开发集比 holdout 乐观（例如 Hit@5 从 1.000 掉到 0.914），所以**不引用 dev 当泛化成绩**。完整报告：[eval/reports/retrieval_v0.md](eval/reports/retrieval_v0.md)。

### Holdout B · 新增 15 道可回答题（2026-12-20，补充集）

- 新题文件：[test_questions.holdout_b_v0.jsonl](eval/test_questions.holdout_b_v0.jsonl)（`b001`–`b015`，15 条全部 answerable）；`validate_questions.py` → 15/15 quote 可映射 gold、0 failures；dev+holdout 100 题 + 这 15 题题面共 115 条全部不重复。
- 用现成 4 模式复评（未调参）：BM25 Hit@5 1.000 / MRR@10 0.850；TF-IDF 向量 0.867 / 0.602；混合 RRF 1.000 / 0.889；**混合+特征重排 1.000 / 0.900**。hybrid_rerank−BM25 的 MRR 差 +0.0500，95% CI [+0.0000, +0.1333]，2 胜 0 负 13 平 → CI 含 0，**仍不能声称显著改善**。
- **非盲测、AI 起草、未人工复核**：本轮看过教程原文后新写，不替换原 locked holdout 的主结果；只做检索复评（15 可回答，无拒答题）。顺带修了 `render_report_md` 写死 35/50 题的模板问题（新增测试；当时 35 passed，现在是 39）。
- **回答层（21:00 补跑，默认单轮）**：**14/15 correct（93.3%）**、14/15 作答（93.3%）、among answered 14/14；引用支持 14/14（judged）；answer 20,067 / judge 11,387 tokens；P50/P95 681.7 / 1185.0 ms。唯一未作答 **b014**：gold 有 2 个 chunk，top-5 只命中 `query-params-str-validations::020` → 证据不足拒答。**同 deepseek-chat judge、单次、非盲测**；不能与原 holdout 的 32/35 并表，也不改主口径。
- **第二评审（21:30）**：`deepseek-reasoner` 同 rubric 复判 14 条已作答：correct 与 citations_support 均 **14/14 一致（κ=1.0）**、tokens 12,240、errors=0；b014 未作答不进入二审。仍非人工金标。
- **不可回答 5 题（22:30）**：新增 `test_questions.holdout_b_unanswerable_v0.jsonl`（bu001–bu005：Sentry、fastapi-pagination、i18n、TrustedHostMiddleware、Stripe webhook；语料 0 命中）。默认单轮 → **5/5 拒答（100%）**，errors=0，answer tokens 6,918，P50/P95 424.4/1203.2ms。仅 5 题、AI 起草、未人工复核、无 judge；不改主 holdout 15/15。
- **重复运行（23:00）**：同配置第 2 次仍 14/15 correct、14/15 作答；逐题判决 15/15 一致（b014 仍未作答），cited ids 15/15 相同，answer 文本仅 9/15 逐字相同。tokens 20,053 / judge 11,384；P50/P95 1,081.9/2,365.1ms。仅 2 次、n=15，不能称稳定；未重跑二审。见 [holdout_b_repeat_v0.md](eval/reports/holdout_b_repeat_v0.md)。

详见 [holdout_b_v0.md](eval/reports/holdout_b_v0.md)、[retrieval_holdout_b_v0.md](eval/reports/retrieval_holdout_b_v0.md) 与 [answer_deepseek_holdout_b_v0.md](eval/reports/answer_deepseek_holdout_b_v0.md)。

### 离线抽取基线的门控（holdout 诊断，不是回答准确率）

- 确定性门控（`min_coverage=0.40`）：可回答 31/35 有回答（4 误拒），不可回答 9/15 拒答（6 误答）。这个阈值是看 dev 后选的，holdout 未再调。
- 同 judge 的 holdout 语义结果：正确 11/35 = 31.4%，among answered 11/31 = 35.5%，拒答 9/15 = 60%，引用支持 24/31 = 77.4%。
- 引用编号按构造与用到的证据一致（不是独立质量指标）；不代表语义支持，也不代表回答正确。

详见 [extractive_baseline_holdout_v0.md](eval/reports/extractive_baseline_holdout_v0.md) 与 [extractive_baseline_v0.md](eval/reports/extractive_baseline_v0.md)。

## 工作方式

```mermaid
flowchart LR
  Q[用户问题] --> R[search_docs]
  R --> B[BM25]
  R --> V[字符 n-gram TF-IDF → SVD 向量]
  B --> F[RRF 融合]
  V --> F
  F --> RR[特征重排 top 30 → top 5]
  RR --> E[EvidenceAgent]
  E --> X{回答模式}
  X -->|deepseek| L[DeepSeek JSON: answer + cited_evidence]
  X -->|extractive| EX[句子覆盖度抽取 + 门控]
  L --> C[引用编号校验]
  EX --> C
  C --> O[答案 · 引用 · 证据 · trace]
```

- `search_docs` 返回带 `chunk_id`、来源文件、标题路径、官网链接的 top-k 证据。
- `deepseek` 模式只允许模型看这 top-k 证据；模型必须返回 JSON 的 `answer` 与 `cited_evidence`。引用了不存在的编号，或 `sufficient=false`，就变成拒答。
- `extractive` 模式不调用大模型：按问题词覆盖度选句、附 `[E#]` 引用，用启发式覆盖度门控。它只是 baseline，不是最终回答能力。
- Web 的 `/api/ask/stream` 用 SSE 发送 `status → evidence → answer → trace → done` 阶段事件。**当前是计算完成后依次发出阶段事件，不是逐 token 流式**；后续可改成真正的增量输出。

## 目录

```text
evidence-agent/
  PROJECT_BRIEF.md              # 范围、验收标准、2 小时/天里程碑
  src/evidence_agent/
    corpus.py                   # 标题感知切片 + docs_src 代码片段展开
    retrieval.py                # BM25 / 向量 / RRF / 特征重排
    answer.py                   # EvidenceAgent: 抽取/DeepSeek + 引用校验
    answer_eval.py              # 回答层评测：LLM judge 指标与报告
    evaluation.py               # 检索评测与 Markdown 报告
    api.py                      # FastAPI + SSE + 静态页
    cli.py                      # build / stats / ask / eval / serve
  web/                          # 无外部依赖的单页 console
  data/raw/fastapi-zh/          # 40 篇 pinned 文档
  data/processed/chunks.jsonl   # 468 个可重建 chunks
  eval/questions.jsonl          # dev 50 题（35 可回答 + 15 不可回答）
  eval/test_questions.v0.jsonl  # 独立 holdout 50 题（未用于调参）
  eval/reports/                 # 检索 + 回答评测 JSON/Markdown（dev + holdout）
  scripts/run_answer_eval.py    # 回答层评测命令入口
  scripts/run_second_judge.py   # deepseek-reasoner 同 rubric 第二评审
  scripts/run_tool_loop_probe.py  # v0.4 oracle rewrite 上限探针（不是成绩）
  scripts/run_embedding_ab.py   # v0.5 BGE-small-zh 真实 embedding holdout A/B
  scripts/run_cross_encoder_ab.py  # v0.6 bge-reranker-base 重排 top-10 A/B（缩减）
  docs/                         # 架构、Day1–4 记录、演示脚本、作品集、简历草稿
  tests/                        # 34 tests (27 + 7 tool-loop)
```

## 已经做过 / 下一步

**Day 1 完成：** 固定语料 → 切片 → 四路检索 → 第一轮评测 → 50 题初稿 → 离线回答基线 → API/SSE/UI → 27 个测试通过。

**Day 2 已完成：** 独立 holdout 50 题（未用于调参，跑出 0.914 Hit@5 等更保守结果）；paired bootstrap CI；答案层评测脚本 + LLM judge 指标；3 分钟演示脚本；复核对 tokenizer / 延迟 / 引用校验等修正。

**Day 3 已完成：** 配置本地 Key → 真实 `deepseek-chat` 跑完 dev + holdout 回答层评测 → 同 judge 离线基线对比 → Wilson CI / 失败归因 → 独立只读复核 33 条 judged → 把真实回答层指标写进简历 v5（仍 1 页）。

**2026-12-20 已发布：** GitHub 公开仓库 <https://github.com/zhengzenglin51-commits/EvidenceAgent>；3 分钟演示视频；简历 v5 的 GitHub 链接；作品集 v2 + 第二评审（deepseek-reasoner，同 rubric）。

**还能继续做：** 人工逐题复核 LLM judge；换 reranker/池大小要在 dev 上选再回 holdout 验证；tool-loop 重复运行一致性；扩充 held-out 题量；真声重录演示。

## 局限

- 默认检索的向量基线是字符 n-gram TF-IDF + SVD（不是预训练 embedding）。v0.5 在 holdout 上另测了 BAAI/bge-small-zh-v1.5：embedding-only Hit@5 1.000 / MRR@10 0.713，低于现行 hybrid_rerank 的 0.855；探索性 RRF(BM25,BGE) MRR 0.852（CI 含 0）。默认特征重排仍是透明规则，不是 cross-encoder；v0.6 用 `bge-reranker-base` 做过一次缩减协议（frozen RRF(BM25,BGE) top-10）的 cross-encoder 重排 A/B，**没有改善**（MRR 0.852→0.789）；后来补测 top-30 的两个池（RRF 池 MRR .757、hybrid_rerank 池 .752），**也都未改善**。
- 检索延迟是单机、暖机后、每条问题 3 次进程内 `search` 的中位数；不含索引构建（约 1.5 s）、回答时间、网络或 UI。P50/P95 会随运行波动。
- 两套各 50 题均由 AI 起草并程序校验 quote 可命中；holdout 未用于调参，但尚未经过人工复核。
- 当前代表性数字是 **holdout**：检索 Hit@5 0.914、rerank MRR@10 0.855（CI 含 0）；回答正确 32/35（LLM-as-judge）。dev（Hit@5 1.000、回答 34/35）更乐观，不引用它作为泛化成绩。
- 回答层主判为同模型 LLM-as-judge；已做同 rubric 的 `deepseek-reasoner` 第二评审（correct 一致 33/33；引用支持 32/33 一致）。但仍无人工逐题复核、第三方金标或重复运行一致性检验；h033 是边界偏宽，严格可降为 31/33（88.6%）。
- 语料只覆盖 FastAPI 中文 tutorial 的 40 篇，不含 advanced/reference/dependencies 子目录，不能回答这些范围外的问题。
- 回答评测的 3 个失败全部对应 3 个 retrieval top-5 miss；改善方向首先是检索。
- LLM-as-judge 的 `citations_support` 只看被引 excerpt 能否支持关键事实，不评引用是否最优或完整；主 judge 33/33、第二 judge 32/33，只覆盖已作答样本。

## 语料与许可

FastAPI 文档来自 <https://github.com/fastapi/fastapi>，固定 commit `be154114d8e42cb8700f6da5e674581ee45acca0`，MIT License；原始清单见 [data/raw/source_manifest.json](data/raw/source_manifest.json)，许可全文见 [data/raw/fastapi-LICENSE.txt](data/raw/fastapi-LICENSE.txt)。


## 作品集与面试材料

- [EvidenceAgent 作品集（11 页 PDF）](docs/portfolio/EvidenceAgent_作品集_郑增林_v2.pdf)
- [Agent 开发工程师面试问答手册（10 页 PDF）](docs/portfolio/Agent开发工程师_面试问答手册_郑增林_v2.pdf)
- [作品集包的说明与设计逻辑](docs/portfolio/README.md)
- [v2 之后的口径更新（2026-12-20 晚）](docs/portfolio/POST_V2_UPDATES.md) — v2 PDF 是当天白天快照，后续 tool loop / embedding / holdout-B / CI / token 结果看这里。
