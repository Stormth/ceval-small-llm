# exp02_fewshot3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **8.00%**
- Format valid rate: **28.00%**
- Truncation rate: 20.00%
- Total latency: 32.10 s
- Average latency: 1.284 s/question
- Model calls: 25
- Average output tokens: 42.8

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 33.33% | 33.33% | 33.33% | 2.115 |
| art_studies | 3 | 0.00% | 0.00% | 0.00% | 0.221 |
| civil_servant | 3 | 0.00% | 0.00% | 100.00% | 3.400 |
| college_economics | 3 | 0.00% | 0.00% | 0.00% | 1.135 |
| college_programming | 3 | 0.00% | 0.00% | 0.00% | 0.520 |
| electrical_engineer | 4 | 25.00% | 75.00% | 0.00% | 0.786 |
| environmental_impact_assessment_engineer | 3 | 0.00% | 66.67% | 33.33% | 1.720 |
| teacher_qualification | 3 | 0.00% | 33.33% | 0.00% | 0.540 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 0.00% |
| Other | 9 | 11.11% | 33.33% |
| STEM | 7 | 14.29% | 42.86% |
| Social Science | 6 | 0.00% | 16.67% |
