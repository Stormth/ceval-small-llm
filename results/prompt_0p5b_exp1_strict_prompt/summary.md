# exp01_strict_prompt

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 333
- Accuracy: **36.64%**
- Format valid rate: **100.00%**
- Truncation rate: 0.00%
- Total latency: 19.25 s
- Average latency: 0.058 s/question
- Model calls: 333
- Average output tokens: 1.0

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 49 | 32.65% | 100.00% | 0.00% | 0.050 |
| art_studies | 33 | 36.36% | 100.00% | 0.00% | 0.049 |
| civil_servant | 47 | 29.79% | 100.00% | 0.00% | 0.050 |
| college_economics | 55 | 45.45% | 100.00% | 0.00% | 0.098 |
| college_programming | 37 | 37.84% | 100.00% | 0.00% | 0.051 |
| electrical_engineer | 37 | 21.62% | 100.00% | 0.00% | 0.051 |
| environmental_impact_assessment_engineer | 31 | 35.48% | 100.00% | 0.00% | 0.049 |
| teacher_qualification | 44 | 50.00% | 100.00% | 0.00% | 0.049 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 33 | 36.36% | 100.00% |
| Other | 127 | 32.28% | 100.00% |
| STEM | 74 | 29.73% | 100.00% |
| Social Science | 99 | 47.47% | 100.00% |
