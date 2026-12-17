# exp00_baseline

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 200
- Accuracy: **12.00%**
- Format valid rate: **34.50%**
- Truncation rate: 28.00%
- Total latency: 364.45 s
- Average latency: 1.822 s/question
- Model calls: 200
- Average output tokens: 68.2

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 25 | 4.00% | 24.00% | 28.00% | 2.350 |
| art_studies | 25 | 12.00% | 48.00% | 0.00% | 0.687 |
| civil_servant | 25 | 4.00% | 20.00% | 88.00% | 2.994 |
| college_economics | 25 | 16.00% | 40.00% | 32.00% | 2.006 |
| college_programming | 25 | 4.00% | 24.00% | 24.00% | 1.815 |
| electrical_engineer | 25 | 12.00% | 48.00% | 20.00% | 1.725 |
| environmental_impact_assessment_engineer | 25 | 28.00% | 44.00% | 16.00% | 1.752 |
| teacher_qualification | 25 | 16.00% | 28.00% | 16.00% | 1.249 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 25 | 12.00% | 48.00% |
| Other | 75 | 12.00% | 29.33% |
| STEM | 50 | 8.00% | 36.00% |
| Social Science | 50 | 16.00% | 34.00% |
