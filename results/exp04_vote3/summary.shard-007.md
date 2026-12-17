# exp04_vote3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **16.00%**
- Format valid rate: **56.00%**
- Truncation rate: 48.00%
- Total latency: 77.19 s
- Average latency: 3.088 s/question
- Model calls: 75
- Average output tokens: 227.7

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 33.33% | 66.67% | 3.950 |
| art_studies | 3 | 0.00% | 66.67% | 0.00% | 2.168 |
| civil_servant | 3 | 0.00% | 33.33% | 100.00% | 3.241 |
| college_economics | 3 | 33.33% | 100.00% | 33.33% | 1.799 |
| college_programming | 3 | 66.67% | 66.67% | 66.67% | 3.181 |
| electrical_engineer | 3 | 0.00% | 66.67% | 100.00% | 3.752 |
| environmental_impact_assessment_engineer | 3 | 0.00% | 66.67% | 33.33% | 3.944 |
| teacher_qualification | 4 | 25.00% | 25.00% | 0.00% | 2.771 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 66.67% |
| Other | 9 | 0.00% | 44.44% |
| STEM | 6 | 33.33% | 66.67% |
| Social Science | 7 | 28.57% | 57.14% |
