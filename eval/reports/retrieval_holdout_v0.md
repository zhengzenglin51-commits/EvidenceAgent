# EvidenceAgent — Retrieval Evaluation v0 (2026-12-19)

Dataset file: `test_questions.v0.jsonl`
Dataset: 50 questions, 35 answerable, 15 unanswerable.
Dataset sha256: `1bb693c581604d93f64d40aa49e8a03034c6a0af4ffa05915e3fe503888c32e5`
Corpus: FastAPI 官方中文文档 tutorial 40 篇 · commit `be154114d8e42cb8700f6da5e674581ee45acca0` · 468 chunks.

## Summary (answerable questions only)

| Mode | Hit@1 | Hit@5 | Recall@5 | MRR@10 | nDCG@10 | Misses | P50 / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| bm25 | 0.771 | 0.914 | 0.862 | 0.842 | 0.839 | 1 | 1.17 / 2.04 |
| vector | 0.543 | 0.857 | 0.757 | 0.682 | 0.694 | 1 | 4.21 / 4.50 |
| hybrid | 0.686 | 0.914 | 0.862 | 0.800 | 0.806 | 1 | 5.90 / 6.62 |
| hybrid_rerank | 0.800 | 0.914 | 0.862 | 0.855 | 0.841 | 1 | 5.98 / 6.60 |

Hit@5 = at least one gold chunk in top 5; Recall@5 = share of gold chunks in top 5; MRR@10 / nDCG@10 use first/ranked gold within top 10.

## By question type (Hit@5 / MRR@10)

| Type | n | BM25 | Vector | Hybrid | Hybrid+rerank |
|---|---:|---:|---:|---:|---:|
| behavior | 8 | 0.88 / 0.75 | 0.88 / 0.75 | 0.88 / 0.77 | 0.88 / 0.76 |
| compare | 5 | 1.00 / 0.90 | 1.00 / 0.77 | 1.00 / 1.00 | 1.00 / 1.00 |
| fact | 8 | 0.88 / 0.89 | 0.75 / 0.61 | 0.88 / 0.75 | 0.88 / 0.88 |
| how_to | 9 | 0.89 / 0.76 | 0.78 / 0.59 | 0.89 / 0.70 | 0.89 / 0.76 |
| multi_section | 5 | 1.00 / 1.00 | 1.00 / 0.77 | 1.00 / 0.90 | 1.00 / 1.00 |

## Paired bootstrap vs BM25 (MRR@10)

| Mode | Mean delta | 95% CI | W / L / T |
|---|---:|---|---:|
| vector | -0.1600 | [-0.2604, -0.0638] | 2 / 13 / 20 |
| hybrid | -0.0417 | [-0.1048, +0.0190] | 2 / 5 / 28 |
| hybrid_rerank | +0.0132 | [-0.0082, +0.0456] | 2 / 2 / 31 |

CI includes 0 for the hybrid_rerank–BM25 MRR difference: on this 35-question evaluation set, we cannot claim a reliable improvement over BM25.

## Notes / limitations
- Gold chunk ids are quote-derived from the drafted question evidence_quotes and restricted to each question's source_files; a quote that spans multiple chunks maps to multiple gold ids.
- Rerank is a transparent feature-based reranker, not a trained cross-encoder. Its weights were fixed before evaluation and were not tuned on this eval set.
- Only retrieval is evaluated here; answer-level metrics require the answer/eval layer.
- Latency excludes index construction (~1.5 s here) and answer generation; after one warm-up per mode, each question is the median of 3 in-process search calls. Timings vary run to run and are single-machine only.
- 15 unanswerable questions are excluded from retrieval recall because they have no gold chunk; they feed the answer-level abstention evaluation in a later step.
- Numbers above are measured on this 50-question evaluation set (retrieval only) and must not be presented as answer accuracy.
