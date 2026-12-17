# exp04_vote3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **24.00%**
- Format valid rate: **56.00%**
- Truncation rate: 68.00%
- Total latency: 83.32 s
- Average latency: 3.333 s/question
- Model calls: 75
- Average output tokens: 266.3

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 100.00% | 66.67% | 4.236 |
| art_studies | 3 | 33.33% | 66.67% | 33.33% | 2.822 |
| civil_servant | 3 | 0.00% | 0.00% | 100.00% | 3.713 |
| college_economics | 3 | 33.33% | 33.33% | 66.67% | 2.994 |
| college_programming | 3 | 0.00% | 0.00% | 100.00% | 3.437 |
| electrical_engineer | 4 | 50.00% | 100.00% | 75.00% | 3.757 |
| environmental_impact_assessment_engineer | 3 | 33.33% | 100.00% | 33.33% | 2.498 |
| teacher_qualification | 3 | 33.33% | 33.33% | 66.67% | 3.065 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 33.33% | 66.67% |
| Other | 9 | 11.11% | 66.67% |
| STEM | 7 | 28.57% | 57.14% |
| Social Science | 6 | 33.33% | 33.33% |
