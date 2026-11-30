# 错误案例记录

来源：0.5B-Instruct 正式运行（`outputs/exp00_baseline`、`outputs/exp01_strict_prompt`、`outputs/abl_vote5`）。
每题完整 `prompt` 与 `raw_output` 保存在对应 `outputs/<experiment>/per_question.jsonl`，下表的 `sample_id` 可直接定位。

| # | 实验 | 学科 | sample_id | 错误类型 | 模型最终输出 | 提取答案 | 参考答案 | 简要分析 |
|---|---|---|---|---|---|---|---|---|
| 1 | exp00_baseline | accountant | accountant:val:1 | 指令不遵循（格式） | `C. 紧缩与集中战略` | — | C | 答案其实正确，但输出成“C. 选项描述”，末行解析规则无法提取，判为错误 |
| 2 | exp00_baseline | accountant | accountant:val:2 | 答案格式无效 | `根据我国《印花税暂行条例》的规定，合同的当事人是印花税的纳税人。因此，选项 D 是正确的。` | — | D | 答案正确，但末行没有“答案：X”结构，按冻结规则判无效 |
| 3 | exp00_baseline | accountant | accountant:val:7 | 输出截断 | `首先，我们需要计算……- 厂区托儿所占地`（128 token 截断） | — | C | 达到 `max_new_tokens=128` 仍在写解题过程，未给出最终选项 |
| 4 | exp00_baseline | accountant | accountant:val:14 | 指令不遵循 + 截断 | `根据增值税现行政策规定……因此，正确答案是 **选项 C`（128 token 截断） | — | D | 逐个讨论选项并加粗“选项 C”，既非唯一格式，答案也错 |
| 5 | exp01_strict_prompt | accountant | accountant:val:7 | 推理错误 | `D` | D | C | 格式已被严格提示修正，但对城镇土地使用税的计税面积排除错误，算出错误选项 |
| 6 | exp01_strict_prompt | accountant | accountant:val:6 | 知识不足 | `A` | A | C | 对“多元化战略”的界定混淆，属于知识点缺失 |
| 7 | exp01_strict_prompt | art_studies | art_studies:val:10 | 改对变错 | `A` | A | C | 基线凭完整描述答对 C（乔治·巴兰钦），strict 仅输出单字母后反而选错 |

## 正面案例（格式修复）

- `accountant:val:2`：基线输出“选项 D 是正确的”被判无效；exp01 strict 只输出 `D`，格式有效且判对。说明严格提示主要修复的是**可解析性**，而非新增知识。

## 完整原始输出（附录）

### 1. exp00_baseline / accountant:val:1 / ref=C / extracted=None

```text
C. 紧缩与集中战略
```

### 2. exp00_baseline / accountant:val:2 / ref=D / extracted=None

```text
根据我国《印花税暂行条例》的规定，合同的当事人是印花税的纳税人。因此，选项 D 是正确的。
```

### 3. exp00_baseline / accountant:val:7 / ref=C / extracted=None / truncated=True (128 tokens)

```text
首先，我们需要计算该企业在2016年的土地面积和相应的土地使用税金额。

- 厂区内托儿所占地0.1万平方米，无偿提供给公安局使用，不计入土地面积。
- 厂区内绿化用地0.4万平方米，这部分土地属于厂区内的公共绿地，不需要缴纳土地使用税。
- 购买一块土地使用权（非耕地）用于厂房扩建，占地面积为2.4万平方米，需要缴纳土地使用税。

根据城镇土地使用税的规定，每平方米年税额为10元，因此：

- 厂区托儿所占地
```

### 4. exp00_baseline / accountant:val:14 / ref=D / extracted=None / truncated=True (128 tokens)

```text
根据增值税现行政策规定，下列业务属于在境内销售服务或不动产的是：

**选项 C：** 境外单位向境内单位销售在境外的不动产。

- **选项 A：** 境外单位为境内单位提供境外矿山勘探服务，不属于在境内销售服务或不动产。
- **选项 B：** 境外单位向境内单位出租境外的厂房，不属于在境内销售服务或不动产。
- **选项 D：** 境外单位在境内向境内单位提供运输服务，不属于在境内销售服务或不动产。

因此，正确答案是 **选项 C
```

### 5. exp01_strict_prompt / accountant:val:7 / ref=C / extracted=D

```text
D
```

### 6. exp01_strict_prompt / accountant:val:6 / ref=C / extracted=A

```text
A
```

### 7. exp01_strict_prompt / art_studies:val:10 / ref=C / extracted=A

```text
A
```

## 结论

- 基线的大部分“错误”来自**格式与截断**，不是知识错误；严格格式提示把格式有效率从 34.5% 提到 100%，准确率 12%→35%。
- 在格式问题解决后，剩余错误才是真正的**知识与推理**错误，应作为模型能力的真实下界。
- 投票实验里截断率仍高达 55%–66.5%，说明多数投票的收益部分被截断样本抵消，报告需单独说明投票对无效样本的处理方式。
