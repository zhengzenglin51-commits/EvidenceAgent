# EvidenceAgent — second-judge audit (holdout)

generated_at: 2026-12-20T13:30:38.488076+00:00

| Metric | Value |
|---|---:|
| n_judged | 14 |
| errors | 0 |
| model | deepseek-reasoner |
| correct_primary | 14 |
| correct_second | 14 |
| correct_agreement | 14 |
| correct_kappa | 1.0 |
| citations_support_primary | 14 |
| citations_support_second | 14 |
| citations_support_agreement | 14 |
| citations_support_kappa | 1.0 |
| disagreement_correct_ids | [] |
| disagreement_citations_ids | [] |
| second_judge_tokens | 12240 |

Rubric is the same as the primary LLM-as-judge; only the judge model changed (deepseek-reasoner). This is an agreement check, not human ground truth.
