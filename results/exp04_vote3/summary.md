# exp04_vote3

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 200
- Accuracy: **21.00%**
- Format valid rate: **55.00%**
- Truncation rate: 55.00%
- Total latency: 619.37 s
- Average latency: 3.097 s/question
- Model calls: 600
- Average output tokens: 236.2

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 25 | 24.00% | 56.00% | 64.00% | 3.861 |
| art_studies | 25 | 28.00% | 76.00% | 12.00% | 2.051 |
| civil_servant | 25 | 8.00% | 16.00% | 100.00% | 3.651 |
| college_economics | 25 | 32.00% | 72.00% | 60.00% | 3.187 |
| college_programming | 25 | 16.00% | 40.00% | 72.00% | 3.074 |
| electrical_engineer | 25 | 20.00% | 56.00% | 56.00% | 2.981 |
| environmental_impact_assessment_engineer | 25 | 24.00% | 76.00% | 44.00% | 3.223 |
| teacher_qualification | 25 | 16.00% | 48.00% | 32.00% | 2.747 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 25 | 28.00% | 76.00% |
| Other | 75 | 18.67% | 49.33% |
| STEM | 50 | 18.00% | 48.00% |
| Social Science | 50 | 24.00% | 60.00% |
