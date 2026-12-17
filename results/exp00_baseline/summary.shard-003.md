# exp00_baseline

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **8.00%**
- Format valid rate: **36.00%**
- Truncation rate: 36.00%
- Total latency: 49.74 s
- Average latency: 1.990 s/question
- Model calls: 25
- Average output tokens: 71.4

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 0.00% | 0.00% | 1.428 |
| art_studies | 3 | 0.00% | 66.67% | 0.00% | 0.826 |
| civil_servant | 3 | 0.00% | 33.33% | 100.00% | 3.824 |
| college_economics | 4 | 0.00% | 50.00% | 25.00% | 1.568 |
| college_programming | 3 | 0.00% | 33.33% | 66.67% | 3.196 |
| electrical_engineer | 3 | 0.00% | 33.33% | 66.67% | 2.672 |
| environmental_impact_assessment_engineer | 3 | 66.67% | 66.67% | 0.00% | 1.421 |
| teacher_qualification | 3 | 0.00% | 0.00% | 33.33% | 1.121 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 66.67% |
| Other | 9 | 22.22% | 33.33% |
| STEM | 6 | 0.00% | 33.33% |
| Social Science | 7 | 0.00% | 28.57% |
