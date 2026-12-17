# abl_vote5

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 200
- Accuracy: **31.50%**
- Format valid rate: **72.00%**
- Truncation rate: 66.50%
- Total latency: 645.16 s
- Average latency: 3.226 s/question
- Model calls: 1000
- Average output tokens: 399.9

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 25 | 48.00% | 84.00% | 76.00% | 3.999 |
| art_studies | 25 | 28.00% | 68.00% | 32.00% | 2.377 |
| civil_servant | 25 | 12.00% | 48.00% | 96.00% | 3.508 |
| college_economics | 25 | 48.00% | 88.00% | 80.00% | 3.205 |
| college_programming | 25 | 28.00% | 64.00% | 64.00% | 3.242 |
| electrical_engineer | 25 | 20.00% | 84.00% | 60.00% | 3.273 |
| environmental_impact_assessment_engineer | 25 | 36.00% | 84.00% | 76.00% | 3.357 |
| teacher_qualification | 25 | 32.00% | 56.00% | 48.00% | 2.845 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 25 | 28.00% | 68.00% |
| Other | 75 | 32.00% | 72.00% |
| STEM | 50 | 24.00% | 74.00% |
| Social Science | 50 | 40.00% | 72.00% |
