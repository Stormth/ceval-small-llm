# 新增功能交接说明：logit 打分 + parsing_v2

致 ceval-small-llm 作者：

这个包只新增两个**可选**功能，不改变现有默认行为：

1. `method.name: logit`：不生成文字，直接在 A/B/C/D 的下一 token logit 上取 argmax
2. `parsing_v2`：更宽松的答案抽取器，用于对已有 `per_question` 重新打分

现有 `baseline / strict / fewshot / selfcheck / vote` 全部保持原样。

---

## 1. 包里有什么

| 文件 | 类型 | 作用 |
|---|---|---|
| `logit.patch` | 补丁 | 修改 `model_runner.py`、`evaluator.py`，共 53 行 |
| `ceval_eval/parsing_v2.py` | 新增 | 宽松解析器 |
| `scripts/rescore_v2.py` | 新增 | 对已有输出重打分，支持 `--run-dir` |
| `configs/experiments/logit_baseline.yaml` | 新增 | baseline 提示 + logit |
| `configs/experiments/logit_strict.yaml` | 新增 | strict 提示 + logit |

没有新增依赖。

---

## 2. 如何应用

在仓库根目录：

```bash
git apply logit.patch
```

如果上游已有改动导致冲突：

```bash
git apply --3way logit.patch
```

或者直接对照 `logit.patch` 手工合并。补丁基于 `e0a41db`。

新增文件按压缩包里的路径放好即可：

```text
ceval_eval/parsing_v2.py
scripts/rescore_v2.py
configs/experiments/logit_baseline.yaml
configs/experiments/logit_strict.yaml
```

---

## 3. logit 怎么用

原理：取 chat template 后最后一个位置的 logits，只比较 `A/B/C/D` 的单 token id，取最大；不调用 `generate()`。

### 运行

```bash
python scripts/run_eval.py --config configs/experiments/logit_baseline.yaml --model-path models/Qwen2.5-0.5B-Instruct --offline --device cuda --run-dir outputs/logit_0p5b_baseline --overwrite

python scripts/run_eval.py --config configs/experiments/logit_strict.yaml --model-path models/Qwen2.5-0.5B-Instruct --offline --device cuda --run-dir outputs/logit_0p5b_strict --overwrite
```

1.5B 换 `--model-path` 和 `--run-dir` 即可。

### 输出字段

- `extracted`：A/B/C/D
- `format_valid`：恒为 true
- `truncated`：恒为 false
- `output_tokens`：0
- `num_calls`：1
- `raw_output`：写成 `答案：X`，兼容现有输出与脚本
- `per_question` 额外有 `scores`：四个字母的 logit
- `summary`、`per_subject`、`per_category` 正常生成

### 本机验证（RTX 5060，仅供参考）

| 模型 | 提示 | 准确率 | 格式有效 | 截断 | 秒/题 |
|---|---|---:|---:|---:|---:|
| 0.5B | baseline | 38.5% | 100% | 0% | 0.030 |
| 0.5B | strict | 34.0% | 100% | 0% | 0.031 |
| 1.5B | baseline | 52.5% | 100% | 0% | 0.040 |
| 1.5B | strict | 60.0% | 100% | 0% | 0.041 |

你的环境/版本不同，数字可能略有差异；重点是 `format_valid=100%`、`truncated=0`。

---

## 4. parsing_v2 怎么用

`ceval_eval/parsing_v2.py` 不接入 `run_eval.py`，只用于对已有 `per_question` 重新打分：

- 全文扫描，不再只看最后一行
- 优先级：明确“答案” → 故选/选择 → “选项 B（…）正确” → 单独字母 → 单条 `X. 内容` → 唯一选项文本
- 同级取最后一次出现

### 重打分

```bash
python scripts/rescore_v2.py --run-dir outputs/exp00_baseline --run-dir outputs/exp01_strict_prompt --output-dir outputs/rescore_v2
```

`--run-dir` 可以重复；目录里需要有 `per_question*.jsonl`，且包含：

- `raw_output` 或 `raw_outputs`
- `options`
- `reference`
- `extracted`、`correct`

输出：

- `outputs/rescore_v2/summary.md`
- `outputs/rescore_v2/summary.json`

不调用模型，几百到几千条通常 1–2 秒。

### 本机效果（同一批 raw_output，不重跑模型）

| 运行 | 旧有效 | v2 有效 | 旧准确率 | v2 准确率 |
|---|---:|---:|---:|---:|
| 0.5B baseline | 32.5% | 83.0% | 11.0% | 34.5% |
| 1.5B baseline | 29.0% | 80.0% | 17.0% | 45.5% |
| 1.5B fewshot3 | 30.0% | 95.0% | 18.0% | 59.0% |
| strict | 100% | 100% | 不变 | 不变 |

v2 会把“答案在正文里、但最后一行不标准”的题救回来；截断或完全没有字母的题仍然无法恢复。

---

## 5. 注意

- logit 是**新评测口径**，不能和生成式 baseline 直接混表；它强制在 A–D 里选一个。
- 提示词会影响 logit 结果：0.5B 是 baseline 提示更好，1.5B 是 strict 提示更好。
- `parsing_v2` 也是新口径；主流程默认仍是 `parsing.py`，两者结果不能混比。
- 补丁只改两个文件，默认路径不受影响；不传 `method.name: logit` 时行为完全不变。
- 如果之后代码有变动，以 `logit.patch` 为参考重新对齐。
