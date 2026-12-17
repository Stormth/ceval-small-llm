# exp05_logit_baseline

- Model: `/work/shared_cache/huggingface/transformers/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots/989aa7980e4cf806f80c7fef2b1adb7bc71aa306`
- Questions: 333
- Accuracy: **54.05%**
- Format valid rate: **100.00%**
- Truncation rate: 0.00%
- Total latency: 17.99 s
- Average latency: 0.054 s/question
- Model calls: 333
- Average output tokens: 0.0

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 49 | 57.14% | 100.00% | 0.00% | 0.045 |
| art_studies | 33 | 51.52% | 100.00% | 0.00% | 0.043 |
| civil_servant | 47 | 36.17% | 100.00% | 0.00% | 0.048 |
| college_economics | 55 | 45.45% | 100.00% | 0.00% | 0.085 |
| college_programming | 37 | 67.57% | 100.00% | 0.00% | 0.046 |
| electrical_engineer | 37 | 40.54% | 100.00% | 0.00% | 0.048 |
| environmental_impact_assessment_engineer | 31 | 48.39% | 100.00% | 0.00% | 0.053 |
| teacher_qualification | 44 | 86.36% | 100.00% | 0.00% | 0.052 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 33 | 51.52% | 100.00% |
| Other | 127 | 47.24% | 100.00% |
| STEM | 74 | 54.05% | 100.00% |
| Social Science | 99 | 63.64% | 100.00% |
