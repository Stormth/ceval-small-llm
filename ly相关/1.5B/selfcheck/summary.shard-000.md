# exp03_selfcheck

- Model: `models/Qwen2.5-1.5B-Instruct`
- Questions: 200
- Accuracy: **16.50%**
- Format valid rate: **33.50%**
- Truncation rate: 33.50%
- Total latency: 560.20 s
- Average latency: 2.801 s/question
- Model calls: 400
- Average output tokens: 123.6

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 25 | 28.00% | 48.00% | 28.00% | 2.361 |
| art_studies | 25 | 12.00% | 24.00% | 4.00% | 1.311 |
| civil_servant | 25 | 20.00% | 40.00% | 92.00% | 4.285 |
| college_economics | 25 | 12.00% | 32.00% | 28.00% | 2.630 |
| college_programming | 25 | 8.00% | 20.00% | 48.00% | 2.950 |
| electrical_engineer | 25 | 12.00% | 32.00% | 32.00% | 3.222 |
| environmental_impact_assessment_engineer | 25 | 20.00% | 44.00% | 16.00% | 2.724 |
| teacher_qualification | 25 | 20.00% | 28.00% | 20.00% | 2.924 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 25 | 12.00% | 24.00% |
| Other | 75 | 22.67% | 44.00% |
| STEM | 50 | 10.00% | 26.00% |
| Social Science | 50 | 16.00% | 30.00% |
