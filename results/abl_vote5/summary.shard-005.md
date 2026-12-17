# abl_vote5

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **32.00%**
- Format valid rate: **64.00%**
- Truncation rate: 60.00%
- Total latency: 81.87 s
- Average latency: 3.275 s/question
- Model calls: 125
- Average output tokens: 413.5

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 33.33% | 100.00% | 100.00% | 4.319 |
| art_studies | 3 | 33.33% | 33.33% | 0.00% | 2.319 |
| civil_servant | 3 | 0.00% | 0.00% | 100.00% | 3.399 |
| college_economics | 3 | 33.33% | 100.00% | 66.67% | 3.648 |
| college_programming | 3 | 0.00% | 0.00% | 100.00% | 4.030 |
| electrical_engineer | 4 | 25.00% | 100.00% | 50.00% | 3.362 |
| environmental_impact_assessment_engineer | 3 | 66.67% | 100.00% | 33.33% | 2.735 |
| teacher_qualification | 3 | 66.67% | 66.67% | 33.33% | 2.357 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 33.33% | 33.33% |
| Other | 9 | 33.33% | 66.67% |
| STEM | 7 | 14.29% | 57.14% |
| Social Science | 6 | 50.00% | 83.33% |
