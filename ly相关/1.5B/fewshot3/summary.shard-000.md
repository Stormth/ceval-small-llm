# exp02_fewshot3

- Model: `models/Qwen2.5-1.5B-Instruct`
- Questions: 200
- Accuracy: **18.00%**
- Format valid rate: **30.00%**
- Truncation rate: 5.50%
- Total latency: 65.62 s
- Average latency: 0.328 s/question
- Model calls: 200
- Average output tokens: 13.6

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 25 | 36.00% | 52.00% | 0.00% | 0.180 |
| art_studies | 25 | 8.00% | 8.00% | 0.00% | 0.175 |
| civil_servant | 25 | 28.00% | 44.00% | 40.00% | 1.252 |
| college_economics | 25 | 4.00% | 12.00% | 0.00% | 0.250 |
| college_programming | 25 | 36.00% | 56.00% | 0.00% | 0.134 |
| electrical_engineer | 25 | 12.00% | 36.00% | 0.00% | 0.183 |
| environmental_impact_assessment_engineer | 25 | 8.00% | 16.00% | 0.00% | 0.188 |
| teacher_qualification | 25 | 12.00% | 16.00% | 4.00% | 0.262 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 25 | 8.00% | 8.00% |
| Other | 75 | 24.00% | 37.33% |
| STEM | 50 | 24.00% | 46.00% |
| Social Science | 50 | 8.00% | 14.00% |
