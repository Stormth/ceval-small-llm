# abl_vote3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **24.00%**
- Format valid rate: **44.00%**
- Truncation rate: 52.00%
- Total latency: 70.43 s
- Average latency: 2.817 s/question
- Model calls: 75
- Average output tokens: 225.8

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 33.33% | 66.67% | 4.973 |
| art_studies | 3 | 100.00% | 100.00% | 0.00% | 1.343 |
| civil_servant | 3 | 0.00% | 0.00% | 100.00% | 3.788 |
| college_economics | 3 | 0.00% | 33.33% | 100.00% | 3.260 |
| college_programming | 4 | 25.00% | 75.00% | 25.00% | 1.883 |
| electrical_engineer | 3 | 66.67% | 66.67% | 33.33% | 3.059 |
| environmental_impact_assessment_engineer | 3 | 0.00% | 33.33% | 66.67% | 2.631 |
| teacher_qualification | 3 | 0.00% | 0.00% | 33.33% | 1.913 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 100.00% | 100.00% |
| Other | 9 | 0.00% | 22.22% |
| STEM | 7 | 42.86% | 71.43% |
| Social Science | 6 | 0.00% | 16.67% |
