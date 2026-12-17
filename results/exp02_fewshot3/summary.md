# exp02_fewshot3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 200
- Accuracy: **11.00%**
- Format valid rate: **29.00%**
- Truncation rate: 16.50%
- Total latency: 212.89 s
- Average latency: 1.064 s/question
- Model calls: 200
- Average output tokens: 35.1

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 25 | 20.00% | 44.00% | 16.00% | 1.801 |
| art_studies | 25 | 0.00% | 4.00% | 0.00% | 0.238 |
| civil_servant | 25 | 0.00% | 4.00% | 80.00% | 3.120 |
| college_economics | 25 | 8.00% | 12.00% | 8.00% | 1.193 |
| college_programming | 25 | 4.00% | 20.00% | 4.00% | 0.401 |
| electrical_engineer | 25 | 12.00% | 48.00% | 8.00% | 0.557 |
| environmental_impact_assessment_engineer | 25 | 36.00% | 76.00% | 4.00% | 0.488 |
| teacher_qualification | 25 | 8.00% | 24.00% | 12.00% | 0.718 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 25 | 0.00% | 4.00% |
| Other | 75 | 18.67% | 41.33% |
| STEM | 50 | 8.00% | 34.00% |
| Social Science | 50 | 8.00% | 18.00% |
