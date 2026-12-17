# exp00_baseline

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **8.00%**
- Format valid rate: **40.00%**
- Truncation rate: 24.00%
- Total latency: 41.14 s
- Average latency: 1.646 s/question
- Model calls: 25
- Average output tokens: 60.1

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 66.67% | 0.00% | 1.650 |
| art_studies | 3 | 0.00% | 33.33% | 0.00% | 0.463 |
| civil_servant | 3 | 0.00% | 33.33% | 66.67% | 2.390 |
| college_economics | 3 | 0.00% | 33.33% | 33.33% | 2.028 |
| college_programming | 3 | 0.00% | 33.33% | 0.00% | 1.194 |
| electrical_engineer | 3 | 33.33% | 66.67% | 33.33% | 2.022 |
| environmental_impact_assessment_engineer | 3 | 0.00% | 33.33% | 66.67% | 2.653 |
| teacher_qualification | 4 | 25.00% | 25.00% | 0.00% | 0.985 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 33.33% |
| Other | 9 | 0.00% | 44.44% |
| STEM | 6 | 16.67% | 50.00% |
| Social Science | 7 | 14.29% | 28.57% |
