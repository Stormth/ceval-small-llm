# abl_vote1

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **16.00%**
- Format valid rate: **32.00%**
- Truncation rate: 36.00%
- Total latency: 58.22 s
- Average latency: 2.329 s/question
- Model calls: 25
- Average output tokens: 79.9

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 33.33% | 33.33% | 66.67% | 2.896 |
| art_studies | 3 | 66.67% | 100.00% | 0.00% | 0.243 |
| civil_servant | 3 | 0.00% | 0.00% | 100.00% | 3.461 |
| college_economics | 3 | 33.33% | 66.67% | 0.00% | 1.369 |
| college_programming | 3 | 0.00% | 33.33% | 66.67% | 3.318 |
| electrical_engineer | 3 | 0.00% | 33.33% | 0.00% | 2.403 |
| environmental_impact_assessment_engineer | 4 | 0.00% | 0.00% | 50.00% | 3.144 |
| teacher_qualification | 3 | 0.00% | 0.00% | 0.00% | 1.525 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 66.67% | 100.00% |
| Other | 10 | 10.00% | 10.00% |
| STEM | 6 | 0.00% | 33.33% |
| Social Science | 6 | 16.67% | 33.33% |
