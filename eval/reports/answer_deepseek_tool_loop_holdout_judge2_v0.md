# EvidenceAgent — second-judge audit (holdout)

generated_at: 2026-12-20T08:31:11.006088+00:00

| Metric | Value |
|---|---:|
| n_judged | 35 |
| errors | 0 |
| model | deepseek-reasoner |
| correct_primary | 34 |
| correct_second | 34 |
| correct_agreement | 35 |
| correct_kappa | 1.0 |
| citations_support_primary | 34 |
| citations_support_second | 34 |
| citations_support_agreement | 35 |
| citations_support_kappa | 1.0 |
| disagreement_correct_ids | [] |
| disagreement_citations_ids | [] |
| second_judge_tokens | 36171 |

Rubric is the same as the primary LLM-as-judge; only the judge model changed (deepseek-reasoner). This is an agreement check, not human ground truth.
