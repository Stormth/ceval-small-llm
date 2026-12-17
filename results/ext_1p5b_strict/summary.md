# exp01_strict_prompt

- Model: `/work/shared_cache/huggingface/transformers/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots/989aa7980e4cf806f80c7fef2b1adb7bc71aa306`
- Questions: 333
- Accuracy: **61.86%**
- Format valid rate: **99.40%**
- Truncation rate: 0.00%
- Total latency: 27.22 s
- Average latency: 0.082 s/question
- Model calls: 333
- Average output tokens: 1.0

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 49 | 61.22% | 100.00% | 0.00% | 0.062 |
| art_studies | 33 | 57.58% | 96.97% | 0.00% | 0.068 |
| civil_servant | 47 | 61.70% | 100.00% | 0.00% | 0.064 |
| college_economics | 55 | 49.09% | 100.00% | 0.00% | 0.173 |
| college_programming | 37 | 62.16% | 100.00% | 0.00% | 0.063 |
| electrical_engineer | 37 | 56.76% | 97.30% | 0.00% | 0.066 |
| environmental_impact_assessment_engineer | 31 | 74.19% | 100.00% | 0.00% | 0.061 |
| teacher_qualification | 44 | 77.27% | 100.00% | 0.00% | 0.063 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 33 | 57.58% | 96.97% |
| Other | 127 | 64.57% | 100.00% |
| STEM | 74 | 59.46% | 98.65% |
| Social Science | 99 | 61.62% | 100.00% |
