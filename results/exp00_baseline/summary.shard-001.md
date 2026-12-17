# exp00_baseline

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **12.00%**
- Format valid rate: **40.00%**
- Truncation rate: 16.00%
- Total latency: 36.18 s
- Average latency: 1.447 s/question
- Model calls: 25
- Average output tokens: 52.8

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 33.33% | 33.33% | 2.223 |
| art_studies | 4 | 25.00% | 50.00% | 0.00% | 0.762 |
| civil_servant | 3 | 0.00% | 33.33% | 66.67% | 2.163 |
| college_economics | 3 | 0.00% | 66.67% | 0.00% | 1.482 |
| college_programming | 3 | 0.00% | 0.00% | 0.00% | 1.704 |
| electrical_engineer | 3 | 0.00% | 66.67% | 0.00% | 0.721 |
| environmental_impact_assessment_engineer | 3 | 0.00% | 0.00% | 33.33% | 1.991 |
| teacher_qualification | 3 | 66.67% | 66.67% | 0.00% | 0.759 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 4 | 25.00% | 50.00% |
| Other | 9 | 0.00% | 22.22% |
| STEM | 6 | 0.00% | 33.33% |
| Social Science | 6 | 33.33% | 66.67% |
