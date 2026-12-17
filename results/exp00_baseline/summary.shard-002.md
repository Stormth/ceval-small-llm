# exp00_baseline

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **16.00%**
- Format valid rate: **36.00%**
- Truncation rate: 28.00%
- Total latency: 52.04 s
- Average latency: 2.082 s/question
- Model calls: 25
- Average output tokens: 80.2

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 0.00% | 33.33% | 2.612 |
| art_studies | 3 | 0.00% | 66.67% | 0.00% | 0.594 |
| civil_servant | 4 | 0.00% | 25.00% | 100.00% | 3.201 |
| college_economics | 3 | 66.67% | 66.67% | 0.00% | 1.896 |
| college_programming | 3 | 0.00% | 0.00% | 0.00% | 1.993 |
| electrical_engineer | 3 | 0.00% | 0.00% | 33.33% | 2.431 |
| environmental_impact_assessment_engineer | 3 | 66.67% | 66.67% | 0.00% | 1.347 |
| teacher_qualification | 3 | 0.00% | 66.67% | 33.33% | 2.206 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 66.67% |
| Other | 10 | 20.00% | 30.00% |
| STEM | 6 | 0.00% | 0.00% |
| Social Science | 6 | 33.33% | 66.67% |
