# EvidenceAgent — second-judge audit (holdout)

generated_at: 2026-12-20T06:10:55.748004+00:00

| Metric | Value |
|---|---:|
| n_judged | 33 |
| errors | 0 |
| model | deepseek-reasoner |
| correct_primary | 32 |
| correct_second | 32 |
| correct_agreement | 33 |
| correct_kappa | 1.0 |
| citations_support_primary | 33 |
| citations_support_second | 32 |
| citations_support_agreement | 32 |
| citations_support_kappa | 0.0 |
| disagreement_correct_ids | [] |
| disagreement_citations_ids | ['h023'] |
| second_judge_tokens | 33385 |

Rubric is the same as the primary LLM-as-judge; only the judge model changed (deepseek-reasoner). This is an agreement check, not human ground truth.
