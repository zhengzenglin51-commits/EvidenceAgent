# EvidenceAgent · 3 分钟演示视频（v1）

> 2026-12-20 晚注：视频是 v0.3 快照；v0.4–v1.0 的后续结果见 README / [portfolio/POST_V2_UPDATES.md](../portfolio/POST_V2_UPDATES.md)。

▶ **[观看 EvidenceAgent 3 分钟演示视频](EvidenceAgent_3min_demo.mp4)**（MP4，1280×720，约 3:05，6.0 MB）

录制于 2026-12-20 01:04（CST），录的是本地 `evidence-agent serve --port 8765` 的真实页面。

## 视频里有什么

| 时间 | 内容 |
|---|---|
| 00:00–00:23 | 开场：每个答案，都有证据（40 篇文档 / 468 个证据块 / 50 道评测题） |
| 00:23–00:49 | Field 校验示例：DeepSeek 生成 → 引用校验 → ✓ 有证据支持；4 个引用 / 5 张证据卡 |
| 00:49–01:09 | 不可回答示例：证据不足 · 已拒答 |
| 01:09–02:06 | holdout 评测：回答 32/35 = 91.4%（LLM-as-judge）、15/15 拒答、33/33 引用支持；BM25 0.842 vs rerank 0.855，CI 含 0 不显著 |
| 02:06–02:29 | 失败归因：3 个失败 = 3 个 top-5 miss（h007 / h017 / h023）；top-5 命中 32/32 正确 |
| 02:29–03:05 | 局限与下一步：同模型 LLM-as-judge 不是人工金标；h033 偏宽 31/33 = 88.6% |

## 说明

- 中文旁白为 Windows Microsoft Huihui 语音合成（TTS），不是作者真声；画面底部有要点字幕。
- 画面：1280×720，25 fps，H.264 + AAC；总时长约 3:05。
- 数字来自 `eval/reports/` 与 README；没有改口径。这是本地演示，不是生产部署。
- 录屏脚本是 Playwright + 本机 Chrome。预算说明与完整逐字稿见 [DEMO_SCRIPT.md](../DEMO_SCRIPT.md)。
- 这是 v1 自动录制版：后续可用作者真声按 DEMO_SCRIPT 重录一版。
