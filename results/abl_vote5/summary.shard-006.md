# abl_vote5

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **44.00%**
- Format valid rate: **80.00%**
- Truncation rate: 68.00%
- Total latency: 80.21 s
- Average latency: 3.208 s/question
- Model calls: 125
- Average output tokens: 380.5

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 66.67% | 100.00% | 100.00% | 4.326 |
| art_studies | 3 | 66.67% | 66.67% | 33.33% | 2.361 |
| civil_servant | 3 | 0.00% | 66.67% | 100.00% | 3.777 |
| college_economics | 3 | 100.00% | 100.00% | 100.00% | 3.213 |
| college_programming | 3 | 33.33% | 66.67% | 100.00% | 3.371 |
| electrical_engineer | 3 | 33.33% | 100.00% | 33.33% | 2.761 |
| environmental_impact_assessment_engineer | 4 | 50.00% | 100.00% | 75.00% | 3.518 |
| teacher_qualification | 3 | 0.00% | 33.33% | 0.00% | 2.235 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 66.67% | 66.67% |
| Other | 10 | 40.00% | 90.00% |
| STEM | 6 | 33.33% | 83.33% |
| Social Science | 6 | 50.00% | 66.67% |
