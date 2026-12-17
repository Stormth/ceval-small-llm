# exp00_baseline

- Model: `models/Qwen2.5-0.5B-Instruct`
- Questions: 25
- Accuracy: **12.00%**
- Format valid rate: **40.00%**
- Truncation rate: 28.00%
- Total latency: 48.22 s
- Average latency: 1.929 s/question
- Model calls: 25
- Average output tokens: 69.3

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 3 | 0.00% | 66.67% | 33.33% | 2.349 |
| art_studies | 3 | 0.00% | 33.33% | 0.00% | 0.740 |
| civil_servant | 3 | 0.00% | 0.00% | 100.00% | 3.466 |
| college_economics | 3 | 33.33% | 33.33% | 66.67% | 2.533 |
| college_programming | 3 | 0.00% | 33.33% | 0.00% | 1.569 |
| electrical_engineer | 4 | 0.00% | 50.00% | 0.00% | 1.822 |
| environmental_impact_assessment_engineer | 3 | 66.67% | 100.00% | 0.00% | 1.197 |
| teacher_qualification | 3 | 0.00% | 0.00% | 33.33% | 1.790 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 3 | 0.00% | 33.33% |
| Other | 9 | 22.22% | 55.56% |
| STEM | 7 | 0.00% | 42.86% |
| Social Science | 6 | 16.67% | 16.67% |
