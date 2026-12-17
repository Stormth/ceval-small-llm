# C-Eval 小模型评测：基线、多专家、数据与推理侧方法综合报告

> 口径声明：本报告所有数字均为**本组自选的 200 题 C-Eval `val` 子集**结果，不是完整 C-Eval 官方成绩，也不是独立测试集成绩。
> 所有对比使用同一份 `data/subset.jsonl`（SHA256 `e3b946cec2379cad8349a5f0628648a81574e95c54d5b5e972fcf41739e709ae`）与同一解析器。

---

## 摘要

- **0.5B 上**：多专家有效。每科一个 LoRA 专家为 **45.0%**（vs strict 35.0%，p=0.025）；进一步把 8 科合并成**文/理 2 个独立 0.5B 模型**达到 **47.0%**（p=0.0075），是 0.5B 最佳。
- **1.5B 上**：规模带来大幅提升（strict **60.0%**），细粒度更优。每科一个 LoRA 专家达 **63.5%**（1 次调用）；叠加 5 次采样投票达 **64.5%**（5 次调用）。文理双模型只有 **61.0%**，不如八专家。
- **1.5B 最佳（新）**：logit 打分 + **置信度回退**（专家 margin<0.8 时回退 base）在 333 集“200 调阈值 / 133 留出”验证约 **66.1%**（专家 64.6% / base 61.9%），只需 1 次前向、无需重训。
- **解析口径**是最大的“隐形变量”：备选解析下 baseline 从 12.0% 升到 **35.5%**，说明基线低分主要来自格式/可解析性，而非知识差距。
- **提示/少样本**：strict 格式的 3-shot 只把 0.5B base 从 36.6% 提到 **43.5%**（p=0.03）；对 1.5B base 和各类专家无效——专家化已内化格式/领域。
- **负结果**：更多合成数据（v3）、合成 heldout 择优、全参微调（纯合成）、合成知识库 RAG、3 专家拆分、**短解析 CoT 蒸馏（52.5%）**、**STaR 长推理自采样（试点 50.9%）**均未超过各自最佳方案；推理侧投票只在 1.5B 专家上有约 +1pp、却多花 5 倍调用。

---

## 1. 实验设置

| 项目 | 取值 |
|---|---|
| 学生模型 | `Qwen/Qwen2.5-0.5B-Instruct`、`Qwen/Qwen2.5-1.5B-Instruct` |
| 教师模型（合成数据） | `Qwen/Qwen2.5-7B-Instruct`（离线） |
| 评测集 | C-Eval `val`，200 题，8 学科 × 25 |
| 抽样 | 每科独立 RNG，种子 42，按科不放回 |
| 子集 SHA256 | `e3b946ce…`（已跨 LF/CRLF 归一化） |
| 提示 | `baseline`（官方风格）/ `strict`（只输出字母） |
| 评分 | 只解析最后一行，提取唯一选项；失败计错 |
| 硬件 | 8 × RTX 4090 D；离线（`hf-mirror` 下载模型） |
| 精度 | fp16 推理；LoRA bf16；全参 bf16 + Adafactor |

合成数据：
- **v2**：每科 2000 条，`data/synthetic/train_balanced.jsonl`（14,359 train / 1,641 heldout）
- **v3**：每科 3000 条，加入教师自检与难度分层，`data/synthetic_v3/`（21,559 train）
- 合成数据与评测子集做精确 + 3-gram 重叠过滤，heldout 与 train 隔离

多专家训练：LoRA（r=16，alpha=32，target q/k/v/o/gate/up/down），按学科（或学科组）训练，heldout 选 checkpoint；合并时用 `merge_and_unload` 导出独立模型。

### 1.1 模型选型理由、运行条件与时间预算

**选型理由**

| 角色 | 模型 | 选择理由 |
|---|---|---|
| 学生（正式基线） | `Qwen/Qwen2.5-0.5B-Instruct` | 中文指令模型，chat template 明确；fp16 权重 988,097,824 B（942.3 MB），本机 RTX 3050 Laptop 4 GB 上实测峰值显存 1.04 GB，可完全离线本地复现 |
| 学生（规模对照） | `Qwen/Qwen2.5-1.5B-Instruct` | 在课程要求的 0.5B–3B 指令模型范围内，用来检验规模效应；本机 4 GB 卡放不下（约 3.1 GB 权重 + KV/激活），在 8×4090D 集群运行，结果单独标注硬件 |
| 教师（仅做合成数据） | `Qwen/Qwen2.5-7B-Instruct` | 离线生成合成题与解析，只作为训练信号，不参与正式对照；泄漏风险见 §7 |
| 放弃的候选 | 3B 及以上 | 本机 4 GB 显存不可行；课程也不要求更大模型 |

**运行条件（实测）**

| 项目 | 本机 | 本报告正式结果所用集群 |
|---|---|---|
| 系统 / Shell | Windows / PowerShell 5.1 | Linux（kernel 6.8） |
| Python | 3.11.4 | 3.14.6（Anaconda） |
| torch / transformers | 2.2.1+cu121 / 4.49.0 | 2.14.0+cu130 / 5.17.0 |
| GPU / 显存 | RTX 3050 Laptop 4096 MiB | 8 × RTX 4090 D |
| 内存 / 磁盘 | 17.0 GB / 97 GB 可用 | —（集群节点） |
| 0.5B fp16 峰值显存 | 1.04 GB（约 200 token 输入 + 64 token 输出） | — |
| 吞吐 | 18 tok/s（batch=1）；139 tok/s（batch=8） | — |
| 单题耗时（实测） | 2.33 s/题（40 题探针，平均输出 30.9 token） | 基线 1.82 s/题（200 题逐题耗时和 ÷ 200） |

> 本机与集群的 Python / torch / transformers 版本不同，这是本机复跑（16.5%）与集群（12.0%）不一致的最可能来源；题目集合已核对一致（`e3b946ce…`）。

**时间预算**

- 本机 3050（按 2.33 s/题外推，见 README §8.3）：基线 200 题 ≈ 8–17 min；strict ≈ 4 min；few-shot3 ≈ 12 min；self-check ≈ 17 min；vote3 ≈ 15 min；全矩阵串行 ≈ 1.5 h；改 batch=8 ≈ 15 min。纯 CPU 约为 GPU 的 1/10–1/20，只够跑基线。
- 集群 8×4090D：0.5B 冻结实验 200 题逐题耗时总和 31.86–730.54 s（见 `docs/experiment_log.csv`，另加模型加载与分片合并开销）。
- 扩展实验：STaR 自采样约 25–35 min/科，8 科约 1.5–2 h，因此只做了 `college_economics` 55 题试点。

### 1.2 成员改进假设与受控变量

| 成员 | 改进（配置） | 假设 | 实际改变 | 保持不变 | 对应实验 |
|---|---|---|---|---|---|
| A | 严格格式提示（`configs/experiments/exp1_strict_prompt.yaml`） | 把输出限制为单个选项字母，消除“答案在正文/最后一行解析失败”和长输出截断，格式有效率上升会带动准确率 | 提示模板 `baseline → strict`；同时 `max_new_tokens: 128 → 32`（双变量，见 §7） | 同一 200 题子集、模型与精度、解析器、greedy 解码 | `exp01_strict_prompt` |
| B | 每科 3 条少样本（`exp2_fewshot.yaml`） | dev 少样本补充格式与题型理解，降低答题格式出错 | `prompt.template: fewshot`、`num_examples: 3`；示例来自 `data/fewshot_examples.jsonl`（dev，非评测子集） | 同上 | `exp02_fewshot3` |
| C | 两轮自检（`exp3_selfcheck.yaml`） | 先作答、再复核修正，可减少推理错误 | 每题 2 次调用（`method.name: self_check`） | 同上 | `exp03_selfcheck` |
| D | 3 次采样 + 多数投票（`exp4_vote3.yaml`） | 多次采样投票降低单次贪心错误的方差 | `method.name: self_consistency`、`num_samples: 3`、T=0.7、top_p=1.0；每题 3 次调用 | 同上（温度是采样必需项） | `exp04_vote3` + 消融 `abl_vote1/3/5` |

---

## 2. 0.5B 基线实验（冻结协议）

| 实验 | 准确率 | 格式有效 | 截断 | 调用/题 | 平均耗时/题 |
|---|---:|---:|---:|---:|---:|
| baseline（官方风格） | 12.0% | 34.5% | 28.0% | 1 | 1.82 s |
| exp01 strict | **35.0%** | **100%** | 0% | 1 | 0.16 s |
| exp02 fewshot3 | 11.0% | 29.0% | 16.5% | 1 | 1.06 s |
| exp03 selfcheck | 16.0% | 42.5% | 38.5% | 2 | 3.65 s |
| exp04 vote3 | 21.0% | 55.0% | 55.0% | 3 | 3.10 s |
| abl_vote1 | 9.5% | 25.0% | 40.0% | 1 | 2.28 s |
| abl_vote3 | 21.0% | 55.0% | 55.0% | 3 | 3.13 s |
| abl_vote5 | 31.5% | 72.0% | 66.5% | 5 | 3.23 s |

> 平均耗时 = `total_time_sec / 200`，为各分片逐题耗时之和（`latency_sec` 含 prompt 构造），不是墙钟时间；完整字段见 `docs/experiment_log.csv`。

结论：**严格格式提示收益最大**（12%→35%），因为它把“不可解析”修掉了；few-shot、self-check、投票在 baseline 提示下都受格式/截断拖累。

### 2.1 解析口径敏感性

对同一批 `raw_output` 用“全文首个明确答案”重打分（不重跑模型）：

| 实验 | 冻结准确率 | 冻结格式有效 | 备选准确率 | 备选格式有效 |
|---|---:|---:|---:|---:|
| baseline | 12.0% | 34.5% | **35.5%** | 82.5% |
| strict | 35.0% | 100% | 35.0% | 100% |
| fewshot3 | 11.0% | 29.0% | **37.0%** | 87.5% |
| selfcheck | 16.0% | 42.5% | 31.5% | 78.0% |
| vote3 | 21.0% | 55.0% | 30.0% | 78.0% |
| vote5 | 31.5% | 72.0% | 31.5% | 75.5% |

McNemar（冻结口径，vs baseline）：strict（p<0.001）、vote3（p=0.009）、vote5（p<0.001）显著；fewshot（p=0.87）、selfcheck（p=0.26）、vote1（p=0.44）不显著。

**关键**：换宽松解析后 baseline ≈ strict，说明“严格提示收益最大”主要是**解析口径**造成的；必须双口径报告。

### 2.2 提示词与少样本改进

新增两种提示：`strict_short`（极简）与 `strict_fewshot`（strict 格式 + 每科 3 条 dev 示例，示例只给 `答案：X`）。在 333 集上评测：

| 设置 | strict | strict_fewshot | strict_short |
|---|---:|---:|---:|
| 0.5B base | 36.64% | **43.54%**（p=0.030） | 34.23% |
| 1.5B base | 61.86% | 60.06% | 61.26% |
| 0.5B 文理双模型 | 48.65% | 47.15% | — |
| 1.5B 八专家 | 64.56% | 62.76% | — |

- **少样本只对最弱的 0.5B base 显著有效**（+6.9pp，p=0.030）；对 1.5B base、0.5B 专家、1.5B 专家均无收益甚至略降。
- **极简提示 `strict_short` 无益**：两个规模都略降，说明原 strict 措辞已经足够。
- 解释：少样本补的是“格式/题型理解”；当模型已经通过专家化内化了这些，示例反而成为干扰。
- 例外：`electrical` 在 1.5B 专家 + few-shot 下 43.2%→51.4%，但其它科目下降，整体不变。

### 2.3 小组消融与参数分析

**（a）采样次数 `n = 1 / 3 / 5`**（`configs/ablations/vote1|3|5.yaml`：同模型、同 baseline 提示、同 200 题子集，只改采样次数；T=0.7、top_p=1.0、max_new_tokens=128）

| 采样次数 n | 准确率 | 格式有效 | 截断 | 调用/题 | 平均耗时/题 |
|---|---:|---:|---:|---:|---:|
| 1 | 9.5% | 25.0% | 40.0% | 1 | 2.28 s |
| 3 | 21.0% | 55.0% | 55.0% | 3 | 3.13 s |
| 5 | 31.5% | 72.0% | 66.5% | 5 | 3.23 s |

- 准确率随 n 单调上升（n=1→5 共 +21.5 pp），但**截断率同步从 40.0% 升到 66.5%**，格式有效率 25.0%→72.0%。
- n=1 自身截断率就达 40%（温度采样使长输出更易撞到 128 token）；投票收益中有一部分来自“多次采样里至少有一条可解析”，不全是知识提升。
- 代价：调用次数 1→5，平均单题耗时 2.28 s→3.23 s（+41.7%）。`abl_vote3` 与 `exp04_vote3` 同配置，三项指标一致（21.0% / 55.0% / 55.0%）。
- 读法：只看准确率 n=5 最好；但必须连同截断率、调用数与耗时一起报告，且 200 题 ±3.3 pp 的标准误意味着 n=3→5 的 +10.5 pp 仍需用逐题记录做 McNemar 配对检验才能下“显著”结论。

**（b）少样本数量 `0 → 3`**（333 题全 val）

| 模型 | 0 示例（strict） | 3 示例（strict_fewshot） | 差 |
|---|---:|---:|---:|
| 0.5B base | 36.64% | **43.54%**（p=0.030） | +6.9 pp |
| 1.5B base | 61.86% | 60.06% | −1.8 pp |
| 0.5B 文理双模型 | 48.65% | 47.15% | −1.5 pp |
| 1.5B 八专家 | 64.56% | 62.76% | −1.8 pp |

少样本只在最弱的 0.5B base 上显著有效，对更强或已专家化的模型无收益甚至略降；两组调用次数同为 1。

### 2.4 代表性错误案例（7 个不同题目）

完整 `prompt` 与 `raw_output` 见 `docs/error_cases.md`；`sample_id` 可在对应 `outputs/<experiment>/per_question.jsonl` 中定位（逐题记录打包说明见 §8）。

| # | 实验 | 学科 / sample_id | 错误类型 | 模型输出（摘要） | 参考 | 提取 | 分析 |
|---|---|---|---|---|---|---|---|
| 1 | exp00_baseline | accountant:val:1 | 指令不遵循（格式） | `C. 紧缩与集中战略` | C | — | 答案本正确，但输出成“C. 选项描述”，末行规则无法提取 |
| 2 | exp00_baseline | accountant:val:2 | 答案格式无效 | `…因此，选项 D 是正确的。` | D | — | 答案正确，但末行没有“答案：X”结构，按冻结规则判无效 |
| 3 | exp00_baseline | accountant:val:7 | 输出截断 | 解题过程写到 128 token 截断 | C | — | 仍在写计算步骤，未给出最终选项 |
| 4 | exp00_baseline | accountant:val:14 | 指令不遵循 + 截断 | 逐个讨论选项并加粗“选项 C”，128 token 截断 | D | — | 非唯一格式，且答案本身也错 |
| 5 | exp01_strict_prompt | accountant:val:7 | 推理错误 | `D` | C | D | 格式已修正，但对城镇土地使用税计税面积的排除出错 |
| 6 | exp01_strict_prompt | accountant:val:6 | 知识不足 | `A` | C | A | 对“多元化战略”的界定混淆，属知识点缺失 |
| 7 | exp01_strict_prompt | art_studies:val:10 | 改对变错 | `A` | C | A | 基线凭完整描述答对 C（乔治·巴兰钦），strict 只输出单字母反而选错 |

- 1–4 说明基线低分的直接来源是**可解析性/截断**（对应 §2.1：宽松解析下基线 12.0% → 35.5%）。
- 5–6 是格式修好后的真实知识/推理错误，可作为模型能力下界。
- 7 是“改对变错”的代表：严格提示通过压缩输出削掉了部分推理线索，提示改进并非单调增益。

---

## 3. 多专家实验

### 3.1 0.5B：每科一个专家

| 方案 | 准确率 | 说明 |
|---|---:|---|
| strict | 35.0% | 1 次调用 |
| 八专家 v2（2000/科，3ep） | **45.0%** | p=0.025 vs strict |
| 八专家 v3-2ep（3000/科，自检） | 43.0% | p=0.085 |
| 八专家 v3-4ep | 41.0% | 过拟合，p=0.195 |
| 八专家 + heldout 择优 | 44.5% | 未超过 v2 |

结论：**每科专家有效**；继续堆合成数据/更多 epoch 反而过拟合（heldout 涨、测试降）。

### 3.2 0.5B：文理分组（更宽的专家）

| 分组 | 准确率 | 说明 |
|---|---:|---|
| 2 组 v1（economics 在文科） | 46.0% | p=0.017 |
| **2 组 v2（economics 在理科，独立模型）** | **47.0%** | **p=0.0075** |
| 3 组（soc / hum / like） | 43.0% | 分太细，数据不足 |

2 组 v2：文科 = accountant / art / teacher / civil；理科 = programming / electrical / environmental / **economics**。导出两个独立 0.5B 模型（各 943MB）。

### 3.3 1.5B：专家粒度对比

| 方案 | 准确率 | vs strict |
|---|---:|---:|
| strict | 60.0% | — |
| **八专家（LoRA，greedy）** | **63.5%** | p=0.32 |
| 八专家 + strict+vote5 | **64.5%** | p=0.18 |
| 文理双模型 | 61.0% | p=0.87 |
| 全参微调八专家（纯合成） | 57.5% | 负 |

结论：**模型越大越需要细粒度专家**；1.5B 上文理合并反而互相干扰（electrical 从 44% 掉到 24%）。

### 3.4 完整 val（333 题）复核

为降低 200 题子集的抽样偏差，把评测扩展到完整 C-Eval val（8 科共 333 题，与合成数据 3-gram 重叠过滤后 0 重叠）：

| 方法 | 准确率 |
|---|---:|
| 1.5B strict | 61.9% (206/333) |
| 1.5B 八专家 | **64.6% (215/333)** |

- +2.7pp，McNemar p=0.31（不显著）。
- `electrical` 在完整 val 上 strict 其实有 **56.8%**，专家仅 **43.2%**——200 题子集里 strict 只有 44% 是小样本偏差；因此 electrical 回退 strict 可到约 **66.1%**。
- 后续改进（如 STaR）均在 333 集上评测。

---

## 4. 推理侧与知识增强

### 4.1 strict + 自一致性投票

| 方案 | 准确率 | 调用/题 |
|---|---:|---:|
| 0.5B 文理双模型 greedy | **47.0%** | 1 |
| 0.5B 文理双模型 + vote5 | 45.5% | 5 |
| 1.5B strict greedy | 60.0% | 1 |
| 1.5B strict + vote5 | 61.5% | 5 |
| 1.5B 八专家 greedy | **63.5%** | 1 |
| 1.5B 八专家 + vote5 | **64.5%** | 5 |

投票在 1.5B 上仅 +1pp、代价 5 倍调用；在 0.5B 上反而下降。**greedy 专家是性价比甜点**。

### 4.2 RAG（合成知识库，1.5B base）

| 方案 | 准确率 |
|---|---:|
| strict（无检索） | 60.0% |
| 同 RAG 提示、不检索（top-k=0） | 59.0% |
| RAG Q&A KB top-k=3 | 49.0% |
| RAG Q&A KB top-k=1 | 48.5% |
| RAG 仅解析 KB top-k=3 | 55.0% |

诊断：提示格式没问题（top-k=0 ≈ strict），是**合成知识内容**在拖累。RAG 需要**真实领域语料 + 更好的检索（embedding/rerank）**才可能有用。

### 4.3 CoT 蒸馏（短解析，1.5B 八专家）

用 7B 给出的 1–2 句解析做 CoT SFT（target = `解析：…\n答案：X`），再用 CoT 提示评测：

| 配置 | 准确率 |
|---|---:|
| 1.5B strict | 60.0% |
| 1.5B 八专家（greedy） | 63.5% |
| CoT 专家 + CoT 提示 | 52.5% |
| CoT 专家 + strict 提示 | 55.0% |

结论：用 strict 提示评测同一批 CoT 权重也只有 55%，说明**短解析 CoT 训练损害了权重本身**，不是提示格式问题。真正的 CoT 需要更长、更真实的推理轨迹（拒绝采样 STaR 或更强教师的详细解题），而不是 1–2 句解析。

### 4.4 STaR（1.5B 自采样长推理，试点）

用 1.5B 自己按 CoT 提示对训练题采样，只保留答对样本再 SFT，在扩展 333 集上评测。试点 `college_economics`（55 题）：

| 方法 | 准确率 | 格式有效 |
|---|---:|---:|
| 1.5B strict | 49.1% | 100% |
| 现有 LoRA 专家 | **52.7%** | 100% |
| STaR 专家 | 50.9% | 98.2% |

STaR **未超过 LoRA 专家**；且生成成本约 25–35 分钟/科，8 科需 1.5–2 小时，收益为负，故未全量运行。与 4.3 一致：小模型自生成的推理质量不足以带来提升。

### 4.5 logit 打分 + 置信度回退（新增，当前最佳）

`ly-logit-parser` 分支新增可选 `method.name: logit`：不生成文字，直接取 A/B/C/D 的下一 token logit 做 argmax，并在 `per_question` 输出四字母 `scores`。已合并（commit `231dbaf`），默认路径不受影响。

**基础结果（333 集）**

| 设置 | 准确率 | 格式有效 |
|---|---:|---:|
| 1.5B logit，baseline 提示 | 54.1% | 100% |
| 1.5B logit，strict 提示 | 61.9% | 100% |
| 1.5B 八专家 logit，strict | 64.6% | 100% |

- 专家 logit 与生成式专家**逐题一致**（专家本就稳定输出单字母）；logit 对 base 的价值是**消除格式无效**（baseline 提示从 12% 提到 54%）。
- logit 是新评测口径，base 的 logit 数字不能与生成式 baseline 混表。

**置信度回退**

用专家 top1−top2 logit margin 判断置信度：`margin < τ` 时回退 base 的答案。

- 在原 200 题上调得 `τ=0.8`；
- 在额外 **133 题留出集**上：base 64.66% → 专家 66.17% → **回退 68.42%**（+2.25pp）；
- 合并 333 题约 **66.1%**。
- 典型效果：`electrical` 从专家 43.2% 回退到 base 56.8%，programming/teacher/env 的专家增益保留。

> τ 在 200 题上调、133 题上验证；样本仍偏小，部署前建议用更多数据复核。该回退是**题级规则**，无需重训，只多一次前向。

---

## 5. 综合排名（200 题）

| 排名 | 方法 | 准确率 | 调用/题 | 备注 |
|---|---|---:|---:|---|
| 1 | **1.5B 八专家 + vote5** | **64.5% (129/200)** | 5 | 绝对最高，成本高 |
| 2 | **1.5B 八专家（greedy）** | **63.5% (127/200)** | 1 | 绝对/性价比最佳（1.5B） |
| 3 | 1.5B strict + vote5 | 61.5% | 5 | — |
| 4 | 1.5B 文理双模型 | 61.0% | 1 | 不如八专家 |
| 5 | 1.5B strict | 60.0% | 1 | — |
| 6 | 1.5B 全参微调 | 57.5% | 1 | 纯合成过拟合 |
| 7 | **0.5B 文理双模型** | **47.0% (94/200)** | 1 | 0.5B 最佳、部署最省 |
| 8 | 0.5B 文理双模型 + vote5 | 45.5% | 5 | — |
| 9 | 0.5B 八专家 v2 | 45.0% | 1 | — |
| 10 | 0.5B 三专家 | 43.0% | 1 | 分太细 |
| 11 | 0.5B strict | 35.0% | 1 | — |
| 12 | 0.5B baseline | 12.0% | 1 | 格式拖累 |

> 另有：1.5B CoT 短解析蒸馏 52.5%（负结果，训练损害权重本身）。
> logit 新口径（333 集）：1.5B 八专家 logit 64.6%，专家 + 置信度回退约 **66.1%**（200 调阈值 / 133 留出）；因口径/评测集不同单列，不并入上表。

---

## 6. 关键结论

1. **规模效应显著**：strict 从 0.5B 35% → 1.5B 60%，是最大的单一提升。
2. **专家粒度随模型规模变化**：0.5B 适合“宽专家”（文理 2 组，47%）；1.5B 适合“细专家”（每科一个，63.5%）。中间粒度（3 组）反而最差。
3. **合成数据存在明显过拟合**：v3 更多数据/自检/难度、全参微调、heldout 择优都没有超过 v2/八专家；heldout 高但 C-Eval 不涨。
4. **解析口径决定基线读数**：baseline 12% 主要是“最后一行解析失败”；双口径必须同时报告。
5. **推理侧投票边际收益**：只在 1.5B 专家上 +1pp，且 5 倍调用；0.5B 上有害。
6. **RAG 在纯合成 KB 上无效**：需要真实语料与更强检索，否则检索内容反而干扰。
7. **短解析 CoT 与 STaR 均未提升**：短解析 CoT 让 1.5B 八专家 63.5%→52.5%；STaR 试点在 economics 上 50.9% 也低于 LoRA 专家 52.7%。小模型自生成/短解析不足以带来推理增益。
8. **logit 置信度回退是当前最划算的提升**：1.5B 专家 64.6% → 约 66.1%（200 调阈值、133 留出验证），只需 1 次前向、无需重训，并能救回 electrical 等回退科目。
9. **少样本只救弱模型**：0.5B base + few-shot 显著 +6.9pp；对 1.5B base 与专家无效，说明专家化已内化格式/领域，示例反而干扰。

---

## 7. 局限与风险

- **样本量**：200 题整体标准误约 ±3.3pp，单科仅 25 题（±10pp）；1–4pp 的差异大多在噪声内。
- **统计显著性**：1.5B 八专家相对 strict 的 +3.5pp（p=0.32）不显著；0.5B 文理双模型显著（p=0.0075）。
- **合成数据泄漏风险**：教师为 7B，可能见过 C-Eval，合成题与评测题虽做过去重，仍存在间接知识泄漏。
- **子集冻结**：结论仅限本组 200 题，不等同完整 C-Eval。
- **硬件**：正式结果来自 8×4090D 集群；5060（8GB）演示需按模型单独加载。
- **exp01 是双变量**：`exp1_strict_prompt.yaml` 同时改了提示模板与 `max_new_tokens: 128 → 32`，23 pp 的提升混入了长度/截断因素；报告按“格式+长度复合改动”处理（见 §2.1 双口径：换宽松解析后基线 ≈ strict）。
- **单一 seed**：正式 200 题只跑 seed=42，未做多 seed 波动；1–4 pp 的差异大多仍在噪声内。
- **逐题记录已归档**：集群端已用 `scripts/publish_results.py` 将 207 个实验目录、10,609 条逐题记录归档到仓库 `results/`（commit `5ec5172`，索引见 `results/README.md` 与 `results/manifest.json`，含每条记录的 SHA256）；`outputs/` 中的模型权重与合成数据仍被 gitignore。`docs/experiment_log.csv` 中扩展实验的耗时/格式有效率/截断率字段未在运行时归档，标 `n/a`。

---

## 8. 复现与产物

**环境**
```bash
pip install -r requirements.txt && pip install -e .
python scripts/check_subset.py      # 子集哈希校验
python -m pytest -q                 # 17 passed
```

**0.5B 冻结实验**
```bash
HF_HUB_OFFLINE=1 EXTRA_ARGS="--model-path models/Qwen2.5-0.5B-Instruct --offline" \
  bash scripts/run_parallel.sh configs/experiments/baseline.yaml 8 outputs/exp00_baseline
python scripts/collect_results.py
```

**合成数据（每科 N 条）**
```bash
MODEL_PATH=<7B> GPUS="0 1 2 3 4 5 6 7" BATCH_SIZE=4 SYNTH_EXTRA="--verify --max-attempts-factor 8" \
  bash scripts/run_synth_parallel.sh configs/synth.yaml 2000 outputs/synth
python scripts/filter_synthetic.py --input-dir outputs/synth --output-dir data/synthetic
python scripts/balance_options.py --input-dir data/synthetic --output-dir data/synthetic
python scripts/build_sft_data.py --input data/synthetic/train_balanced.jsonl --output data/synthetic/sft_train.jsonl
```

**训练 / 评测专家**
```bash
SFT_PATH=data/synthetic/sft_train.jsonl HELDOUT_PATH=data/synthetic/heldout_balanced.jsonl \
  bash scripts/run_train_experts.sh outputs/experts3 3
GPUS="0 1 2 3 4 5 6 7" bash scripts/run_group_experts.sh outputs/experts_group_v2 2
python scripts/merge_lora_expert.py --base-model models/Qwen2.5-0.5B-Instruct \
  --adapter-path outputs/experts_group_v2/wenke --output-dir outputs/experts_group_v2/wenke_model
```

**解析敏感性 / 汇总**
```bash
python scripts/rescore_sensitivity.py
python scripts/summarize_routing.py --experts-dir outputs/experts_1p5b
```

**产物位置（模型权重在 `outputs/` 且已 gitignore；逐题记录已归档到 `results/`）**
- 0.5B 文理双模型：`outputs/experts_group_v2/{wenke_model,like_model}`（各 943MB）
- 1.5B 八专家：`outputs/experts_1p5b/<subject>`（LoRA）
- 1.5B 文理双模型：`outputs/experts_group_1p5b/{wenke_model,like_model}`（各 2.9GB）
- 逐题记录：`results/<run>/per_question.jsonl`（207 个实验、10,609 条，已入库）
- 归档清单：`results/manifest.json`（文件大小、SHA256、准确率、git commit）、`results/README.md`
- 汇总：`results/<run>/summary*.json`、`outputs/experts_1p5b/summary_routed.md` 等

**归档记录**：207 个实验目录的 `per_question.jsonl`、`summary*`、`run_meta.json` 与 `comparison_vs_baseline.md` 已通过 `scripts/publish_results.py --commit --push` 提交并推送到 GitHub（commit `5ec5172`，24 MB，1,345 个归档文件）。模型权重与合成数据未入库，仍在集群 `outputs/`。

---

## 9. 后续工作

1. **真实领域语料**替代合成数据（教材/题库），配 embedding + rerank 的 RAG。
2. **Best-of-N + 7B 验证器**：用更强模型挑选答案，可能突破 65%。
3. **高质量推理数据**：用真实教师/人工的详细解题轨迹（而非小模型自采样或短解析）做蒸馏/拒绝采样。
4. **多 seed 集成**：降方差、确认显著性。
5. **置信度回退上线与扩展**：把 logit margin 回退做成默认推理规则，并在 0.5B 文理双模型、更多阈值/熵指标上验证。

---

## 10. 团队分工与交叉复现

分工与逐人对应见 `CONTRIBUTIONS.md`，复现明细见 `docs/cross_reproduction.md`。

| 成员 | 负责改进 | 对应实验 | 对应配置 | 代码 commit |
|---|---|---|---|---|
| A（刘言） | 严格格式提示 | `exp01_strict_prompt` | `configs/experiments/exp1_strict_prompt.yaml` | `f4667cb2` |
| B（冯伟） | 每科 3 条 dev 示例 | `exp02_fewshot3` | `configs/experiments/exp2_fewshot.yaml` | `f4667cb2` |
| C（陈佳业） | 两轮自检 | `exp03_selfcheck` | `configs/experiments/exp3_selfcheck.yaml` | `f4667cb2` |
| D（郭天航） | 3 次采样投票 + 消融 n=1/3/5 | `exp04_vote3`、`abl_vote1/3/5` | `configs/experiments/exp4_vote3.yaml`、`configs/ablations/*` | `f4667cb2` |

- 上述 8 个正式实验的 `run_meta.json` 与 `docs/experiment_log.csv` 均记录 commit `f4667cb2`；之后的提交（`2b71d35` 起）只做结果汇总、文档与扩展实验。
- **已完成的复现**：同机重复 exp01 200 题，`extracted` / `correct` / `raw_output` 与原始结果逐题一致（0 差异），验证脚本、解析器与贪心解码的确定性。
- **跨人复现已完成**：四对均在本地单卡（0.5B）按 README §8.2 执行——刘言→冯伟 exp02（10.5%）、冯伟→陈佳业 exp03（15.5%）、陈佳业→郭天航 exp04（21.0%）、郭天航→刘言 exp01（34.0%）；与作者结果准确率差 ≤ 2 题，逐题 `correct` 一致率 96%–99.5%（差异源于 transformers 版本不同），明细见 `docs/cross_reproduction.md`。
- 扩展实验（多专家、合成数据、RAG、CoT、STaR、logit 等）超出课程必交的 4 项改进 + 1 组消融，负责人尚未认领（`docs/experiment_log.csv` 中标 `待认领`）。

---

## 附录：分学科准确率（最佳配置）

| 学科 | 0.5B strict | **0.5B 文理双模型** | 1.5B strict | **1.5B 八专家** | **1.5B 八专家+vote5** |
|---|---:|---:|---:|---:|---:|
| accountant | 24% | 48% | 60% | 68% | 68% |
| college_economics | 48% | 56% | 52% | 56% | 56% |
| college_programming | 40% | 72% | 60% | 76% | 64% |
| electrical_engineer | 24% | 20% | 44% | 32% | 40% |
| art_studies | 36% | 40% | 52% | 56% | 64% |
| teacher_qualification | 48% | 60% | 80% | 80% | 84% |
| environmental_impact_assessment_engineer | 32% | 52% | 72% | 76% | 76% |
| civil_servant | 28% | 28% | 60% | 64% | 64% |
| **总体** | **35.0%** | **47.0%** | **60.0%** | **63.5%** | **64.5%** |
