# exp02_fewshot3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **20.00%**
- Format valid rate: **36.00%**
- Truncation rate: 16.00%
- Total latency: 27.74 s
- Average latency: 1.110 s/question
- Model calls: 25
- Average output tokens: 39.3

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 0.00% | 66.67% | 3.487 |
| art_studies | 3 | 0.00% | 0.00% | 0.00% | 0.208 |
| civil_servant | 3 | 0.00% | 33.33% | 66.67% | 2.897 |
| college_economics | 3 | 33.33% | 33.33% | 0.00% | 1.288 |
| college_programming | 3 | 33.33% | 66.67% | 0.00% | 0.099 |
| electrical_engineer | 3 | 0.00% | 33.33% | 0.00% | 0.256 |
| environmental_impact_assessment_engineer | 4 | 75.00% | 100.00% | 0.00% | 0.198 |
| teacher_qualification | 3 | 0.00% | 0.00% | 0.00% | 0.750 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 0.00% |
| Other | 10 | 30.00% | 50.00% |
| STEM | 6 | 16.67% | 50.00% |
| Social Science | 6 | 16.67% | 16.67% |
