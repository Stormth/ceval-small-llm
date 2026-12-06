# exp00_baseline

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 200
- Accuracy: **11.00%**
- Format valid rate: **32.50%**
- Truncation rate: 27.50%
- Total latency: 325.83 s
- Average latency: 1.629 s/question
- Model calls: 200
- Average output tokens: 67.5

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 25 | 4.00% | 24.00% | 28.00% | 1.385 |
| art_studies | 25 | 12.00% | 48.00% | 0.00% | 0.627 |
| civil_servant | 25 | 4.00% | 16.00% | 88.00% | 2.720 |
| college_economics | 25 | 16.00% | 40.00% | 32.00% | 2.010 |
| college_programming | 25 | 4.00% | 24.00% | 20.00% | 1.715 |
| electrical_engineer | 25 | 12.00% | 48.00% | 20.00% | 1.739 |
| environmental_impact_assessment_engineer | 25 | 24.00% | 40.00% | 16.00% | 1.706 |
| teacher_qualification | 25 | 12.00% | 20.00% | 16.00% | 1.130 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 25 | 12.00% | 48.00% |
| Other | 75 | 10.67% | 26.67% |
| STEM | 50 | 8.00% | 36.00% |
| Social Science | 50 | 14.00% | 30.00% |
