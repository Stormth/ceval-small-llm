# exp04_vote3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **24.00%**
- Format valid rate: **44.00%**
- Truncation rate: 52.00%
- Total latency: 67.03 s
- Average latency: 2.681 s/question
- Model calls: 75
- Average output tokens: 225.8

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 33.33% | 66.67% | 4.074 |
| art_studies | 3 | 100.00% | 100.00% | 0.00% | 1.147 |
| civil_servant | 3 | 0.00% | 0.00% | 100.00% | 3.250 |
| college_economics | 3 | 0.00% | 33.33% | 100.00% | 3.302 |
| college_programming | 4 | 25.00% | 75.00% | 25.00% | 1.683 |
| electrical_engineer | 3 | 66.67% | 66.67% | 33.33% | 3.212 |
| environmental_impact_assessment_engineer | 3 | 0.00% | 33.33% | 66.67% | 3.277 |
| teacher_qualification | 3 | 0.00% | 0.00% | 33.33% | 1.838 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 100.00% | 100.00% |
| Other | 9 | 0.00% | 22.22% |
| STEM | 7 | 42.86% | 71.43% |
| Social Science | 6 | 0.00% | 16.67% |
