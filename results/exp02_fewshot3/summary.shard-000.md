# exp02_fewshot3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **16.00%**
- Format valid rate: **36.00%**
- Truncation rate: 20.00%
- Total latency: 26.77 s
- Average latency: 1.071 s/question
- Model calls: 25
- Average output tokens: 38.3

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 4 | 25.00% | 75.00% | 25.00% | 2.021 |
| art_studies | 3 | 0.00% | 0.00% | 0.00% | 0.222 |
| civil_servant | 3 | 0.00% | 0.00% | 66.67% | 2.210 |
| college_economics | 3 | 0.00% | 0.00% | 33.33% | 2.007 |
| college_programming | 3 | 0.00% | 0.00% | 33.33% | 1.344 |
| electrical_engineer | 3 | 0.00% | 66.67% | 0.00% | 0.190 |
| environmental_impact_assessment_engineer | 3 | 100.00% | 100.00% | 0.00% | 0.110 |
| teacher_qualification | 3 | 0.00% | 33.33% | 0.00% | 0.146 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 0.00% |
| Other | 10 | 40.00% | 60.00% |
| STEM | 6 | 0.00% | 33.33% |
| Social Science | 6 | 0.00% | 16.67% |
