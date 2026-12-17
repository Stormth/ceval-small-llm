# exp00_baseline

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **20.00%**
- Format valid rate: **40.00%**
- Truncation rate: 28.00%
- Total latency: 44.65 s
- Average latency: 1.786 s/question
- Model calls: 25
- Average output tokens: 68.3

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 4 | 25.00% | 25.00% | 25.00% | 2.523 |
| art_studies | 3 | 0.00% | 66.67% | 0.00% | 0.647 |
| civil_servant | 3 | 33.33% | 33.33% | 66.67% | 2.746 |
| college_economics | 3 | 0.00% | 33.33% | 33.33% | 1.879 |
| college_programming | 3 | 0.00% | 0.00% | 100.00% | 3.066 |
| electrical_engineer | 3 | 33.33% | 100.00% | 0.00% | 0.910 |
| environmental_impact_assessment_engineer | 3 | 33.33% | 33.33% | 0.00% | 1.027 |
| teacher_qualification | 3 | 33.33% | 33.33% | 0.00% | 1.243 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 66.67% |
| Other | 10 | 30.00% | 30.00% |
| STEM | 6 | 16.67% | 50.00% |
| Social Science | 6 | 16.67% | 33.33% |
