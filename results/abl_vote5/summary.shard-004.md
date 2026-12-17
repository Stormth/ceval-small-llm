# abl_vote5

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **28.00%**
- Format valid rate: **80.00%**
- Truncation rate: 60.00%
- Total latency: 80.78 s
- Average latency: 3.231 s/question
- Model calls: 125
- Average output tokens: 400.0

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 66.67% | 66.67% | 4.255 |
| art_studies | 3 | 100.00% | 100.00% | 33.33% | 2.271 |
| civil_servant | 3 | 33.33% | 100.00% | 100.00% | 3.260 |
| college_economics | 3 | 33.33% | 66.67% | 66.67% | 3.064 |
| college_programming | 4 | 25.00% | 75.00% | 25.00% | 3.243 |
| electrical_engineer | 3 | 33.33% | 100.00% | 66.67% | 3.372 |
| environmental_impact_assessment_engineer | 3 | 0.00% | 66.67% | 100.00% | 3.704 |
| teacher_qualification | 3 | 0.00% | 66.67% | 33.33% | 2.679 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 100.00% | 100.00% |
| Other | 9 | 11.11% | 77.78% |
| STEM | 7 | 28.57% | 85.71% |
| Social Science | 6 | 16.67% | 66.67% |
