# abl_vote3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **28.00%**
- Format valid rate: **64.00%**
- Truncation rate: 52.00%
- Total latency: 85.08 s
- Average latency: 3.403 s/question
- Model calls: 75
- Average output tokens: 219.4

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 33.33% | 33.33% | 100.00% | 4.928 |
| art_studies | 3 | 66.67% | 66.67% | 33.33% | 1.543 |
| civil_servant | 3 | 33.33% | 33.33% | 100.00% | 3.428 |
| college_economics | 3 | 66.67% | 100.00% | 33.33% | 4.136 |
| college_programming | 3 | 0.00% | 66.67% | 66.67% | 4.178 |
| electrical_engineer | 3 | 0.00% | 33.33% | 66.67% | 3.370 |
| environmental_impact_assessment_engineer | 4 | 25.00% | 100.00% | 25.00% | 3.116 |
| teacher_qualification | 3 | 0.00% | 66.67% | 0.00% | 2.621 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 66.67% | 66.67% |
| Other | 10 | 30.00% | 60.00% |
| STEM | 6 | 0.00% | 50.00% |
| Social Science | 6 | 33.33% | 83.33% |
