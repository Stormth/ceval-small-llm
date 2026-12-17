# exp00_baseline

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **12.00%**
- Format valid rate: **28.00%**
- Truncation rate: 28.00%
- Total latency: 43.69 s
- Average latency: 1.748 s/question
- Model calls: 25
- Average output tokens: 65.3

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 0.00% | 66.67% | 2.971 |
| art_studies | 3 | 33.33% | 33.33% | 0.00% | 0.597 |
| civil_servant | 3 | 0.00% | 0.00% | 100.00% | 3.119 |
| college_economics | 3 | 33.33% | 33.33% | 33.33% | 2.348 |
| college_programming | 3 | 0.00% | 33.33% | 33.33% | 1.652 |
| electrical_engineer | 3 | 33.33% | 66.67% | 0.00% | 1.166 |
| environmental_impact_assessment_engineer | 4 | 0.00% | 25.00% | 0.00% | 1.865 |
| teacher_qualification | 3 | 0.00% | 33.33% | 0.00% | 0.224 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 33.33% | 33.33% |
| Other | 10 | 0.00% | 10.00% |
| STEM | 6 | 16.67% | 50.00% |
| Social Science | 6 | 16.67% | 33.33% |
