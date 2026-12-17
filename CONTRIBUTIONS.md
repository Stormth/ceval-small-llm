# 成员贡献表

| 成员 | 主要职责 | 负责实验 | 对应代码/配置 | 交叉复现 | commit hash |
|---|---|---|---|---|---|
| A（刘言） | 公共评测流程 + 严格格式提示 | `exp01_strict_prompt` | `configs/experiments/exp1_strict_prompt.yaml` | 复现冯伟的 few-shot：10.5%，correct 199/200 一致 | `f4667cb2` |
| B（冯伟） | 数据与少样本示例 | `exp02_fewshot3` | `configs/experiments/exp2_fewshot.yaml` | 复现陈佳业的 self-check：15.5%，correct 193/200 一致 | `f4667cb2` |
| C（陈佳业） | 自检流程 + 评分检查 | `exp03_selfcheck` | `configs/experiments/exp3_selfcheck.yaml` | 复现郭天航的 vote3：21.0%（与作者一致） | `f4667cb2` |
| D（郭天航） | 采样投票 + 消融 | `exp04_vote3` / `abl_vote1/3/5` | `configs/experiments/exp4_vote3.yaml`、`configs/ablations/*` | 复现刘言的 strict prompt：34.0%，correct 198/200 一致 | `f4667cb2` |

## 已完成的公共工作

- 数据冻结与哈希校验：`data/subset.jsonl`、`data/subset_manifest.json`、`scripts/check_subset.py`
- 评测主流程：`ceval_eval/`（数据、提示、解析、推理、指标）
- 运行与汇总：`scripts/run_eval.py`、`run_parallel.sh`、`merge_shards.py`、`collect_results.py`、`compare_runs.py`
- 测试：`tests/`（14 passed）

## 填写说明

- 每人至少负责一项改进的假设、实现、基线对照、结果和错误分析。
- 每人至少复现另一人的一项关键实验；复现时使用 README，不依赖口头补充。
- 记录对应代码、实验编号、commit hash 和复现结果。
- 如果某人同时承担公共模块，写清楚具体模块，不要只写“写代码”。

> 注：表中 8 个正式实验的 `run_meta.json` 与 `docs/experiment_log.csv` 均记录 commit `f4667cb2`；`2b71d35` 起为结果汇总、文档与扩展实验提交（`100a3a2`、`fd06b05`、`e0a41db`、`231dbaf`、`c36a156`、`f3df1db`），不影响上表 8 项对照。
> 扩展实验（多专家、合成数据、RAG、CoT、STaR、logit 等）超出课程必交范围，`docs/experiment_log.csv` 中标为 `owner=待认领`，需团队认领后再补进本表。
> 交叉复现：同机重复 exp01 已完成；跨人复现四对已全部完成（本地单卡、0.5B、按 README §8.2 执行），准确率差 ≤ 2 题、逐题一致率 96%–99.5%，明细见 `docs/cross_reproduction.md`。
