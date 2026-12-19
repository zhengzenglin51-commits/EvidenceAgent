# EvidenceAgent — Retrieval Evaluation v0 (2026-12-19)

Dataset: 50 questions, 35 answerable, 15 unanswerable.
Dataset sha256: `1767dc6d2927ebcee1c0cffa59d7660bd8c10196008bb73d9cac59b3d15f7403`
Corpus: FastAPI 官方中文文档 tutorial 40 篇 · commit `be154114d8e42cb8700f6da5e674581ee45acca0` · 468 chunks.

## Summary (answerable questions only)

| Mode | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 | Misses | P50 / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| bm25 | 0.743 | 1.000 | 0.891 | 0.843 | 0.838 | 0 | 1.18 / 1.75 |
| vector | 0.457 | 0.857 | 0.743 | 0.623 | 0.676 | 0 | 4.33 / 4.64 |
| hybrid | 0.686 | 1.000 | 0.916 | 0.829 | 0.844 | 0 | 5.88 / 6.24 |
| hybrid_rerank | 0.743 | 1.000 | 0.911 | 0.855 | 0.850 | 0 | 6.19 / 6.96 |

Hit@5 = at least one gold chunk in top 5; Recall@5 = share of gold chunks in top 5; MRR@10 / nDCG@10 use first/ranked gold within top 10.

## By question type (Hit@5 / MRR@10)

| Type | n | BM25 | Vector | Hybrid | Hybrid+rerank |
|---|---:|---:|---:|---:|---:|
| behavior | 8 | 1.00 / 0.92 | 1.00 / 0.63 | 1.00 / 1.00 | 1.00 / 0.94 |
| compare | 5 | 1.00 / 0.90 | 1.00 / 0.90 | 1.00 / 0.90 | 1.00 / 0.90 |
| fact | 8 | 1.00 / 0.92 | 0.75 / 0.62 | 1.00 / 0.77 | 1.00 / 0.92 |
| how_to | 9 | 1.00 / 0.65 | 0.89 / 0.50 | 1.00 / 0.72 | 1.00 / 0.62 |
| multi_section | 5 | 1.00 / 0.90 | 0.60 / 0.56 | 1.00 / 0.77 | 1.00 / 1.00 |

## Paired bootstrap vs BM25 (MRR@10)

| Mode | Mean delta | 95% CI | W / L / T |
|---|---:|---|---:|
| vector | -0.2200 | [-0.3464, -0.0944] | 3 / 15 / 17 |
| hybrid | -0.0143 | [-0.1167, +0.0905] | 6 / 6 / 23 |
| hybrid_rerank | +0.0119 | [-0.0714, +0.0905] | 5 / 3 / 27 |

CI includes 0 for the hybrid_rerank–BM25 MRR difference: on this 35-question draft, we cannot claim a reliable improvement over BM25.

## Notes / limitations
- Gold chunk ids are quote-derived from the drafted question evidence_quotes and restricted to each question's source_files; a quote that spans multiple chunks maps to multiple gold ids.
- Rerank is a transparent feature-based reranker, not a trained cross-encoder. Its weights were fixed before evaluation and were not tuned on this eval set.
- Only retrieval is evaluated here; answer-level metrics require the answer/eval layer.
- Latency excludes index construction (~1.5 s here) and answer generation; after one warm-up per mode, each question is the median of 3 in-process search calls. Timings vary run to run and are single-machine only.
- 15 unanswerable questions are excluded from retrieval recall because they have no gold chunk; they feed the answer-level abstention evaluation in a later step.
- Numbers above are measured on the 50-question draft eval set (retrieval only) and must not be presented as answer accuracy.
