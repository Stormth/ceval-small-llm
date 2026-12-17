# strict_fewshot3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 333
- Accuracy: **43.54%**
- Format valid rate: **99.70%**
- Truncation rate: 0.00%
- Total latency: 19.79 s
- Average latency: 0.059 s/question
- Model calls: 333
- Average output tokens: 1.0

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 49 | 32.65% | 100.00% | 0.00% | 0.054 |
| art_studies | 33 | 39.39% | 100.00% | 0.00% | 0.052 |
| civil_servant | 47 | 36.17% | 97.87% | 0.00% | 0.054 |
| college_economics | 55 | 41.82% | 100.00% | 0.00% | 0.096 |
| college_programming | 37 | 45.95% | 100.00% | 0.00% | 0.052 |
| electrical_engineer | 37 | 37.84% | 100.00% | 0.00% | 0.051 |
| environmental_impact_assessment_engineer | 31 | 51.61% | 100.00% | 0.00% | 0.051 |
| teacher_qualification | 44 | 65.91% | 100.00% | 0.00% | 0.051 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 33 | 39.39% | 100.00% |
| Other | 127 | 38.58% | 99.21% |
| STEM | 74 | 41.89% | 100.00% |
| Social Science | 99 | 52.53% | 100.00% |
