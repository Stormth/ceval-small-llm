# abl_vote5

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **32.00%**
- Format valid rate: **72.00%**
- Truncation rate: 68.00%
- Total latency: 78.83 s
- Average latency: 3.153 s/question
- Model calls: 125
- Average output tokens: 382.2

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 33.33% | 66.67% | 66.67% | 3.623 |
| art_studies | 3 | 0.00% | 66.67% | 33.33% | 2.538 |
| civil_servant | 4 | 0.00% | 25.00% | 100.00% | 3.790 |
| college_economics | 3 | 100.00% | 100.00% | 100.00% | 3.567 |
| college_programming | 3 | 66.67% | 100.00% | 66.67% | 2.976 |
| electrical_engineer | 3 | 33.33% | 100.00% | 66.67% | 3.026 |
| environmental_impact_assessment_engineer | 3 | 0.00% | 66.67% | 66.67% | 2.791 |
| teacher_qualification | 3 | 33.33% | 66.67% | 33.33% | 2.702 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 66.67% |
| Other | 10 | 10.00% | 50.00% |
| STEM | 6 | 50.00% | 100.00% |
| Social Science | 6 | 66.67% | 83.33% |
