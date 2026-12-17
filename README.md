# C-Eval 小语言模型评测工程

面向课程课题《C-Eval 基准上的小语言模型评测、改进与消融分析》的可复现评测工程：用 PyTorch + Transformers 加载小型中文指令模型，在**冻结的 200 题 C-Eval 子集**上完成基线、4 项成员改进与 1 组采样次数消融，并给出本机与集群两条可执行路径。

> **口径声明**：本项目所有数字均为「C-Eval 本组自选子集」结果，不是完整 C-Eval 官方成绩，也不是独立测试集成绩。
> **禁止**：把模型卡/论文数字当作自己的基线；按模型答对与否挑题或删题；只重跑答错题目；对某个方案单独调解析器。

> 📄 **完整结果与分析见 [docs/final_report.md](docs/final_report.md)**（基线、解析口径、多专家、文理双模型、全参微调、RAG、投票等正负结果）。

## 结论速览

- **1.5B 最佳**：八专家 **63.5%**（1 次调用）；叠加 **logit 置信度回退约 66.1%**（333 集：200 调阈值 / 133 留出验证）。
- **0.5B 最佳**：文理双模型 **47.0%**（200 题）/ **48.65%**（333 题），仅 2 份 0.94GB 模型。
- **规模效应 > 方法效应**：strict 从 0.5B 35% → 1.5B 60%；专家在 0.5B 上 +12pp（显著），在 1.5B 上仅 +3.5pp。
- **解析口径是最大的隐形变量**：baseline 12.0% → 宽松解析 **35.5%**；基线低分主要是格式不可解析。
- **有效**：多专家路由（0.5B p=0.025）、logit 置信度回退、少样本仅对 0.5B base 有效（+6.9pp，p=0.03）。
- **无效（负结果）**：更多合成数据、全参微调（纯合成）、CoT/STaR、合成知识库 RAG、三专家、0.5B 投票。
- **后续方向**：真实领域语料 + 高质量推理数据（而非小模型自采样）。

---

## 1. 当前进展（先读这一节）

### 1.1 已完成：`Qwen/Qwen2.5-0.5B-Instruct` 全部 8 个实验

在 8 × RTX 4090 D、离线模式、同一份 200 题子集上完成（每个实验 200 题，fp16，`commit f4667cb2`）。

| 实验 | 改动 | 准确率 | 格式有效 | 截断 | 平均耗时 | 调用/题 |
|---|---|---:|---:|---:|---:|---:|
| exp00 baseline | 官方风格零样本，greedy，`max_new_tokens=128` | 12.0% | 34.5% | 28.0% | 1.82 s | 1 |
| exp01 strict | 严格格式提示，`max_new_tokens=32` | **35.0%** | **100%** | 0% | 0.16 s | 1 |
| exp02 fewshot3 | 每科 3 条 dev 示例 | 11.0% | 29.0% | 16.5% | 1.06 s | 1 |
| exp03 selfcheck | 作答 + 复核两轮 | 16.0% | 42.5% | 38.5% | 3.65 s | 2 |
| exp04 vote3 | 采样 3 次多数投票（T=0.7） | 21.0% | 55.0% | 55.0% | 3.10 s | 3 |
| abl_vote1 | 消融：采样 1 次 | 9.5% | 25.0% | 40.0% | 2.28 s | 1 |
| abl_vote3 | 消融：采样 3 次 | 21.0% | 55.0% | 55.0% | 3.13 s | 3 |
| abl_vote5 | 消融：采样 5 次 | 31.5% | 72.0% | 66.5% | 3.23 s | 5 |

已归档的分析材料：`docs/experiment_log.csv`（8 个实验完整记录）、`docs/error_cases.md`（7 个真实错误案例与 `raw_output`）、`docs/cross_reproduction.md`（同机重复验证：exp01 重跑 200 题答案与原始输出零差异）、`data/env_report.json`、`data/model_manifest.json`。1.5B 演示结果在 `outputs/_demo_1p5b/`，不属于正式对照。

> ⚠️ **解析口径敏感性**：用备选解析器对同一批 `raw_output` 重打分，baseline 由 12.0% 升到 35.5%（格式有效 82.5%），fewshot 升到 37.0%，strict 仍为 35.0%。说明“严格提示收益最大”主要是冻结解析器造成的口径差异，需双口径报告。详见 §9 P3 与 `outputs/sensitivity_mcnemar.md`。

> ✅ 子集内容已核对：仓库内 `data/subset.jsonl`（LF）的 SHA256 为 `e3b946ce…`，与 `data/subset_manifest.json` 一致；此前看到的 `92c3e860…` 只是 Windows 检出把 LF 转成 CRLF 后的变体（逐题内容相同）。`check_subset.py` 现已对换行归一化，跨平台均通过。

### 1.2 待办（接手后按序处理）

| 项目 | 状态 | 说明 |
|---|---|---|
| **子集一致性** | ✅ 已解决 | `manifest` 与仓库 LF 文件哈希一致（`e3b946ce…`）；`92c3e860…` 是同一内容的 CRLF 变体。`check_subset.py` 已做换行归一化。见 §9 P1 |
| 本机复现验证 | ⚠️ 待核对 | 本机 16.5% 与集群 12.0% 不同，但子集内容一致；更可能是 `transformers 4.49` vs `5.17`、torch/GPU 差异导致 greedy 分叉，需同版本重跑确认。见 §2.3 |
| exp01 实验设计 | ⚠️ 需说明 | 同时改了提示模板与 `max_new_tokens`（128→32），是双变量，见 §9 P2 |
| 集群运行方式 | ⚠️ 需说明 | 课题要求“不依赖学校 GPU 服务器”，当前正式结果来自 8×4090 D，见 §9 P5 |

---

## 2. 本机环境与性能实测（RTX 3050 Laptop，4 GB）

| 项目 | 实测值 |
|---|---|
| OS / Shell | Windows / PowerShell 5.1 |
| Python | 3.11.4 |
| torch | 2.2.1 + cu121（`torch.cuda.is_available()=True`） |
| transformers | 4.49.0（numpy 1.26.4 / pyyaml 6.0 / tqdm 4.65.0） |
| GPU / 内存 / 磁盘 | RTX 3050 Laptop **4096 MiB**（驱动 617.14）/ 17.0 GB / 97 GB 可用 |
| 模型 | Qwen2.5-0.5B-Instruct，fp16，权重 988,097,824 B（942.3 MB） |
| 峰值显存（约 200 token 输入 + 64 token 生成） | **1.04 GB** |
| 生成吞吐（batch=1） | **≈ 18 tok/s** |
| 生成吞吐（batch=8） | **≈ 139 tok/s**（近 8×，显存几乎不变） |
| 基线单题耗时（40 题探针） | **2.33 s/题**（总 93.3 s，平均输出 30.9 token） |

**模型规模边界**：0.5B fp16 是 4 GB 卡的稳妥上限。1.5B fp16 权重约 3.1 GB，剩余显存不足以容纳 KV cache/激活，batch>1 会 OOM；3B（约 6 GB）不可行，4-bit 需 bitsandbytes（Windows 支持不稳）。“模型规模对照”不在本课题范围，写进局限即可。

### 2.1 40 题探针（只用于验证链路，不是实验结论）

n=40（accountant 25 + art_studies 15）：准确率 **15.0%**、格式有效率 **42.5%**、截断率 5.0%、平均 2.33 s/题。

### 2.2 解析口径的敏感性（重要）

用同一批 40 条原始输出、只改解析规则为“取首个明确答案”（`答案：X` / 首行 `X.` / 独占一行 `X`），结果变为 **格式有效率 85%、准确率 32.5%**。差异全部来自解析器，不来自模型能力 —— 这是 §9 P3 的量化依据。

### 2.3 本机 200 题基线复跑（需用同版本环境核对）

```powershell
python scripts/run_eval.py --config configs/experiments/baseline.yaml `
  --model-path D:\models\Qwen2.5-0.5B-Instruct --offline `
  --run-dir outputs/_verify_baseline
```

| 指标 | 集群报告（8×4090D） | 本机复跑（仓库内子集） |
|---|---:|---:|
| 准确率 | 12.0%（24/200） | **16.5%（33/200）** |
| 答案格式有效率 | 34.5%（69/200） | **42.5%（85/200）** |
| 截断率 | 28.0%（56/200） | **11.0%（22/200）** |
| 平均单题耗时 | 1.82 s | 2.40 s（总 479 s，平均输出 45.2 token） |

两次运行的子集内容经核对是同一份（LF 哈希 `e3b946ce…`；Windows 上的 `92c3e860…` 只是 CRLF 变体，逐题内容相同）。因此三项指标差异不能用“换题”解释，更可能来自环境：本机 `transformers 4.49` / `torch 2.2.1`，集群 `transformers 5.17` / `torch 2.14`；贪心解码在数值分叉下会得到不同输出。**下一步应是同版本环境下重跑基线并逐题对比 `raw_output`**，而不是重建子集。详见 §9 P1。

---

## 3. 固定实验要素（冻结，不得按结果修改）

| 要素 | 取值 | 出处 |
|---|---|---|
| Baseline 模型 | `Qwen/Qwen2.5-0.5B-Instruct` | `configs/base.yaml` |
| 评测集 | C-Eval `val`，200 题，8 科 × 25 题 | `data/subset.jsonl` |
| 抽样 | 每科独立 RNG，种子 `42:{subject}:{split}`，按科随机不放回 | `data/subset_manifest.json` |
| 学科 | college_economics / accountant / college_programming / electrical_engineer / art_studies / teacher_qualification / environmental_impact_assessment_engineer / civil_servant | `configs/subset.yaml` |
| 少样本 | `data/fewshot_examples.jsonl`，24 条 dev，每科 3 条，**不在评测子集内** | `configs/experiments/exp2_fewshot.yaml` |
| 运行精度 | `torch_dtype: auto` → CUDA fp16 / CPU fp32 | `model_runner.py` |
| 解码 | 基线 greedy，`max_new_tokens=128`；投票实验 T=0.7、top_p=1.0 | `configs/experiments/*.yaml` |
| 提示 | 官方风格零样本；system=「你是一个严谨的中文考试答题助手。」 | `prompts.py` |
| 评分 | 生成答案 + 固定规则抽取唯一选项，无法确定计错误 | `parsing.py`（规则见 §10） |
| 答案分布 | A 49 / B 52 / C 53 / D 46（无位置偏置） | 子集统计 |

**为什么必须 8 个学科**：C-Eval `val` 每科只有 19–24 题（实测：high_school_physics 19、computer_network 19、clinical_medicine 22、law 24、modern_chinese_history 23），选 5 科最多约 100 题，达不到「≥200 题」。8 科 × 25 题是满足「≥200 题 / ≥5 科 / 每科 ≥20 题」的最小可行规模之一。

---

## 4. 目录结构

```text
ceval-small-llm/
├── ceval_eval/                 # 公共库
│   ├── data.py                 # jsonl 读写、SHA256、路径解析
│   ├── prompts.py              # baseline / strict / cot / fewshot / selfcheck 模板
│   ├── parsing.py              # 答案抽取 + 多数投票（规则见 §10）
│   ├── model_runner.py         # HFModelRunner / MockRunner；fp16、chat template
│   ├── evaluator.py            # 逐题循环、single / self_consistency / self_check
│   ├── metrics.py              # 总体/分科/分类别指标与 markdown 汇总
│   └── subjects.py             # 52 个学科的中文名与类别映射
├── configs/
│   ├── base.yaml               # 模型与默认生成配置
│   ├── subset.yaml             # 子集抽样配置（种子 42，8 科 × 25）
│   ├── experiments/            # baseline(+1p5b) + 4 项改进
│   └── ablations/              # 采样次数 1 / 3 / 5
├── data/                       # 冻结数据：subset、fewshot、manifest、env_report
├── scripts/                    # 抽样、校验、评测、合并、对比、清单
├── tests/                      # 14 个单元测试
├── docs/                       # 实验协议、记录表、错误案例、复现记录、汇报大纲
├── outputs/                    # 运行结果（已 gitignore）
└── README.md
```

---

## 5. 环境安装

依赖（`requirements.txt`）：`transformers>=4.43,<5`、`safetensors>=0.4`、`sentencepiece>=0.1.99`、`pyyaml>=6.0`、`tqdm>=4.66`、`numpy>=1.24`、`huggingface-hub>=0.24`。PyTorch 不锁定版本，按显卡/CUDA 自行安装。

```bash
# Linux / 集群（CUDA 12.x 示例）
python -m venv .venv && source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cu121
pip install -r requirements.txt && pip install -e .
```

```powershell
# Windows / 本机
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install torch --index-url https://download.pytorch.org/whl/cu121   # 无显卡用 CPU 版
pip install -r requirements.txt
pip install -e .
```

验证并记录环境：

```bash
python -c "import torch;print(torch.__version__, torch.cuda.is_available(), torch.cuda.device_count())"
python scripts/env_report.py > data/env_report.json
```

---

## 6. 模型获取与校验

**网络实测（2026-12-01，本机）**

| 通道 | 实测 | 结论 |
|---|---|---|
| `huggingface.co` 直连 | xet CDN 反复 `Read timed out` | ❌ 不可用 |
| `hf-mirror.com` | ≈ 0.26 MB/s（942 MB 约 60 min） | ⚠️ 能下但慢 |
| `modelscope.cn` | **≈ 3.4 MB/s（942 MB 约 5 min）** | ✅ 推荐 |

```powershell
$dst = "D:\models\Qwen2.5-0.5B-Instruct"
New-Item -ItemType Directory -Force -Path $dst | Out-Null
curl.exe -L --retry 3 -o "$dst\model.safetensors" `
  "https://modelscope.cn/models/Qwen/Qwen2.5-0.5B-Instruct/resolve/master/model.safetensors"
# 另外 5 个小文件：config.json、tokenizer.json、tokenizer_config.json、merges.txt、vocab.json
```

已核验的权重校验值（与 `data/model_manifest.json` 一致）：

```text
model.safetensors  bytes = 988097824
model.safetensors  SHA256 = fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe
```

重新生成本组模型清单（提交材料需要）：

```bash
python scripts/model_manifest.py --model-dir <模型目录> --output data/model_manifest.json
```

> 本机这份模型目录没有 `generation_config.json`，不影响加载：所有生成参数都由 YAML 显式给出，不依赖模型自带默认值。`*.safetensors` 已在 `.gitignore` 中排除，仓库只提交清单与校验值。

---

## 7. 冒烟测试（不加载模型，秒级）

```bash
python scripts/check_subset.py          # 目前会因 §9 P1 报错，见该节
python -m pytest -q                     # 期望 14 passed
python scripts/run_eval.py --config configs/experiments/baseline.yaml --mock --limit 8 --run-dir outputs/smoke_baseline --overwrite
python scripts/merge_shards.py --run-dir outputs/smoke_baseline
```

`--mock` 只验证数据→提示→解析→日志→汇总链路，**不能当作实验结果**。

---

## 8. 运行实验

### 8.1 集群多卡（已完成实验所用的方式）

```bash
HF_HUB_OFFLINE=1 EXTRA_ARGS="--model-path models/Qwen2.5-0.5B-Instruct --offline" \
  bash scripts/run_parallel.sh configs/experiments/baseline.yaml 8 outputs/exp00_baseline

bash scripts/run_parallel.sh configs/experiments/exp1_strict_prompt.yaml 4 outputs/exp01_strict_prompt
bash scripts/run_parallel.sh configs/experiments/exp2_fewshot.yaml        4 outputs/exp02_fewshot3
bash scripts/run_parallel.sh configs/experiments/exp3_selfcheck.yaml      4 outputs/exp03_selfcheck
bash scripts/run_parallel.sh configs/experiments/exp4_vote3.yaml          4 outputs/exp04_vote3
bash scripts/run_parallel.sh configs/ablations/vote1.yaml                 4 outputs/abl_vote1
bash scripts/run_parallel.sh configs/ablations/vote5.yaml                 4 outputs/abl_vote5

python scripts/collect_results.py        # outputs/comparison.{csv,md}
```

`run_parallel.sh` 每卡一个进程、按 `sample_id` 分片、各自写 `per_question.shard-XXX.jsonl`，结束时自动合并。调度器模板见 `scripts/slurm_*.sbatch`、`scripts/pbs_example.pbs`、`docs/cluster_runbook.md`。

### 8.2 本机单卡 / CPU（PowerShell）

```powershell
python scripts/run_eval.py `
  --config configs/experiments/baseline.yaml `
  --model-path D:\models\Qwen2.5-0.5B-Instruct --offline `
  --run-dir outputs/exp00_baseline

python scripts/merge_shards.py --run-dir outputs/exp00_baseline
```

**单进程跑完也必须执行 `merge_shards.py`**：否则只有 `per_question.shard-000.jsonl` 和 `summary.shard-000.json`，`collect_results.py` 找不到 `summary.json`。

### 8.3 估算耗时（本机 RTX 3050，2.33 s/题外推，未实跑）

| 实验 | 估算 |
|---|---|
| 基线 200 题 | ≈ 8–17 min（取决于该子集的实际输出长度，实测截断率 28% 的配置更慢） |
| exp01 strict（32 token） | ≈ 4 min |
| exp02 fewshot3 | ≈ 12 min |
| exp03 selfcheck（2 次调用） | ≈ 17 min |
| exp04 vote3（3 次采样，单次 batch 内并行） | ≈ 15 min |
| 全矩阵串行 | ≈ 1.5 h |
| 同上改用 batch=8 | ≈ 15 min（方向 E 的现成素材） |
| 纯 CPU | 约为 GPU 的 1/10~1/20，仅够跑基线 |

### 8.4 汇总与对比

```bash
python scripts/collect_results.py

python scripts/compare_runs.py \
  --baseline outputs/exp00_baseline \
  --candidate outputs/exp01_strict_prompt
# 输出 outputs/exp01_strict_prompt/comparison_vs_baseline.md（改对/改错逐题清单）
```

---

## 9. 已知问题与风险（接手必读）

### P1（已澄清）子集一致性：是 Windows 行尾差异，不是换题

- 事实：git 中 `data/subset.jsonl` 的 blob（LF）哈希为 `e3b946ce…`，与 `data/subset_manifest.json` 的 `sha256` 一致；`92c3e860…` 是把同一内容转成 CRLF 后的哈希（`fewshot` 同理：`d3acb023…` ↔ `f30496ed…`）。因此**题目内容相同**，不存在“仓库子集不是评测子集”。
- 之前 `check_subset.py` 报错的原因：Windows 检出/编辑器把 JSONL 存成 CRLF，而 manifest 记录的是 LF 文件的哈希。
- 修复：`ceval_eval.data.file_sha256` 现在在哈希前把 `\r\n` 归一化为 `\n`，`check_subset.py` 在 LF/CRLF 下都能通过；`.gitattributes` 仍强制 `*.jsonl` 用 LF。
- 仍未解释的是 §2.3 的 12% vs 16.5%：那是**环境差异**（`transformers` 4.49 vs 5.17、torch/GPU 不同）导致贪心解码分叉，不是子集不同。验证方法：在同一 `transformers` 版本下重跑基线，并逐题比较 `raw_output`；若逐题一致，则结果可复现，差异只是他机数值。
- 结论：**无需重建子集、无需重跑全部实验**；只需补一次同版本基线的逐题对比，并在报告中注明环境。

### P2（影响结论）exp01 是双变量实验

`configs/experiments/exp1_strict_prompt.yaml` 同时改 `prompt.template: baseline → strict` **和** `generation.max_new_tokens: 128 → 32`。

- 后果：12% → 35% 的 23 pp 提升里，至少混入了“输出更短 → 截断率 28% → 0% → 可解析率上升”的贡献，不能全部归因于提示措辞。
- 建议：在报告中把 exp01 明确写成“格式 + 长度”复合改动，并补一组只改模板（保留 128）或只改长度（baseline 模板 + 32）的对照；否则“严格提示收益最大”这一结论不成立。

### P3（影响基线口径）解析规则系统性地压低基线

`parsing.py` 只取**最后一个非空行**。0.5B 的常见输出是“第一行给答案、后面跟解析”，末行是解析文本 → 判为格式无效。已用 `scripts/rescore_sensitivity.py` 对全部 8 个 run 的 `raw_output` 做双口径重评分（不重跑模型），结果在 `outputs/sensitivity_mcnemar.md`：

| 实验 | 冻结准确率 | 冻结格式有效 | 备选准确率 | 备选格式有效 |
|---|---:|---:|---:|---:|
| exp00 baseline | 12.0% | 34.5% | **35.5%** | 82.5% |
| exp01 strict | 35.0% | 100% | 35.0% | 100% |
| exp02 fewshot3 | 11.0% | 29.0% | **37.0%** | 87.5% |
| exp03 selfcheck | 16.0% | 42.5% | 31.5% | 78.0% |
| exp04 vote3 | 21.0% | 55.0% | 30.0% | 78.0% |
| abl_vote1 | 9.5% | 25.0% | 28.5% | 73.5% |
| abl_vote5 | 31.5% | 72.0% | 31.5% | 75.5% |

- 备选规则（全文取首个明确答案）下，baseline ≈ strict（35.5% vs 35.0%），fewshot 甚至略高（37.0%）。**因此“严格提示收益最大”主要是冻结解析器造成的口径差异，不是模型知识差异。** 必须双口径报告，不能只报冻结口径。
- 冻结规则已在跑基线前固定、8 个实验共用，建议**保留为官方口径**，把备选口径作为敏感性分析；若确要换规则，须对全部实验统一重算并说明原因，不能只调某个方案。

**McNemar 配对检验（冻结口径，改进 vs baseline）**：exp01 strict（χ²=28.1, p<0.001）、exp04/abl_vote3（χ²=6.9, p=0.009）、abl_vote5（χ²=25.3, p<0.001）显著；exp02 fewshot（p=0.87）、exp03 selfcheck（p=0.26）、abl_vote1（p=0.44）不显著。注意：这是“解析口径下”的显著性，严格提示的收益仍需与“同长度/同格式”对照区分（见 P2）。

### P4（影响结论）截断率与采样次数强相关

`abl_vote1/3/5` 截断率 40% → 55% → 66.5%，准确率 9.5% → 21% → 31.5%。投票提升部分来自“更多采样里至少有一条可解析/未被截断”，而非知识改善。报告需同时呈现调用次数、耗时、输出 token 与截断率，并对“同等预算的简单对照”做说明（课题 Q7 明确要求）。

### P5（合规）正式结果来自 8×RTX 4090 D 集群

课题要求“必须在小组成员自有电脑上完成核心推理与评测，不依赖付费云端 API 或学校 GPU 服务器”。当前 8 个正式实验是在 8 卡集群上跑的。建议：至少把基线与 1 项改进在本机（4 GB 显卡）完整复跑并作为“本地可行性”证据，汇报中说明集群仅用于缩短时间；否则存在被扣分风险。本 README 的 §2、§8.2 已给出完整本地路径。

### P6（工程）Windows 下 `run_parallel.sh` 不可用

脚本是 bash + 多卡逻辑（`CUDA_VISIBLE_DEVICES` 分片），Windows 需 Git Bash，且单卡无收益。单卡请串行执行 §8.2。

### P7 其他

- `latency_sec` 包含 prompt 构造时间（微秒级），报告中应写明计时范围；集群日志里的 `total_time_sec` 是各分片逐题耗时之和，不等于墙钟时间。
- `run_eval.py` 逐题 `generate`（batch=1），吞吐仅 18 tok/s；改成 batch 推理可到 139 tok/s，属于“方向 E”的合法素材，但必须同机、同题、同计时范围对照，并同时报告准确率。
- `docs/` 下协议与模板需要与最终报告对齐；`CONTRIBUTIONS.md` 的 commit hash 列待填。
- `outputs/` 已被 gitignore，逐题记录在集群用 `scripts/publish_results.py` 归档到 `results/` 并推送（见 `docs/cluster_runbook.md` §11）。

---

## 10. 评分规则（当前冻结版本）

`ceval_eval/parsing.py` 的 `parse_answer`：

1. 只取最后一个非空行；
2. 匹配“答案：X”“最终答案是 X”“所以选 X”或单独一行 `X`；
3. 找不到唯一选项 → 格式无效，计为错误；
4. 不在整段推理中搜索字母，避免把中间提到的选项误当最终答案。

该规则在跑基线前冻结，8 个实验共用同一解析器与同一份 `subset.jsonl`。其已知偏差见 §9 P3。

---

## 11. 结果文件与字段

```text
outputs/<run>/
├── per_question.shard-000.jsonl   # 逐题明细（分片）
├── per_question.jsonl             # 合并后逐题明细
├── summary.json / summary.md      # 总览 + 分科 + 分类别
├── summary.shard-000.json
└── run_meta.json                  # 配置、模型、git commit、包版本
```

逐题字段：`sample_id, subject, subject_cn, category, source_id, split, question, options, prompt, system, raw_output(s), extracted, reference, correct, format_valid, truncated, latency_sec, num_calls, output_tokens, error, shard_index, num_shards`。

汇总指标：`n, correct, accuracy, format_valid_rate, truncation_rate, errors, total_latency_sec, avg_latency_sec, num_calls, avg_calls_per_question, output_tokens, avg_output_tokens`，另有 `per_subject`、`per_category`、`error_types`。

---

## 12. 统计与结论口径

- 200 题整体准确率标准误约 **±3.3 pp**；**单科 25 题约 ±10 pp**，分科只能做趋势描述。
- 因此 1–2 pp 的差异在噪声内。判断改进是否成立：用逐题记录做**配对检验**（McNemar，`per_question.jsonl` 可直接算改对/改错），或跑 2–3 个 seed 报均值与波动（`base.yaml` 的 `seed` 会 `+ shard_index`）。
- 同时报告准确率、格式有效率、截断率、调用次数、总耗时、输出 token，回答“收益是否值得开销”。
- 结论限定在「本组自选 200 题子集」，不得表述为完整 C-Eval 成绩；预训练污染风险只需讨论，不必自行检测。
- 负结果不扣分；没有受控对照、评分规则不一致、无法复现会实质扣分。

---

## 13. 提交物对照（课题第七节）

| 要求 | 位置 / 状态 |
|---|---|
| 完整代码 + 依赖版本 | 仓库 + `requirements.txt` + `run_meta.json` |
| README（模型/数据/硬件/基线/改进/评分命令） | 本文件 §5–§8 |
| 来源标注（模型/数据/代码 + 本组修改部分） | §15 |
| 子集清单 + 抽样脚本 + 种子 + 校验值 + 提示模板 + 生成配置 | `data/subset.jsonl`、`scripts/make_subset.py`、`data/subset_manifest.json`（已核对 `e3b946ce…`）、`data/model_manifest.json`、`prompts.py`、`configs/*.yaml` |
| 实验记录表 | `docs/experiment_log.csv`（8 个冻结实验 + 36 条扩展记录；未归档字段标 `n/a`） |
| 逐题记录 | 集群执行 `python scripts/publish_results.py --commit --push` 归档到 `results/`（**待集群执行**，当前不在仓库） |
| 结果分析（≥5 个错误案例、改对变错、负结果、局限、消融、分工） | `docs/final_report.md`（§1.1 选型/环境/时间预算、§1.2 成员假设、§2.3 消融、§2.4 错误案例、§10 分工与复现）；原文见 `docs/error_cases.md` |
| 分工与交叉复现 | `CONTRIBUTIONS.md`（commit 已回填）、`docs/cross_reproduction.md`（同机通过；跨人待执行） |
| 10 分钟汇报 | `docs/presentation_outline.md`（提纲；PPT 待做） |

---

## 14. 排错

| 现象 | 处理 |
|---|---|
| `Subset SHA256 does not match manifest` | §9 P1，哈希与文件不一致 |
| `OSError: … xet-bridge-us … Read timed out` | HF 直连不可用，走 §6 的 ModelScope；或 `HF_ENDPOINT=https://hf-mirror.com` + `HF_HUB_DISABLE_XET=1` |
| `OSError: Error no file named … model.safetensors` | 权重没下完（应为 988,097,824 B） |
| `CUDA out of memory` | 0.5B 峰值仅 1.04 GB，正常不触发；换大模型需降 `max_new_tokens` 并保持 batch=1 |
| `Sliding Window Attention … sdpa` 警告 | Qwen2.5 + fp16 + sdpa 的已知提示，可忽略 |
| 首条推理 8 s | CUDA 上下文/算子初始化，之后稳定在约 18 tok/s |
| `No summary.json files found` | 忘了对单进程 run 执行 `merge_shards.py` |
| `Existing run uses a different subset hash` | 复用 run 目录但子集变了；换目录或 `--overwrite` |
| 大量 `extracted = None` | §9 P3 的解析口径问题，先确认是不是“答案在第一行 + 后接解析”的输出形态 |

---

## 15. 来源、许可与学术规范

- C-Eval 官方项目：<https://github.com/SJTU-LIT/ceval>；数据集：<https://huggingface.co/datasets/ceval/ceval-exam>（CC BY-NC-SA 4.0），固定 revision `617524a00b307ff6f9933702f724131fe12ca7ce`。
- Qwen2.5-0.5B-Instruct：<https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct>，使用条件以官方模型卡为准。
- 评测框架为自写（`ceval_eval/`），采用生成式作答，没有使用 C-Eval 官方 `evaluate.py` 的选项似然打分；协议差异已在 §3、§10 说明。
- 每个正式实验在 `run_meta.json` 记录 `git commit`；数据、评分规则、提示模板在跑基线前冻结。

### 本组修改与自研部分

- 评测框架全部自写：`ceval_eval/`（数据读取、提示构造、答案解析、推理封装、指标汇总），未改动 C-Eval 官方仓库的题目与答案。
- 固定评测子集 `data/subset.jsonl`（200 题，种子 42，8 科 × 25）与扩展全 val `data/eval_extended.jsonl`（333 题）由官方 `val` 导出，脚本 `scripts/make_subset.py`、`scripts/build_extended_eval.py`。
- 4 项成员改进与采样次数消融的配置：`configs/experiments/exp1–4.yaml`、`configs/ablations/vote1|3|5.yaml`。
- 扩展方法（超出课程必交）：多专家 LoRA 与文理双模型（`scripts/train_expert.py`、`scripts/run_train_experts.sh`、`scripts/run_group_experts.sh`）、合成数据（`scripts/synth_data.py`、`scripts/filter_synthetic.py`、`scripts/balance_options.py`）、RAG（`scripts/rag_eval.py`、`scripts/build_rag_kb.py`）、CoT/STaR（`scripts/star_generate.py`、`scripts/run_star.sh`）、logit 打分与置信度回退（`ceval_eval/parsing_v2.py`、`scripts/rescore_v2.py`、`method.name: logit`）。
- 本组训练得到的权重（LoRA 专家、全参微调、文理双模型合并导出）为本组衍生模型，位于 `outputs/`（被 gitignore，未随仓库提交）；上游 Qwen 权重未修改。
- 上游来源与许可：见上方条目与 `docs/final_report.md` §1。

- **AI 编程辅助说明**：脚手架、文档与实验脚本在 AI 辅助下完成；使用者必须能解释数据读取、提示构造、解析规则、指标计算与实验设计，并在报告中如实说明辅助范围。

---

## 16. 接手者的最短路径

1. 读 §1.2 待办、§9（P1 已澄清为行尾差异、P2/P3 影响结论）。
2. 核对 P1：子集内容已确认一致（LF/CRLF 行尾差异），`check_subset.py` 已做换行归一化；用同版本 `transformers` 重跑一次基线并逐题对比 `raw_output`，确认 12% vs 16.5% 来自环境而非题目。
3. 装环境（§5）、按 §6 拿模型并核对 SHA256、跑 §7 冒烟。
4. 跑 §8.2 的本机基线，确认与所用子集对应的报告数字一致（逐题 `extracted` 相同即通过）。
5. 写报告时按 §9 P2/P3/P4 改写“严格提示收益最大”“投票单调提升”两条结论的口径，并补 McNemar 配对检验（§12）。
6. 按 §13 补齐材料：在集群执行 `scripts/publish_results.py --commit --push` 归档逐题记录到 `results/`（当前最大缺口）、10 分钟 PPT；分工表 commit、错误案例、消融与局限已回填。
