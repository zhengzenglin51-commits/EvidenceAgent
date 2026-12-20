# EvidenceAgent — Retrieval Evaluation

Dataset file: `test_questions.holdout_b_v0.jsonl`
Dataset: 15 questions, 15 answerable, 0 unanswerable.
Dataset sha256: `a9524296e27d5fff3ca6bca1cbfd2e9ab3074f90bcae6b146d56b342305658a5`
Corpus: FastAPI 官方中文文档 tutorial 40 篇 · commit `be154114d8e42cb8700f6da5e674581ee45acca0` · 468 chunks.

## Summary (answerable questions only)

| Mode | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 | Misses | P50 / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| bm25 | 0.733 | 1.000 | 1.000 | 0.850 | 0.882 | 0 | 1.32 / 2.56 |
| vector | 0.400 | 0.867 | 0.833 | 0.602 | 0.678 | 0 | 4.31 / 4.96 |
| hybrid | 0.800 | 1.000 | 0.967 | 0.889 | 0.886 | 0 | 6.04 / 6.97 |
| hybrid_rerank | 0.800 | 1.000 | 0.967 | 0.900 | 0.910 | 0 | 6.51 / 7.35 |

Hit@5 = at least one gold chunk in top 5; Recall@5 = share of gold chunks in top 5; MRR@10 / nDCG@10 use first/ranked gold within top 10.

## By question type (Hit@5 / MRR@10)

| Type | n | BM25 | Vector | Hybrid | Hybrid+rerank |
|---|---:|---:|---:|---:|---:|
| behavior | 4 | 1.00 / 0.69 | 1.00 / 0.50 | 1.00 / 0.88 | 1.00 / 0.75 |
| fact | 5 | 1.00 / 0.90 | 0.60 / 0.51 | 1.00 / 0.77 | 1.00 / 0.90 |
| how_to | 6 | 1.00 / 0.92 | 1.00 / 0.75 | 1.00 / 1.00 | 1.00 / 1.00 |

## Paired bootstrap vs BM25 (MRR@10)

| Mode | Mean delta | 95% CI | W / L / T |
|---|---:|---|---:|
| vector | -0.2478 | [-0.4111, -0.0900] | 1 / 7 / 7 |
| hybrid | +0.0389 | [-0.1167, +0.2167] | 3 / 3 / 9 |
| hybrid_rerank | +0.0500 | [+0.0000, +0.1333] | 2 / 0 / 13 |

CI includes 0 for the hybrid_rerank–BM25 MRR difference: on this 15-question evaluation set, we cannot claim a reliable improvement over BM25.

## Notes / limitations
- Gold chunk ids are quote-derived from the drafted question evidence_quotes and restricted to each question's source_files; a quote that spans multiple chunks maps to multiple gold ids.
- Rerank is a transparent feature-based reranker, not a trained cross-encoder. Its weights were fixed before evaluation and were not tuned on this eval set.
- Only retrieval is evaluated here; answer-level metrics require the answer/eval layer.
- Latency excludes index construction (~1.5 s here) and answer generation; after one warm-up per mode, each question is the median of 3 in-process search calls. Timings vary run to run and are single-machine only.
- 0 unanswerable questions are excluded from retrieval recall because they have no gold chunk; they feed the answer-level abstention evaluation in a later step.
- Numbers above are measured on this 15-question evaluation set (retrieval only) and must not be presented as answer accuracy.
