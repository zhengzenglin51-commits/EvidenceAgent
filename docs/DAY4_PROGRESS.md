# Day 4 Progress Log — 2026-12-20

> 起点：GitHub、3 分钟演示、简历 GitHub 链接已上线。本轮补第二评审并更新作品集/手册到 v2。

## 完成

- [x] 验证 GitHub 公开仓库可读：`https://github.com/zhengzenglin51-commits/EvidenceAgent`（public，main 同步；local remote main == origin/main）。
- [x] 核查 tracked files：`.env` 未入库、`.venv` 未入库；281 个 tracked files 中无 secret/env 命中。
- [x] **第二评审**：新增 `scripts/run_second_judge.py`，用 `deepseek-reasoner` 按同一 rubric 重判 33 条已作答样本。结果：`correct` 判定 33/33 一致（均 32/33，Cohen's κ=1.0）；`citations_support` 32/33 一致 —— 唯一分歧 h023（主审 true、二审 false；两审仍均判 correct=false）。33,385 judge tokens。报告：`eval/reports/answer_deepseek_holdout_judge2_v0.{json,md}`。
- [x] 修正口径：`33/33 引用支持` 是主 judge 数字；第二评审为 32/33；不能再写“无第二评委”。
- [x] **作品集 v2**（11 页）：加入 GitHub/演示真实链接、发布完成状态、第二评审 caveat。
- [x] **面试问答手册 v2**（10 页）：数字速记新增第二评审；Q9/Q23/最容易被追问等旧 caveat 已更新。
- [x] 旧 v1 PDF 从工作树移除（仍可从 Git 历史取得）；README 和作品集索引改链 v2。

## 仍然没有做（不冒充）

- 人工逐题复核；第三方独立评委；重复运行一致性（例如 κ 的多次重复）。
- 真实 embedding / cross-encoder 的 A/B；有界 tool loop；扩 holdout 题量。
- 真声重录演示。

## 下一步优先级

1. 人工抽检 20 条 LLM-judge（记录改判率）。
2. 做真实 embedding / cross-encoder 的 A/B（同一 holdout，配对比较）。
3. 有界 tool loop（search / read / re-search，max steps，trace）。
4. 扩 holdout 题量；真声重录 3 分钟视频。
