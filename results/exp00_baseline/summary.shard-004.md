# exp00_baseline

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **8.00%**
- Format valid rate: **16.00%**
- Truncation rate: 36.00%
- Total latency: 48.78 s
- Average latency: 1.951 s/question
- Model calls: 25
- Average output tokens: 77.8

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 0.00% | 33.33% | 2.982 |
| art_studies | 3 | 33.33% | 33.33% | 0.00% | 0.844 |
| civil_servant | 3 | 0.00% | 0.00% | 100.00% | 2.973 |
| college_economics | 3 | 0.00% | 0.00% | 66.67% | 2.461 |
| college_programming | 4 | 25.00% | 50.00% | 0.00% | 0.565 |
| electrical_engineer | 3 | 0.00% | 0.00% | 33.33% | 2.026 |
| environmental_impact_assessment_engineer | 3 | 0.00% | 33.33% | 33.33% | 2.474 |
| teacher_qualification | 3 | 0.00% | 0.00% | 33.33% | 1.747 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 33.33% | 33.33% |
| Other | 9 | 0.00% | 11.11% |
| STEM | 7 | 14.29% | 28.57% |
| Social Science | 6 | 0.00% | 0.00% |
