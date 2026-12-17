# exp04_vote3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **12.00%**
- Format valid rate: **48.00%**
- Truncation rate: 64.00%
- Total latency: 75.30 s
- Average latency: 3.012 s/question
- Model calls: 75
- Average output tokens: 250.5

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 0.00% | 66.67% | 3.720 |
| art_studies | 3 | 0.00% | 66.67% | 0.00% | 1.380 |
| civil_servant | 3 | 0.00% | 0.00% | 100.00% | 3.443 |
| college_economics | 4 | 25.00% | 100.00% | 75.00% | 3.359 |
| college_programming | 3 | 0.00% | 66.67% | 100.00% | 3.193 |
| electrical_engineer | 3 | 0.00% | 0.00% | 100.00% | 3.599 |
| environmental_impact_assessment_engineer | 3 | 66.67% | 66.67% | 33.33% | 3.093 |
| teacher_qualification | 3 | 0.00% | 66.67% | 33.33% | 2.196 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 66.67% |
| Other | 9 | 22.22% | 22.22% |
| STEM | 6 | 0.00% | 33.33% |
| Social Science | 7 | 14.29% | 85.71% |
