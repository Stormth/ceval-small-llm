# exp02_fewshot3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **12.00%**
- Format valid rate: **28.00%**
- Truncation rate: 16.00%
- Total latency: 26.58 s
- Average latency: 1.063 s/question
- Model calls: 25
- Average output tokens: 30.8

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 0.00% | 0.00% | 1.117 |
| art_studies | 3 | 0.00% | 0.00% | 0.00% | 0.228 |
| civil_servant | 4 | 0.00% | 0.00% | 100.00% | 3.723 |
| college_economics | 3 | 33.33% | 33.33% | 0.00% | 1.001 |
| college_programming | 3 | 0.00% | 33.33% | 0.00% | 0.393 |
| electrical_engineer | 3 | 0.00% | 66.67% | 0.00% | 0.211 |
| environmental_impact_assessment_engineer | 3 | 33.33% | 33.33% | 0.00% | 0.645 |
| teacher_qualification | 3 | 33.33% | 66.67% | 0.00% | 0.299 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 0.00% |
| Other | 10 | 10.00% | 10.00% |
| STEM | 6 | 0.00% | 50.00% |
| Social Science | 6 | 33.33% | 50.00% |
