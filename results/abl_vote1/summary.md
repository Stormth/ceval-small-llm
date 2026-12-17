# abl_vote1

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 200
- Accuracy: **9.50%**
- Format valid rate: **25.00%**
- Truncation rate: 40.00%
- Total latency: 456.58 s
- Average latency: 2.283 s/question
- Model calls: 200
- Average output tokens: 81.9

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 25 | 16.00% | 28.00% | 40.00% | 2.726 |
| art_studies | 25 | 12.00% | 32.00% | 12.00% | 1.119 |
| civil_servant | 25 | 0.00% | 8.00% | 80.00% | 2.884 |
| college_economics | 25 | 8.00% | 20.00% | 40.00% | 2.268 |
| college_programming | 25 | 8.00% | 24.00% | 56.00% | 2.481 |
| electrical_engineer | 25 | 4.00% | 36.00% | 44.00% | 2.509 |
| environmental_impact_assessment_engineer | 25 | 16.00% | 32.00% | 20.00% | 2.087 |
| teacher_qualification | 25 | 12.00% | 20.00% | 28.00% | 2.189 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 25 | 12.00% | 32.00% |
| Other | 75 | 10.67% | 22.67% |
| STEM | 50 | 6.00% | 30.00% |
| Social Science | 50 | 10.00% | 20.00% |
