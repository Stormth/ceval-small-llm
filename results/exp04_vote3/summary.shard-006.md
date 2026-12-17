# exp04_vote3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **28.00%**
- Format valid rate: **64.00%**
- Truncation rate: 52.00%
- Total latency: 81.64 s
- Average latency: 3.266 s/question
- Model calls: 75
- Average output tokens: 219.4

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 33.33% | 33.33% | 100.00% | 4.335 |
| art_studies | 3 | 66.67% | 66.67% | 33.33% | 1.432 |
| civil_servant | 3 | 33.33% | 33.33% | 100.00% | 3.964 |
| college_economics | 3 | 66.67% | 100.00% | 33.33% | 4.531 |
| college_programming | 3 | 0.00% | 66.67% | 66.67% | 3.717 |
| electrical_engineer | 3 | 0.00% | 33.33% | 66.67% | 3.192 |
| environmental_impact_assessment_engineer | 4 | 25.00% | 100.00% | 25.00% | 2.846 |
| teacher_qualification | 3 | 0.00% | 66.67% | 0.00% | 2.247 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 66.67% | 66.67% |
| Other | 10 | 30.00% | 60.00% |
| STEM | 6 | 0.00% | 50.00% |
| Social Science | 6 | 33.33% | 83.33% |
