# exp02_fewshot3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **8.00%**
- Format valid rate: **36.00%**
- Truncation rate: 16.00%
- Total latency: 23.46 s
- Average latency: 0.938 s/question
- Model calls: 25
- Average output tokens: 29.8

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 100.00% | 0.00% | 1.291 |
| art_studies | 3 | 0.00% | 0.00% | 0.00% | 0.208 |
| civil_servant | 3 | 0.00% | 0.00% | 66.67% | 2.350 |
| college_economics | 3 | 0.00% | 0.00% | 33.33% | 1.711 |
| college_programming | 4 | 0.00% | 25.00% | 0.00% | 0.163 |
| electrical_engineer | 3 | 33.33% | 33.33% | 0.00% | 0.172 |
| environmental_impact_assessment_engineer | 3 | 33.33% | 100.00% | 0.00% | 0.191 |
| teacher_qualification | 3 | 0.00% | 33.33% | 33.33% | 1.678 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 0.00% |
| Other | 9 | 11.11% | 66.67% |
| STEM | 7 | 14.29% | 28.57% |
| Social Science | 6 | 0.00% | 16.67% |
