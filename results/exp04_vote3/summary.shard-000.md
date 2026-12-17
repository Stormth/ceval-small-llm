# exp04_vote3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **20.00%**
- Format valid rate: **56.00%**
- Truncation rate: 64.00%
- Total latency: 80.62 s
- Average latency: 3.225 s/question
- Model calls: 75
- Average output tokens: 244.6

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 4 | 50.00% | 50.00% | 75.00% | 3.837 |
| art_studies | 3 | 0.00% | 100.00% | 33.33% | 2.593 |
| civil_servant | 3 | 33.33% | 33.33% | 100.00% | 3.639 |
| college_economics | 3 | 33.33% | 66.67% | 66.67% | 3.648 |
| college_programming | 3 | 0.00% | 0.00% | 100.00% | 3.483 |
| electrical_engineer | 3 | 0.00% | 33.33% | 0.00% | 1.074 |
| environmental_impact_assessment_engineer | 3 | 33.33% | 100.00% | 66.67% | 3.685 |
| teacher_qualification | 3 | 0.00% | 66.67% | 66.67% | 3.638 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 100.00% |
| Other | 10 | 40.00% | 60.00% |
| STEM | 6 | 0.00% | 16.67% |
| Social Science | 6 | 16.67% | 66.67% |
