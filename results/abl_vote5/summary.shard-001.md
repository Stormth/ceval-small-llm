# abl_vote5

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **36.00%**
- Format valid rate: **80.00%**
- Truncation rate: 72.00%
- Total latency: 85.17 s
- Average latency: 3.407 s/question
- Model calls: 125
- Average output tokens: 375.4

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 66.67% | 100.00% | 66.67% | 3.895 |
| art_studies | 4 | 25.00% | 50.00% | 50.00% | 2.338 |
| civil_servant | 3 | 0.00% | 66.67% | 100.00% | 3.376 |
| college_economics | 3 | 66.67% | 100.00% | 100.00% | 3.344 |
| college_programming | 3 | 33.33% | 66.67% | 33.33% | 3.276 |
| electrical_engineer | 3 | 0.00% | 100.00% | 66.67% | 3.771 |
| environmental_impact_assessment_engineer | 3 | 33.33% | 100.00% | 100.00% | 4.003 |
| teacher_qualification | 3 | 66.67% | 66.67% | 66.67% | 3.607 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 4 | 25.00% | 50.00% |
| Other | 9 | 33.33% | 88.89% |
| STEM | 6 | 16.67% | 83.33% |
| Social Science | 6 | 66.67% | 83.33% |
