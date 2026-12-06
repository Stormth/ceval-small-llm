# exp00_baseline_1p5b

- Model: `models/Qwen2.5-1.5B-Instruct`
- Questions: 200
- Accuracy: **17.00%**
- Format valid rate: **29.00%**
- Truncation rate: 30.00%
- Total latency: 338.61 s
- Average latency: 1.693 s/question
- Model calls: 200
- Average output tokens: 73.5

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 25 | 28.00% | 52.00% | 20.00% | 1.969 |
| art_studies | 25 | 20.00% | 56.00% | 4.00% | 0.976 |
| civil_servant | 25 | 4.00% | 8.00% | 92.00% | 2.953 |
| college_economics | 25 | 16.00% | 24.00% | 28.00% | 1.601 |
| college_programming | 25 | 24.00% | 28.00% | 44.00% | 1.649 |
| electrical_engineer | 25 | 12.00% | 16.00% | 28.00% | 1.833 |
| environmental_impact_assessment_engineer | 25 | 16.00% | 24.00% | 8.00% | 1.369 |
| teacher_qualification | 25 | 16.00% | 24.00% | 16.00% | 1.195 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 25 | 20.00% | 56.00% |
| Other | 75 | 16.00% | 28.00% |
| STEM | 50 | 18.00% | 22.00% |
| Social Science | 50 | 16.00% | 24.00% |
