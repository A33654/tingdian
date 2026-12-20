# Gold 评测集人工标注指南

文件：`data/eval/gold_questions.json`

当前 30 条金标题已全部人工复核为 `approved`，其中 8 条带复核备注。以后新增条目从 `pending_review` 开始，完成人工核对后再改为 `approved`。

每条需要确认的字段：

1. `expected_answer`：正确答案索引，必须是 `0–3` 的整数。
2. `expected_dimension`：错因/能力维度，允许值：
   - `main_idea` 主旨理解
   - `detail` 细节捕捉
   - `inference` 推断判断
   - `number` 数字信息
   - `scene_vocab` 场景词汇
   - `phonetic` 语音辨识
3. `expected_traps`：该题主要干扰项类型数组，例如：
   - 原词陷阱、原词干扰、因果倒置、范围扩大、答非所问、无中生有、正反表达、时间偷换、数字偷换。
4. 如需说明，可写入 `annotator_notes`。
5. `expected_selected`：用于诊断评测的错选索引，必须是 `0–3` 且不能等于 `expected_answer`。
6. `expected_primary_code`：该错选对应的主要错因 code，必须是以下 9 个之一：
   - `exact_word_trap` 原词干扰
   - `option_trap` 逻辑/范围/因果/行动等审题陷阱
   - `synonym_miss` 同义替换未识别
   - `number_confusion` 时间/频率/数量混淆
   - `main_idea_miss` 主旨遗漏
   - `scene_vocab_miss` 场景词汇未反应
   - `information_miss` 信息遗漏
   - `phonetic_linking` 连读弱读
   - `phonetic_stream` 语速与信息流

错因判定顺序：先看语音学习信号是否成立；再看主旨、数字；若材料标有“原词陷阱”且错选复用核心实词，优先 `exact_word_trap`；`traps` 为空时仍要检查原词复用；接着看正确选项是否同义改写；若材料 `traps` 非空且前面未命中则归 `option_trap`；只有 `traps` 为空、正确选项基本照搬原句且错选与原文无关时才归 `information_miss`。

复核顺序：

```powershell
python scripts/gold_status.py --limit 30
```

编辑 `gold_questions.json` 修改错误字段后，将对应条目的 `annotation_status` 改为 `approved`，或使用：

```powershell
python scripts/gold_status.py --approve gold-001 gold-002
```

注意：`--approve` 只改变审核状态，不会自动修改答案、维度或陷阱；请先人工核对内容。

## 维度判断的统一标准（重要）

评测中发现金标内部存在不一致：同样问"打算/建议做什么"的题，有的标 `detail`、有的标 `inference`。为保证金标自洽，统一按以下规则：

- **问将来要做什么**（plan to / suggest / recommend / will ... do / next year）→ `inference`（行动推断）。
  即使答案是原文照搬，题型考的是对说话人意图的推断，仍归推断。
- **问具体事实且答案照搬原文**（who / what / where / why + 原句直接给出）→ `detail`（细节捕捉）。
- **问主旨/目的**（mainly / main purpose）→ `main_idea`。
- **答案依赖数字**（时间/频率/数量/价格）→ `number`。

曾用 `scripts/unify_dimension.py` 将 gold-006/016/020/021/022/029 从 `detail` 统一为 `inference`，与 gold-001 保持同一标准。若新增题目，请按上述规则标注。

运行评测前建议至少完成 10 条，再逐步补齐 30 条：

```powershell
$env:TINGDIAN_ALLOW_EXTERNAL_AI="1"
$env:TINGDIAN_LLM_PROVIDER="deepseek"
python scripts/eval_prompt.py --limit 10 --gate
```
