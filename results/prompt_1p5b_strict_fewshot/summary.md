# strict_fewshot3

- Model: `/work/shared_cache/huggingface/transformers/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots/989aa7980e4cf806f80c7fef2b1adb7bc71aa306`
- Questions: 333
- Accuracy: **60.06%**
- Format valid rate: **100.00%**
- Truncation rate: 0.00%
- Total latency: 23.53 s
- Average latency: 0.071 s/question
- Model calls: 333
- Average output tokens: 1.0

## Per subject

| Subject | N | Accuracy | Format valid | Truncated | Avg latency (s) |
|---|---:|---:|---:|---:|---:|
| accountant | 49 | 63.27% | 100.00% | 0.00% | 0.061 |
| art_studies | 33 | 54.55% | 100.00% | 0.00% | 0.061 |
| civil_servant | 47 | 55.32% | 100.00% | 0.00% | 0.064 |
| college_economics | 55 | 50.91% | 100.00% | 0.00% | 0.118 |
| college_programming | 37 | 56.76% | 100.00% | 0.00% | 0.062 |
| electrical_engineer | 37 | 54.05% | 100.00% | 0.00% | 0.060 |
| environmental_impact_assessment_engineer | 31 | 70.97% | 100.00% | 0.00% | 0.060 |
| teacher_qualification | 44 | 77.27% | 100.00% | 0.00% | 0.060 |

## Per category

| Category | N | Accuracy | Format valid |
|---|---:|---:|---:|
| Humanities | 33 | 54.55% | 100.00% |
| Other | 127 | 62.20% | 100.00% |
| STEM | 74 | 55.41% | 100.00% |
| Social Science | 99 | 62.63% | 100.00% |
