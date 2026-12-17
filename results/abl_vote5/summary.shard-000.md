# abl_vote5

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **32.00%**
- Format valid rate: **68.00%**
- Truncation rate: 76.00%
- Total latency: 78.69 s
- Average latency: 3.147 s/question
- Model calls: 125
- Average output tokens: 418.1

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 4 | 75.00% | 75.00% | 75.00% | 3.682 |
| art_studies | 3 | 0.00% | 66.67% | 66.67% | 2.880 |
| civil_servant | 3 | 33.33% | 66.67% | 66.67% | 3.303 |
| college_economics | 3 | 33.33% | 66.67% | 100.00% | 3.290 |
| college_programming | 3 | 0.00% | 33.33% | 100.00% | 3.275 |
| electrical_engineer | 3 | 33.33% | 100.00% | 33.33% | 2.219 |
| environmental_impact_assessment_engineer | 3 | 33.33% | 66.67% | 100.00% | 3.369 |
| teacher_qualification | 3 | 33.33% | 66.67% | 66.67% | 2.984 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 66.67% |
| Other | 10 | 50.00% | 70.00% |
| STEM | 6 | 16.67% | 66.67% |
| Social Science | 6 | 33.33% | 66.67% |
