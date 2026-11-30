# 交叉复现记录

每名成员至少复现另一名成员的一项关键实验。复现时只依据 README 和配置，不依赖口头补充。

## 已完成：同机重复验证

| 复现人 | 被复现人 | 实验编号 | 命令 | 复现结果 | 与原作者是否一致 | 差异说明 |
|---|---|---|---|---|---|---|
| 本机操作者（同机重复） | 原 exp01 | exp01_strict_prompt | `HF_HUB_OFFLINE=1 EXTRA_ARGS="--model-path models/Qwen2.5-0.5B-Instruct --offline" bash scripts/run_parallel.sh configs/experiments/exp1_strict_prompt.yaml 8 /tmp/repro_exp01` | 准确率 35.0%，格式有效率 100% | 是 | 200 题 `extracted`、`correct`、`raw_output` 全部逐题一致（0 差异） |

## 待成员执行：跨人交叉复现

| 复现人 | 被复现人 | 实验编号 | 命令 | 复现结果 | 与原作者是否一致 | 差异说明 |
|---|---|---|---|---|---|---|
| A | B | exp02_fewshot3 | 待执行 |  |  |  |
| B | C | exp03_selfcheck | 待执行 |  |  |  |
| C | D | exp04_vote3 | 待执行 |  |  |  |
| D | A | exp01_strict_prompt | 待执行 |  |  |  |

## 复现检查

- [x] 使用同一份 `data/subset.jsonl`（SHA256 `e3b946ce...` 一致）
- [x] 使用同一模型和精度（`Qwen2.5-0.5B-Instruct`，fp16）
- [x] 使用同一解析器和评分脚本（`parse_answer` / `merge_shards.py`）
- [x] 结果完全一致（同机重复，贪心解码确定性）
- [ ] 跨人复现（需其他成员在不同账号/节点按 README 执行）
- [ ] 如结果不一致，记录排查过程（本次无不一致）

> 说明：同机重复只能验证脚本与评分的确定性；真正的“交叉复现”需要其他成员在独立环境按 README 执行，待补齐。
