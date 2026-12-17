# exp03_selfcheck

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 200
- Accuracy: **16.00%**
- Format valid rate: **42.50%**
- Truncation rate: 38.50%
- Total latency: 730.54 s
- Average latency: 3.653 s/question
- Model calls: 400
- Average output tokens: 138.1

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 25 | 12.00% | 56.00% | 40.00% | 4.341 |
| art_studies | 25 | 12.00% | 48.00% | 8.00% | 2.232 |
| civil_servant | 25 | 20.00% | 40.00% | 88.00% | 4.911 |
| college_economics | 25 | 16.00% | 32.00% | 36.00% | 3.657 |
| college_programming | 25 | 4.00% | 32.00% | 36.00% | 3.446 |
| electrical_engineer | 25 | 20.00% | 56.00% | 28.00% | 3.557 |
| environmental_impact_assessment_engineer | 25 | 16.00% | 36.00% | 24.00% | 3.656 |
| teacher_qualification | 25 | 28.00% | 40.00% | 48.00% | 3.422 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 25 | 12.00% | 48.00% |
| Other | 75 | 16.00% | 44.00% |
| STEM | 50 | 12.00% | 44.00% |
| Social Science | 50 | 22.00% | 36.00% |
