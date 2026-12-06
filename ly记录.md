# ly 实验记录

- 项目：C-Eval 小语言模型评测（`ceval-small-llm`）
- 记录日期：2026-12-02
- 机器：**RTX 5060 Laptop GPU，8 GB**（驱动 591.86 / CUDA 13.1）
- 环境：Python 3.10.21，`torch 2.14.0+cu130`，`transformers 4.57.6`
- 结果整理：`ly相关/`（原始 `outputs/` 保留，没有删除）

## 1. 数据是怎么来的

| 项目 | 内容 |
|---|---|
| 来源 | C-Eval `val`，Hugging Face `ceval/ceval-exam` |
| 规模 | 8 个学科 × 25 题 = **200 题** |
| 抽样 | 每科独立随机种子 `42:subject:val`，无放回，跑模型前固定 |
| 文件 | `data/subset.jsonl`（102 KB） |
| 哈希 | `e3b946cec2379cad8349a5f0628648a81574e95c54d5b5e972fcf41739e709ae` |
| 少样本 | `data/fewshot_examples.jsonl`，24 条 dev（每科 3 条） |

所有实验都只读取这同一份 200 题，不重新抽样。

## 2. 模型

| 模型 | 本地目录 | 权重 SHA256 |
|---|---|---|
| Qwen2.5-0.5B-Instruct | `models/Qwen2.5-0.5B-Instruct` | `fdf756fa...288fb7fe` |
| Qwen2.5-1.5B-Instruct | `models/Qwen2.5-1.5B-Instruct` | `dd924a11...83c6d3ee` |

两者均为 fp16，从 ModelScope 下载，哈希与清单一致。

## 3. 实验方法

| 实验 | 做法 |
|---|---|
| baseline | 官方风格零样本，greedy，`max_new_tokens=128` |
| strict | 严格提示“只输出一个字母”，`max_new_tokens=32` |
| fewshot3 | 每科 3 条 dev 示例 |
| selfcheck | 先作答，再复核一次，共 2 次调用 |
| logit | 不生成文字，在“答案：”位置比较 A/B/C/D 的 logits，取最大 |

logit 脚本：`ly相关/工具/logit_eval.py`（原件 `C:\Users\ly\Desktop\临时\gpu_probe\logit_eval.py`）。

## 4. 结果

### 0.5B

| 实验 | 准确率 | 格式有效 | 截断 | 平均耗时 | 调用/题 |
|---|---:|---:|---:|---:|---:|
| baseline | 11.0%（22/200） | 32.5% | 27.5% | 1.63 s | 1 |
| strict | **34.0%**（68/200） | 100% | 0% | 0.084 s | 1 |
| logit + baseline 提示 | **38.5%**（77/200） | 100% | 0% | 0.041 s | 1 |
| logit + strict 提示 | 34.0%（68/200） | 100% | 0% | 0.041 s | 1 |

### 1.5B

| 实验 | 准确率 | 格式有效 | 截断 | 平均耗时 | 调用/题 |
|---|---:|---:|---:|---:|---:|
| baseline | 17.0%（34/200） | 29.0% | 30.0% | 1.69 s | 1 |
| strict | **60.0%**（120/200） | 99.5% | 0% | 0.055 s | 1 |
| fewshot3 | 18.0%（36/200） | 30.0% | 5.5% | 0.328 s | 1 |
| selfcheck | 16.5%（33/200） | 33.5% | 33.5% | 2.80 s | 2 |
| logit + baseline 提示 | 52.5%（105/200） | 100% | 0% | 0.044 s | 1 |
| logit + strict 提示 | **60.0%**（120/200） | 100% | 0% | 0.051 s | 1 |

## 5. 复现命令

在项目根目录、激活 `.venv` 后执行：

```powershell
# 0.5B baseline（2026-12-01）
.\.venv\Scripts\python.exe scripts/run_eval.py --config configs/experiments/baseline.yaml `
  --model-path models/Qwen2.5-0.5B-Instruct --offline --device cuda `
  --run-dir outputs/real_baseline_200 --overwrite

# 0.5B strict
.\.venv\Scripts\python.exe scripts/run_eval.py --config configs/experiments/exp1_strict_prompt.yaml `
  --model-path models/Qwen2.5-0.5B-Instruct --offline --device cuda `
  --run-dir outputs/suite_0p5b/exp01_strict --overwrite

# 1.5B baseline
.\.venv\Scripts\python.exe scripts/run_eval.py --config configs/experiments/baseline_1p5b.yaml `
  --model-path models/Qwen2.5-1.5B-Instruct --offline --device cuda `
  --run-dir outputs/real_1p5b_200 --overwrite

# 1.5B strict
.\.venv\Scripts\python.exe scripts/run_eval.py --config configs/experiments/exp1_strict_prompt.yaml `
  --model-path models/Qwen2.5-1.5B-Instruct --offline --device cuda `
  --run-dir outputs/suite_1p5b/exp01_strict --overwrite

# 1.5B fewshot3 / selfcheck
.\.venv\Scripts\python.exe scripts/run_eval.py --config configs/experiments/exp2_fewshot.yaml `
  --model-path models/Qwen2.5-1.5B-Instruct --offline --device cuda `
  --run-dir outputs/suite_1p5b/exp02_fewshot --overwrite

.\.venv\Scripts\python.exe scripts/run_eval.py --config configs/experiments/exp3_selfcheck.yaml `
  --model-path models/Qwen2.5-1.5B-Instruct --offline --device cuda `
  --run-dir outputs/suite_1p5b/exp03_selfcheck --overwrite

# logit（以 1.5B strict 为例；其余换模型/template/run-dir）
.\.venv\Scripts\python.exe C:\Users\ly\Desktop\临时\gpu_probe\logit_eval.py `
  --model-path models/Qwen2.5-1.5B-Instruct --template strict `
  --run-dir outputs/logit_1p5b_strict
```

## 6. `ly相关` 目录对应关系

| 文件夹 | 来源 | 说明 |
|---|---|---|
| `ly相关/0.5B/baseline/` | `outputs/real_baseline_200/` | 4 个文件 |
| `ly相关/0.5B/strict/` | `outputs/suite_0p5b/exp01_strict/` | 4 个文件 |
| `ly相关/0.5B/logit_baseline_prompt/` | `outputs/logit_0p5b_baseline/` | 3 个文件 |
| `ly相关/0.5B/logit_strict_prompt/` | `outputs/logit_0p5b_strict/` | 3 个文件 |
| `ly相关/1.5B/baseline/` | `outputs/real_1p5b_200/` | 4 个文件 |
| `ly相关/1.5B/strict/` | `outputs/suite_1p5b/exp01_strict/` | 4 个文件 |
| `ly相关/1.5B/fewshot3/` | `outputs/suite_1p5b/exp02_fewshot/` | 4 个文件 |
| `ly相关/1.5B/selfcheck/` | `outputs/suite_1p5b/exp03_selfcheck/` | 4 个文件 |
| `ly相关/1.5B/logit_baseline_prompt/` | `outputs/logit_1p5b_baseline/` | 3 个文件 |
| `ly相关/1.5B/logit_strict_prompt/` | `outputs/logit_1p5b_strict/` | 3 个文件 |
| `ly相关/工具/` | `gpu_probe/` | logit 脚本、分析脚本 |
| `ly相关/分析/` | `gpu_probe/accuracy_report.txt` | 0.5B baseline 低分原因分析 |

每个 `run_eval` 目录里都有：

- `per_question.shard-000.jsonl`：逐题原始输出、抽取结果、对错、token 数、耗时
- `summary.shard-000.md` / `.json`：汇总指标
- `run_meta.json`：模型、GPU、torch/transformers、子集哈希

logit 目录里是 `per_question.jsonl` + `summary.json` + `summary.md`，没有 `run_meta.json`。

## 7. 结论与注意

- baseline 的 11%/17% 主要是**格式和截断**造成的；0.5B baseline 在可解析的 65 题里正确率约 33.8%。
- strict 和 logit 都能把格式问题消掉；1.5B strict 达到 **60%**。
- 1.5B 的 strict 生成和 logit strict 都是 60%，说明 strict 提示下第一个 token 本来就是字母。
- 0.5B 最优是 logit + baseline 提示（38.5%），比 strict 生成（34%）略高。
- logit 会强制在 A–D 中选一个，即使模型想弃权；提示词不同，分数会变（0.5B 和 1.5B 的最优提示词相反）。
- 200 题是自选子集，不是完整 C-Eval 官方成绩；样本量小，几个百分点的差异有噪声。

## 8. 未完成 / 备注

- 1.5B：`vote1 / vote3 / vote5` 未跑（做到 selfcheck 后按你的要求暂停）。
- 0.5B：`fewshot3 / selfcheck / vote` 未跑。
- `abl_vote3` 与 `exp04_vote3` 配置相同，计划用 exp04 作为 3 次采样点，不重复跑。
- 7B GGUF 已下载到 `models/Qwen2.5-7B-Instruct-GGUF`（4.36 GB），但课题候选池是 0.5B–3B，未纳入正式结果；不需要可以删除。
