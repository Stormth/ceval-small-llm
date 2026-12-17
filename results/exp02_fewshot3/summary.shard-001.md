# exp02_fewshot3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **12.00%**
- Format valid rate: **20.00%**
- Truncation rate: 8.00%
- Total latency: 16.35 s
- Average latency: 0.654 s/question
- Model calls: 25
- Average output tokens: 21.9

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 66.67% | 100.00% | 0.00% | 0.959 |
| art_studies | 4 | 0.00% | 0.00% | 0.00% | 0.210 |
| civil_servant | 3 | 0.00% | 0.00% | 66.67% | 2.657 |
| college_economics | 3 | 0.00% | 0.00% | 0.00% | 0.206 |
| college_programming | 3 | 0.00% | 0.00% | 0.00% | 0.195 |
| electrical_engineer | 3 | 0.00% | 0.00% | 0.00% | 0.193 |
| environmental_impact_assessment_engineer | 3 | 0.00% | 33.33% | 0.00% | 0.801 |
| teacher_qualification | 3 | 33.33% | 33.33% | 0.00% | 0.160 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 4 | 0.00% | 0.00% |
| Other | 9 | 22.22% | 44.44% |
| STEM | 6 | 0.00% | 0.00% |
| Social Science | 6 | 16.67% | 16.67% |
