# exp04_vote3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **36.00%**
- Format valid rate: **56.00%**
- Truncation rate: 56.00%
- Total latency: 80.92 s
- Average latency: 3.237 s/question
- Model calls: 75
- Average output tokens: 234.8

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 66.67% | 100.00% | 33.33% | 3.398 |
| art_studies | 3 | 0.00% | 33.33% | 0.00% | 2.815 |
| civil_servant | 4 | 0.00% | 0.00% | 100.00% | 3.917 |
| college_economics | 3 | 66.67% | 66.67% | 100.00% | 3.414 |
| college_programming | 3 | 33.33% | 33.33% | 66.67% | 3.329 |
| electrical_engineer | 3 | 33.33% | 100.00% | 33.33% | 2.556 |
| environmental_impact_assessment_engineer | 3 | 33.33% | 66.67% | 66.67% | 3.250 |
| teacher_qualification | 3 | 66.67% | 66.67% | 33.33% | 2.989 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 33.33% |
| Other | 10 | 30.00% | 50.00% |
| STEM | 6 | 33.33% | 66.67% |
| Social Science | 6 | 66.67% | 66.67% |
