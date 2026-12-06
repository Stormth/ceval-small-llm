# Logit 打分（baseline 提示词）

- 模型：`models/Qwen2.5-0.5B-Instruct`
- 题数：200
- 准确率：**38.50%**（77/200）
- 格式有效率：**100%**（每道题强制取 A–D 的最大 logit）
- 平均耗时：0.041 s/题

| 学科 | N | 准确率 |
|---|---:|---:|
| accountant | 25 | 48.00% |
| art_studies | 25 | 40.00% |
| civil_servant | 25 | 20.00% |
| college_economics | 25 | 44.00% |
| college_programming | 25 | 40.00% |
| electrical_engineer | 25 | 24.00% |
| environmental_impact_assessment_engineer | 25 | 36.00% |
| teacher_qualification | 25 | 56.00% |
