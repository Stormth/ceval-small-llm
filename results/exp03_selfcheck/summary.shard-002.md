# exp03_selfcheck

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **32.00%**
- Format valid rate: **52.00%**
- Truncation rate: 36.00%
- Total latency: 94.32 s
- Average latency: 3.773 s/question
- Model calls: 50
- Average output tokens: 145.0

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 33.33% | 66.67% | 33.33% | 3.386 |
| art_studies | 3 | 33.33% | 66.67% | 0.00% | 1.534 |
| civil_servant | 4 | 25.00% | 25.00% | 100.00% | 4.966 |
| college_economics | 3 | 66.67% | 66.67% | 0.00% | 3.496 |
| college_programming | 3 | 0.00% | 33.33% | 0.00% | 3.633 |
| electrical_engineer | 3 | 33.33% | 66.67% | 66.67% | 5.132 |
| environmental_impact_assessment_engineer | 3 | 33.33% | 33.33% | 0.00% | 3.347 |
| teacher_qualification | 3 | 33.33% | 66.67% | 66.67% | 4.289 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 33.33% | 66.67% |
| Other | 10 | 30.00% | 40.00% |
| STEM | 6 | 16.67% | 50.00% |
| Social Science | 6 | 50.00% | 66.67% |
