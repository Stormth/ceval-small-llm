# exp02_fewshot3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **4.00%**
- Format valid rate: **24.00%**
- Truncation rate: 16.00%
- Total latency: 28.81 s
- Average latency: 1.152 s/question
- Model calls: 25
- Average output tokens: 35.8

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 33.33% | 33.33% | 0.00% | 1.745 |
| art_studies | 3 | 0.00% | 0.00% | 0.00% | 0.315 |
| civil_servant | 3 | 0.00% | 0.00% | 66.67% | 3.728 |
| college_economics | 3 | 0.00% | 33.33% | 0.00% | 0.612 |
| college_programming | 3 | 0.00% | 0.00% | 0.00% | 0.323 |
| electrical_engineer | 3 | 0.00% | 66.67% | 33.33% | 1.419 |
| environmental_impact_assessment_engineer | 3 | 0.00% | 66.67% | 0.00% | 0.170 |
| teacher_qualification | 4 | 0.00% | 0.00% | 25.00% | 0.969 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 0.00% |
| Other | 9 | 11.11% | 33.33% |
| STEM | 6 | 0.00% | 33.33% |
| Social Science | 7 | 0.00% | 14.29% |
