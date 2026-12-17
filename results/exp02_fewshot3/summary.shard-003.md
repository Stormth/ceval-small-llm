# exp02_fewshot3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **8.00%**
- Format valid rate: **24.00%**
- Truncation rate: 20.00%
- Total latency: 31.07 s
- Average latency: 1.243 s/question
- Model calls: 25
- Average output tokens: 42.2

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 0.00% | 0.00% | 1.594 |
| art_studies | 3 | 0.00% | 33.33% | 0.00% | 0.300 |
| civil_servant | 3 | 0.00% | 0.00% | 100.00% | 3.796 |
| college_economics | 4 | 0.00% | 0.00% | 0.00% | 1.486 |
| college_programming | 3 | 0.00% | 33.33% | 0.00% | 0.253 |
| electrical_engineer | 3 | 33.33% | 33.33% | 33.33% | 1.150 |
| environmental_impact_assessment_engineer | 3 | 33.33% | 100.00% | 0.00% | 0.167 |
| teacher_qualification | 3 | 0.00% | 0.00% | 33.33% | 1.115 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 33.33% |
| Other | 9 | 11.11% | 33.33% |
| STEM | 6 | 16.67% | 33.33% |
| Social Science | 7 | 0.00% | 0.00% |
