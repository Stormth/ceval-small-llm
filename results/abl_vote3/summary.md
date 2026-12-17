# abl_vote3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 200
- Accuracy: **21.00%**
- Format valid rate: **55.00%**
- Truncation rate: 55.00%
- Total latency: 626.54 s
- Average latency: 3.133 s/question
- Model calls: 600
- Average output tokens: 236.2

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 25 | 24.00% | 56.00% | 64.00% | 4.323 |
| art_studies | 25 | 28.00% | 76.00% | 12.00% | 2.088 |
| civil_servant | 25 | 8.00% | 16.00% | 100.00% | 3.447 |
| college_economics | 25 | 32.00% | 72.00% | 60.00% | 3.125 |
| college_programming | 25 | 16.00% | 40.00% | 72.00% | 3.282 |
| electrical_engineer | 25 | 20.00% | 56.00% | 56.00% | 3.044 |
| environmental_impact_assessment_engineer | 25 | 24.00% | 76.00% | 44.00% | 3.005 |
| teacher_qualification | 25 | 16.00% | 48.00% | 32.00% | 2.747 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 25 | 28.00% | 76.00% |
| Other | 75 | 18.67% | 49.33% |
| STEM | 50 | 18.00% | 48.00% |
| Social Science | 50 | 24.00% | 60.00% |
