# exp01_strict_prompt

- Model: `models/Qwen2.5-1.5B-Instruct`
- Questions: 200
- Accuracy: **60.00%**
- Format valid rate: **99.50%**
- Truncation rate: 0.00%
- Total latency: 10.92 s
- Average latency: 0.055 s/question
- Model calls: 200
- Average output tokens: 1.0

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 25 | 60.00% | 100.00% | 0.00% | 0.086 |
| art_studies | 25 | 52.00% | 96.00% | 0.00% | 0.052 |
| civil_servant | 25 | 60.00% | 100.00% | 0.00% | 0.053 |
| college_economics | 25 | 52.00% | 100.00% | 0.00% | 0.048 |
| college_programming | 25 | 60.00% | 100.00% | 0.00% | 0.050 |
| electrical_engineer | 25 | 44.00% | 100.00% | 0.00% | 0.048 |
| environmental_impact_assessment_engineer | 25 | 72.00% | 100.00% | 0.00% | 0.049 |
| teacher_qualification | 25 | 80.00% | 100.00% | 0.00% | 0.049 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 25 | 52.00% | 96.00% |
| Other | 75 | 64.00% | 100.00% |
| STEM | 50 | 52.00% | 100.00% |
| Social Science | 50 | 66.00% | 100.00% |
