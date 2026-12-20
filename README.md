# 听点 TINGDIAN · 四六级听力精听助手

一个前后端一体的四六级精听系统。用户既可以选择系统提供的整套试卷或单项材料，也可以上传自己的音频、原文和题目。系统同时提供“专项自由练”和“考场模拟”两种模式。

## 两种练习模式

- **专项自由练**：六项训练能力无顺序锁、可直接进入，适合针对薄弱环节单练。
- **考场模拟**：按试卷 Section 和材料组顺序连续播放，只播一遍，不能暂停、倍速或回退；交卷后按真实 Section 权重计算约 249 分制成绩。

当前内置两套 25 题试卷：

- 四级 2025.12 全真结构演示卷（`source_type: mock`）：短篇新闻 3 篇 7 题、长对话 2 段 8 题、听力篇章 3 篇 10 题，共 8 个音频组。
- 六级 2022.12 第一套听力真题（`source_type: real`）：长对话 2 段 8 题、听力篇章 2 篇 7 题、讲话/讲座 3 篇 10 题，共 7 个音频组，使用用户提供的真题原声、带时间戳原文与原题重新结构化。

## 自由组合的六项训练能力

1. **盲听做题**：隐藏原文，按考试状态完成选择。
2. **定位卡点**：核对答案，把错题依据句或听不清的句子标成卡点。
3. **原文精听**：查看音标、重读音节、语音要点、对照读法和疑似连读弱读标注。
4. **循环跟读**：对选中句子做 `0.75×` 两遍 + `1.0×` 一遍的三层循环。
5. **遮原文复听**：隐藏原文，逐句验证自己是否真的听出来。
6. **复盘卡**：汇总当前进度、考点替换、生词和难句，导出 PNG。

顶部六个模块始终可以直接点击。每个模块内部仍有独立的进度反馈，但是否完成它、是否继续下一项，由用户根据自己的薄弱环节决定。

## 本地运行

服务核心使用 Python 标准库实现，可直接运行；启用 W3 的 faster-whisper 真对齐与语音证据功能时，再安装 `requirements.txt` 中的依赖：

```powershell
python -m pip install -r requirements.txt
python server.py
```

然后打开 <http://127.0.0.1:4173>。

演示题正确答案为 **C / A / A**。也可以在右上角“听力材料”中选择其他系统材料，或上传自己的材料。

## 前后端能力

后端由 `server.py` 与 `backend/` 提供：

| 接口 | 作用 |
|---|---|
| `GET /api/health` | 服务健康检查 |
| `GET /api/auth/status` | 查询访问口令保护状态和登录状态 |
| `POST /api/auth/login` | 校验访问口令并建立 HttpOnly 会话 |
| `POST /api/auth/logout` | 注销当前访问会话 |
| `GET /api/materials` | 获取系统材料和用户上传材料目录 |
| `GET /api/materials?exam=CET4&section=A` | 按考试类型与 Section 筛选材料 |
| `GET /api/materials/{id}` | 获取材料详情、句子、题目和生词 |
| `GET /api/papers` | 获取整套试卷目录 |
| `GET /api/papers/{id}` | 解析试卷 → Section → 材料组 → 题目区间 |
| `GET /api/materials/{id}/audio` | 流式返回上传音频，支持 HTTP Range 跳转 |
| `POST /api/materials` | 接收音频、原文、题目和时长，生成并持久化材料 |
| `DELETE /api/materials/{id}` | 删除用户上传材料 |
| `GET /api/recaps` | 读取复盘记录 |
| `POST /api/recaps` | 保存复盘记录 |
| `POST /api/events` | 记录答题、卡点、跟读、复听、生词和复习事件 |
| `GET /api/events` | 按材料或类型读取学习事件流 |
| `POST /api/diagnose` | 对错题生成结构化错因诊断和下一步建议 |
| `POST /api/diagnose/stuck` | 对手动标记的卡点句生成卡点诊断 |
| `GET /api/profile` | 聚合六维能力画像、趋势、推荐与到期错题卡 |
| `GET /api/evaluation` | 汇总用户对错因诊断的准确/不准确反馈，计算实测准确率 |
| `POST /api/review/cards/{id}/review` | 提交错题卡复习结果并更新艾宾浩斯间隔 |

本地数据保存在：

- `data/library/`：系统内置材料 JSON
- `data/papers/`：整套试卷结构与 Section 权重
- `data/uploads/`：用户上传的音频与材料 JSON
- `data/recaps.json`：训练复盘记录
- `data/events.jsonl`：答题、卡点、跟读、复听、诊断和复习事件流
- `data/review_cards.json`：艾宾浩斯错题复习队列

系统内置三套真实英文音频材料：

- 校园服务通知 · 校园对话（41 秒，6 句，3 题）
- Career Center Workshop · 校园对话（22 秒，4 句，3 题）
- Library Volunteer Program · 校园通知（24 秒，4 句，3 题）

## 前端功能

- 三栏精听工作台，六个模块无顺序锁、可独立进入
- 材料库：整套试卷/单项材料双标签、四级/六级/雅思筛选、我的上传
- 全真模考：连续音频、不可回退、全卷答题区、答题卡、倒计时和交卷
- 加权计分：四级 7.1 / 7.1 / 14.2 分题型权重与 Section 得分统计
- 题型与陷阱：主旨目的、细节、研究结论、行动推断、原词陷阱、因果倒置等
- 上传流程：mp3 / m4a / wav 音频、原文、可选题目与答案、材料名称
- 分句播放、单句循环、`0.60×–1.25×` 五档步进、A/B 打点、按住 `0.5×` 慢放
- 可点击波形、句级时间轴、自定义音频 Range 跳转
- 音标、重读音节、语音要点、“你以为 / 实际念的”双层对照
- 疑似连读弱读标注，支持“没听出来”反馈、关闭与恢复
- 程序化三遍跟读计数，慢听两遍后自动回到原速
- 遮原文复听进度，不再阻塞其他模块或复盘卡
- 本套生词本、原句上下文、时间点与一键重听
- 考点词、同义替换、信号词与依据句跳转
- 复盘卡 PNG 导出、后端历史记录与本地回退
- 390px 移动端自适应布局

## 上传材料内容生产线

上传成功后，后端会把材料加入异步处理队列；前端自动轮询状态，完成后直接更新当前页面，不打断用户当前步骤。原文与题目都是可选的：只上传音频时走“自动转录 → 分句与对齐 → 自动出题 → 证据质检”的完整内容供给分支；提供原文或题目时优先使用用户输入。

1. **自动转录与分句（音频单独上传分支）**
   - `transcript` 留空时，`save_upload()` 以 `upload_mode: "audio_only"` 保存占位句并异步进入 `transcribe_audio()`；默认由 faster-whisper `base.en` + VAD 识别英文，返回文本、句段与词时间戳。
   - 未安装 faster-whisper 且开启外部 AI 时回退 OpenAI 转写；没有可用 provider 或未识别到英文语音时，任务标记为 `failed` 并给出“补充原文或更换音频”的可操作提示，不会发布空材料。
   - 自动转录结果经标点切分为句，写入 `material.transcript`、`material.duration` 和真实 `sentences[]`；`processing.stages.transcription` 记录 `provider / model / sentence_count / word_count / text_chars / duration`。
2. **词级强制对齐**
   - `auto` 模式优先使用本地 `faster-whisper`（默认 `base.en`，CPU int8）获取真实词级时间；模型或音频解码不可用时再尝试 OpenAI `whisper-1`（需开启外部 AI），最后才回退本地句界估算。
   - 音频先由 PyAV 解码成 16k 单声道 float32，再送入 faster-whisper，兼容 PyAV 19，并将识别词与已知原文做编辑距离对齐；自动转录分支直接复用转写阶段返回的词时间戳与句段，不再重复调用一次 ASR。直接命中的词标为 `asr-aligned`，少量缺失词在真实锚点间插值并标为 `asr-interpolated`，不再统称 `estimated`。
   - 输出写入 `sentences[].words` 与顶层 `words[]`，并回填句级起止时间。
3. **音标、重读与语音要点**
   - 使用项目内 `vendor/cmudict-data` 的 CMU 发音词典，将 ARPAbet 转为 IPA、划分音节并标记主重音/次重音。
   - 结合规则连读标注生成 `ipa`、`syllables`、`stress`、`soundPoints` 和 `contrast`。
   - 未收录词使用规则音标回退，并在处理结果中报告覆盖率。
4. **自动出题与证据质检**
   - 未提供题目时，自动调用 `QuestionGenerator` 生成 3–5 道题；随后执行独立 `quality_check`，校验题干/四个唯一选项/答案索引/依据句/解析/同义替换与干扰项标签，并拒绝重复题干。
   - `processing.stages.question_generation` 记录生成 provider 与数量，`processing.stages.quality_check` 记录 `checked / valid_count / rejected_count / min_required / passed / issues / source(auto|manual)`。自动分支少于 3 道有效题时任务明确失败并提示补充原文，不把无效题目写入材料库。
5. **解题信息补全**
   - 启用外部 AI 时，将原文、题干、选项、答案和依据句交给 DeepSeek/OpenAI，生成同义替换、信号词、干扰项类型、选项分析和解释。
   - 未启用时使用本地规则补全，保证材料仍可正常练习。
6. **人工纠正**
   - 上传材料在第 3 步提供“编辑句界”，可修改句级起止时间；系统会同步重排本句的词级时间戳。
   - 也可以从处理状态卡重新加入处理队列。

### 题目留空时的自动出题

上传时只提供音频（原文、题目都留空），或提供原文但题目区留空，流水线都会自动调用 `backend/question_generator.py` 的 `QuestionGenerator.generate()` 生成 3–5 道题（默认 4 道，可用 `TINGDIAN_GENERATED_QUESTION_COUNT` 调整）：

- 启用外部 AI 时，使用 DeepSeek / OpenAI 的 `/chat/completions + json_object` 模式生成 `stem / options[4] / answer / evidence / type / explanation / replacements / signals / traps`。
- 未启用外部 AI 时，`_rule_generate()` 从依据句提取关键短语并挖空成题：正确选项是依据句原短语，干扰项优先取其他句子的短语，零外部模型也能生成答案与依据句天然一致的题目。
- 生成后强制执行证据校验：必须恰好 4 个非空选项、答案为 0–3、依据句序号合法；解析、替换短语和信号词会通过 `_content_words` 与依据句求交集，引用原文中不存在的信息时整题丢弃。
- 自动出题位于 `EnrichmentService.run()` 开头，生成后继续走现有规则/LLM 解题增强，再由 `QuestionGenerator.quality_check()` 做最终质检；`processing.stages.question_generation` 记录 `status / provider / count / requested / updated_at`。前端上传弹窗允许原文和题目都留空，处理中显示“音频转写 → 分句与对齐 → 自动出题 → 证据质检”，完成后显示转录 provider、对齐 provider、自动出题数量与质检结果。

真实音频实测：仅上传 `assets/demo-listening.wav`（不填原文与题目）时，在 CPU 上约 6.8 秒完成 13 句转录、98 词真对齐、4 道自动题生成，`quality_check` 4/4 通过。`scripts/test_audio_supply.py` 用可控假转写覆盖空音频、低质量题目、手动原文三条分支；Playwright 冒烟测试则实际上传该音频，验证页面从占位处理态更新到真实转录与题目。
- 每道自动生成的题都记录规范化 `generation_provider: "llm" | "rules"`，用于复盘和后续效果评估。外部 AI 调用失败时自动降级到规则出题，不会让上传流程中断。

#### 上下文工程与自动评测

- **Few-shot**：`QuestionGenerator` 自动从 `data/library/` 中选取 3 条 `enrichment_provider="curated"` 的人工精选仿真题，作为 system prompt 示例；缓存到实例，避免每次重复读取。
- **JSON Schema 约束**：LLM prompt 明确限制 `options` 恰好 4 项、`answer` 为 0–3、`evidence` 只能取 target 句索引，并要求返回与 schema 匹配的 JSON；返回后仍执行严格交集校验。
- **上下文裁剪**：按目标句均匀选点，只发送目标句及前后各一句，`target` 字段标记目标；例如 20 句真实六级长对话请求 4 题时，只发送 10 句上下文，减少 token 并约束证据范围。
- **结果缓存与去重**：内置材料由 `build_library.py` 离线加工一次并持久化结果；`PhoneticEngine` 有实例级 `_cache`，已有 `enrichment_provider` 的题目会在运行时跳过重复增强。

运行评测：

```powershell
$env:TINGDIAN_ALLOW_EXTERNAL_AI="1"
$env:TINGDIAN_LLM_PROVIDER="deepseek"
python scripts/evaluate_question_generator.py --limit 4 --count 4
```

当前报告保存在 `data/evaluations/question_generator_latest.json`：4 组材料共请求 16 题，DeepSeek 原始返回 16 题、严格校验通过 16 题、拒绝 0 题，通过率 100%，平均每组 4 题。该结果是小样本工程评测，不代表通用题型准确率；曾出现的非法返回会被 `_validate_question` 丢弃并由规则层兜底。

### 金标题 Benchmark 与 Prompt 门禁

- `data/eval/gold_questions.json`：30 条人工精选仿真题金标题。每项包含 `sentences / question / expected_answer / expected_dimension / expected_traps / annotation_status`，当前 30 条均已人工复核为 `approved`，其中 8 条带 `annotator_notes`。
- 人工标注指南：`data/eval/ANNOTATION_GUIDE.md`。使用 `python scripts/gold_status.py --limit 30` 查看待审条目；复核并修改字段后，用 `--approve gold-001 ...` 或直接修改状态为 `approved`。
- 干扰项标签统一为 6 类：原词陷阱、无中生有、因果倒置、范围扩大、数字偷换、行动错位。`scripts/normalize_traps.py` 默认预览旧→新映射，`--apply` 才写入；当前 gold、材料库和源清单均已归一。
- `scripts/eval_model.py`：同一批金标题分别运行 bare / few-shot prompt，统计有效率、答案一致率、维度一致率、Trap F1、平均延迟和 token/题。
- `scripts/eval_prompt.py`：bare vs few-shot 对比与基线门禁；指标低于绝对阈值或相对基线下降超过 5 个百分点时退出码为 1。
- `.github/workflows/eval-prompts.yml`：当出题 prompt、评测脚本或 gold 集变化时自动运行单元测试和 prompt gate；未配置 `DEEPSEEK_API_KEY` secret 时跳过外部模型步骤。

首版基线（`data/eval/baseline.json`，10 条样本、每版 2 个 batch）：

| 版本 | 有效率 | 答案一致率 | 维度一致率 | Trap F1 | 平均延迟 | Tokens/题 |
|---|---:|---:|---:|---:|---:|---:|
| bare | 0.0% | 100.0% | 100.0% | 5.0% | 5997 ms | 477.5 |
| few-shot | 100.0% | 100.0% | 100.0% | 11.7% | 6147 ms | 601.0 |

Few-shot 相比 bare 的有效率提升 100 个百分点，答案与维度一致率均保持 100%，Trap F1 从 5.0% 提升到 11.7%；代价是每题多约 124 tokens、单批平均延迟多约 150ms。该结果来自人工复核后的 10 条小样本。

分层边界：AI/LLM 负责离线内容生产（对齐、音标、出题、解题增强）和可选的运行时错因初选；运行时画像、推荐、复习调度与诊断回退由本地规则引擎完成。`TINGDIAN_ALLOW_EXTERNAL_AI`、`TINGDIAN_ASR_PROVIDER`、`TINGDIAN_LLM_PROVIDER` 与 `TINGDIAN_DIAGNOSIS_PROVIDER` 控制模型开关，模型失败自动降级，不阻塞主流程。

外部 AI 默认关闭。需要显式设置 `TINGDIAN_ALLOW_EXTERNAL_AI=1` 并配置 `OPENAI_API_KEY`、`DEEPSEEK_API_KEY` 才会发送音频或题目到对应服务；关闭时完全使用本地词典与规则。

### 离线批量构建内置材料

`library_sources/` 保存原创仿真材料的音频路径、原文、题目、词汇和句子时间；`scripts/build_library.py` 复用上传材料相同的 `AlignmentService → PhoneticEngine → EnrichmentService` 流水线，把结果写入 `data/library/`：

```powershell
python scripts/build_library.py --source-dir library_sources --output-dir data/library
```

也可以用 `--only campus-sustainability` 只重建某一份材料。`library_sources/` 目前包含 21 份源清单：6 套新增原创仿真材料、四级仿真套卷的 8 个材料组、2022.12 六级第一套真题的 7 个材料组。套卷材料组重建时会保留原有 `paper_id / year / month / set`、题号、分值和已有解题信息。

当前新增 6 套原创仿真材料：

- 四级：Campus Garden Project、Remote Work Wellbeing、Museum Night Tours
- 六级：Deep-Sea Microplastics、Language Learning and Memory
- 雅思场景：Library Membership

原创仿真材料音频位于 `assets/library/originals/`，真题音频按 AAC 采样表无损拆分到 `assets/library/real/cet6-2022-12-set1/`。两类内容走同一套词级时间、CMU 音标、重读、连读和解题增强流水线。

内置材料通过 `source_type` 明确区分来源：仿真材料写 `source_type: "mock"`、`tag: "系统原创"`、`content_origin: "original"`，前端显示“仿真练习”；真实真题写 `source_type: "real"`、`tag: "真题收录"`、`content_origin: "real_exam"`，前端显示“真题收录”。系统不会把仿真材料标成真题。

### 多学习者隔离与事件保留

- 前端首次打开会在 `localStorage` 生成匿名 `learnerId`，并写入同源 Cookie。事件、错题卡、复盘和上传材料都带 `userId / owner_id` 并由后端按该标识过滤。它用于匿名数据隔离，不等同于登录鉴权；正式公开部署仍应接入账号体系。
- 通过 URL 参数 `?learner=learner-demo` 可以固定本次演示使用的 learnerId。执行 `python scripts/seed_demo_learning.py --force` 会**清空所有 learner 的 events / review_cards / recaps**并生成一套干净的演示数据；若已有数据且未传 `--force`，脚本会拒绝执行。随后打开 `http://127.0.0.1:4173/?learner=learner-demo` 即可展示完整演示状态。
- `events.jsonl` 达到 `TINGDIAN_EVENT_MAX_LINES`（默认 5000 条）后会自动轮转，压缩归档到 `data/event_archive/`，保留最近 `TINGDIAN_EVENT_MAX_ARCHIVES` 个归档。
- 能力画像默认只读取最近 `TINGDIAN_PROFILE_WINDOW_DAYS`（默认 90 天）的事件，避免长期运行后单次画像计算无限增长。
- 如果材料正在处理中再次点击“重新处理”，任务不会把状态覆盖成无法恢复的 `queued`；系统会记录延迟重跑，待当前任务结束后自动再执行一次。

### 事件轮转策略

`events.jsonl` 采用**写时轮转**：追加前检查当前活动文件条数，达到 `TINGDIAN_EVENT_MAX_LINES` 时先把旧文件 gzip 压缩到 `data/event_archive/`，再创建新的空活动文件。能力画像、诊断和评估会合并读取当前活动文件与 `TINGDIAN_PROFILE_WINDOW_DAYS` 时间窗口内尚未过期的归档事件，因此轮转本身不会导致历史画像数据突然减少；窗口之外的归档仍保留供审计与离线分析。

### 访问口令门禁

默认 `TINGDIAN_AUTH_MODE=open` 方便本地开发。公开测试部署可设置：

```dotenv
TINGDIAN_AUTH_MODE=token
TINGDIAN_ACCESS_TOKEN=一串足够长的随机口令
```

开启后除 `/api/health` 和认证接口外的所有业务 API 都需要有效会话；前端会显示访问口令输入页，通过后写入 HttpOnly + SameSite Cookie。会话保存在进程内存中，服务重启后需要重新输入口令。这是单实例共享口令门禁，不是完整的多用户账号系统；正式公开产品仍应接入注册、登录、角色和找回密码流程。

### 诊断效果度量

错因诊断卡片提供“准确 / 不准确 / 不确定”反馈按钮。用户提交后记录为 `diagnosis_feedback` 事件；`GET /api/evaluation` 和画像面板按维度统计有效反馈并计算实测准确率。只统计“准确”和“不准确”的判定，“不确定”不计入分母；没有反馈时显示“待实测”，不会估算虚假准确率。

指标口径需要明确：这是**用户主动反馈形成的自选择样本**，不是随机抽样准确率。只有愿意点击反馈的诊断才进入样本，可能高估或低估真实效果；它可以作为产品迭代的代理指标，对外汇报时应同时说明样本来源和反馈人数。若要做严格效果评估，需要随机抽取诊断样本并进行人工标注或用户盲评。

### 模块 W1 · 诊断器 AI 化（9 类错因、证据校验、缓存与回退）

`backend/diagnosis_ai.py` 接入 `LearningService.diagnose_bundle()` 与 `POST /api/diagnose`。模型只负责从 9 个固定错因 code 中选择主要错因并写理由，其余字段全部由服务端生成：

| code | 默认维度 | 含义 |
| --- | --- | --- |
| `exact_word_trap` | 推断/原题维度 | 错选复用依据句核心原词，但对象、行动或逻辑错误 |
| `option_trap` | 推断/原题维度 | 因果倒置、范围扩大、无中生有、行动错位等审题陷阱 |
| `synonym_miss` | 细节 | 正确选项对依据句做了同义改写或概括，用户没有建立对应 |
| `number_confusion` | 数字信息 | 时间、频率、数量、价格混淆 |
| `main_idea_miss` | 主旨理解 | 只抓到局部词句，没有归纳主旨或目的 |
| `scene_vocab_miss` | 场景词汇 | 场景词、搭配或关键词没有及时激活 |
| `information_miss` | 细节 | 没有明显陷阱时，依据句与正确选项的联系未被捕捉 |
| `phonetic_linking` | 语音辨识 | 连读、弱读、失去爆破或同化造成词边界丢失 |
| `phonetic_stream` | 语音辨识 | 无明显音变标注时，语速、重音或短时记忆跟不上 |

模型固定返回 `{code, reason, evidence_quote, evidence_sentence_index}`。`reason` 必须是中文解释并原样包含 `evidence_quote`；`evidence_quote` 至少 3 个英文词，必须逐字出现在依据句中；`evidence_sentence_index` 必须等于服务端给定依据句编号；`code` 必须在 9 个值内。`verify()` 会同时校验这四项，任何一项不通过、调用超时或 provider 异常，整条诊断都会回退到完整的规则诊断，并在 `diagnosisMeta.fallbackReason` 中记录原因。模型不能提交 `label`、`dimension`、`evidenceStrength`、`nextSteps` 或置信度，服务端不会生成伪概率百分比。

前端写入 `POST /api/events` 的 `diagnosis` 事件会同时带上 `code`、`providerUsed` 与 `fallback`（读取自 `diagnosisMeta`）；`events.jsonl` 中据此区分 `providerUsed: "llm", fallback: false` 的 AI 诊断与 `providerUsed: "rules", fallback: true` 的规则回退诊断，可追溯用户实际看到的是哪一种结果。

诊断结果写入 `data/diagnosis_cache.json`，最多保留 300 条，缓存键包含 provider/model、提示词版本、prompt 变体和压缩后的诊断上下文；同一题、同一错选、同一学习信号重复请求时直接命中缓存并在 `diagnosisMeta.cached` 标记。`TINGDIAN_DIAGNOSIS_PROVIDER` 支持 `auto|rules|llm`，默认 `auto`：外部 AI 未开启或没有密钥时直接使用规则诊断；超时默认 45 秒，可用 `TINGDIAN_DIAGNOSIS_TIMEOUT_SECONDS` 调整。

金标 `data/eval/gold_questions.json` 的 30 条题目已补 `expected_selected` 与 `expected_primary_code`，`scripts/eval_diagnosis.py` 会在同一错选上对比规则版、bare 与 few-shot 三种诊断：

```powershell
$env:TINGDIAN_ALLOW_EXTERNAL_AI="1"
$env:TINGDIAN_LLM_PROVIDER="deepseek"
python scripts\eval_diagnosis.py --variants rules,bare,fewshot --limit 30 --gate
```

本次实测（DeepSeek `deepseek-chat`，30 条小样本，详情见 `data/eval/diagnosis_results.json`）：

| 版本 | 合法率 | grounded | top-1 一致率 | 回退率 | 平均延迟 | Tokens/题 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| rules | 100.0% | - | 73.3% | 0.0% | - | 0.0 |
| bare | 100.0% | 60.0% | 76.7% | 40.0% | 1264 ms | 1629.9 |
| few-shot | 100.0% | 100.0% | 80.0% | 0.0% | 1255 ms | 3235.0 |

bare 的 30 条原始响应均通过字段与 9 码枚举校验，但有 12 条理由没有原样包含引用片段，触发 grounded 校验失败并整条回退规则版；few-shot 用 5 个非评测材料示例固定了引用格式与 9 类错因边界，回退率降到 0%，top-1 一致率比规则版高 6.7 个百分点。该表已包含 W3 声学证据上下文（缓存版本 `w1-v2-acoustic`），是单次小样本实测，用于比较提示词版本，不代表任意模型或任意题库的泛化准确率；更换模型或修改提示词后应重新运行同一命令。

单元与验收脚本：

```powershell
python scripts\test_diagnosis_ai.py
```

覆盖 9 个 code 枚举、依据句 grounding、非法 code/伪造引用/理由未引用时的整单回退、超时回退、内存与磁盘缓存、外部 AI 门禁、`LearningService` 集成以及金标字段校验。

### 模块 A · 备考 Agent（阶段计划、决策缓存与回退）

`backend/planning.py` 按 `userId` 把考试日期、每日分钟数、当日决策缓存与最近 14 天任务快照写入 `data/plans.json`。`GET /api/profile` 优先返回规划后的 `today_plan`；`GET /api/plan` 返回该学习者当前计划记录，`POST /api/plan/settings` 接收 `{examDate, dailyMinutes}` 并清空当日缓存。

阶段按考试剩余天数划分，任务类型由服务端白名单限定：

| 阶段 | 剩余天数 | 允许任务类型 |
| --- | --- | --- |
| 基础期 | `> 21` 天 | 弱项专项、错因迁移题、错题复习卡、遮原文复听、跟读、材料练习 |
| 强化期 | `8–21` 天 | 基础期任务 + 限时真题训练 |
| 冲刺期 | `3–7` 天 | 弱项专项、错因迁移题、错题复习卡、遮原文复听、跟读、限时真题训练 |
| 考前 | `≤ 2` 天 | 仅错题复习卡，且总时长不超过 `10` 分钟 |

LLM 计划器默认优先（`TINGDIAN_PLAN_PROVIDER` 未设置时按 `llm` 运行，也可显式设 `rules` 强制规则版）。LLM 计划器需要同时开启外部 AI 并配置对应模型密钥；未开启或没有密钥时直接回退规则计划并记录 `external_ai_disabled`。模型从服务端候选池中选择 `id` 并写中文 `reason`，不能提交分钟数、目标、步骤、材料等数值字段。模型结果、重复选择、漏选诊断承接任务或任一校验失败时，整份计划都会回退到完整的规则计划，并在 `planning.fallbackReason` 中记录原因。

硬校验覆盖 9 类错误：`E_COUNT`、`E_KINDS`、`E_BUDGET`、`E_MATERIAL`、`E_DUP`、`E_STEP`、`E_TEXT`、`E_TARGET`、`E_NUMERIC`。规则计划也会经过同一套校验，不合法任务不会写入快照。

`today_plan` 字段与原有前端完全兼容，每项额外带 `reason` 说明“为什么今天做这个任务”。`daily_goal` 保留原有 `minutes`、`questions`、`shadow_sentences`、`description`，并增加 `examDate`、`daysToExam`、`stage`、`stageLabel`、`provider`。默认每日 `15` 分钟、默认考试日期为今天起 `30` 天后；若昨天完成率低于 `50%`，今日目标任务数从 3 降为 2，考前阶段不启用该增益也不保留新题或跟读任务。

`streak_days` 仍按用户事件时间戳和本地时区计算连续学习天数，今天或昨天有学习记录即延续；时区偏移默认 `+480` 分钟，可通过 `TINGDIAN_TIMEZONE_OFFSET_MINUTES` 调整。画像页的“计划设置”可修改考试日期和每日分钟数，保存后立即重新规划；点击任务仍可直接跳到对应训练步骤或错题卡。

运行验收脚本：

```powershell
python scripts\test_planning_agent.py
```

脚本覆盖 12 个合成 learner 状态（含阶段边界、昨天完成率 `1/3 → 今日 2 项`、考前 2 天仅复习卡且 `≤10` 分钟、14 天快照上限、LLM 合法选择与重复选择整体回退）以及全部 9 个硬校验错误码。

### 模块 W2 · 计划/自适应（默认 LLM selector 与错因→题）

`backend/adaptive_practice.py` 把最近一次诊断的错因接到“明日练什么”：前端在每次 `diagnosis` 事件里写入 `primary.code`，学习服务在 `TINGDIAN_DIAGNOSIS_FOCUS_DAYS`（默认 `14` 天）内取最新一条诊断；旧事件没有 `code` 时会从 `label / dimension` 兼容推断。9 个错因分别映射到材料库中的同考法题目或语音复练句，并优先避开原错题材料：

- `exact_word_trap` → 原词干扰同类题；`option_trap` → 逻辑陷阱同类题；`synonym_miss` → 同义替换同类题；`number_confusion` → 时间/频率/数字信息同类题。
- `main_idea_miss` → 主旨归纳同类题；`scene_vocab_miss` → 场景词汇同类题；`information_miss` → 信息定位同类题。
- `phonetic_linking` → 带连读弱读标注的句子；`phonetic_stream` → 长句/语流复练句。

`GET /api/profile` 的 `planning.nextDay` 返回明日日期、阶段、`diagnosisCode / diagnosisLabel`、`task`（`kind: targeted_practice`、`targetErrorCode`、推荐 `materialId / questionId / targetStep`）和 `mapping`；`diagnosis` 继续携带 `providerUsed / fallback`。画像页“明日重点 · 错因自适应”卡片展示这个映射及“AI 诊断 / 规则诊断 / 规则回退诊断”，点击可直接打开推荐材料与对应步骤；今日任务卡显示计划来源（AI 选择、规则计划或规则回退）。明日计划会把该任务放进候选池并优先保留，考前阶段仍只保留错题复习卡。

默认 LLM 计划器拿到由基础任务 + 错因迁移任务组成的候选池（默认预算下 4 选 3），必须选择与最近错因对应的 `targeted_practice` 候选并写出承接理由；若模型忽略该约束，服务端以 `llm_missing_diagnosis_focus` 整单回退规则计划，规则计划仍包含迁移任务。模型只能复制服务端候选的数值字段，所有 9 条硬校验继续生效。

运行验收脚本：

```powershell
python scripts\test_planning_agent.py
python scripts\test_adaptive_planning.py
```

前者验证 12 个计划状态与 9 条校验继续通过；后者验证 9 个错因都能映射到真实题目/句子、不同错因会改变 `planning.nextDay`、默认 LLM selector 会承接错因、漏选时回退规则、以及考前阶段不新增迁移题。浏览器冒烟测试还会注入一条不同错因，确认画像中的“明日重点”即时变化且迁移任务可点击跳转。

### 模块 W3 · 语音证据层（faster-whisper 真对齐、声学证据与 MAE）

`scripts/realign_library.py` 已用 faster-whisper `base.en` 重新对齐全部 24 份内置材料：

- 原有 3415 个 `source: "estimated"` 词时间戳已全部替换；另外 3 份早期材料补齐了 198 个词，当前共 3613 个词。
- 其中 3601 个词直接命中 faster-whisper 词时间戳（`asr-aligned`），12 个在真实锚点之间插值（`asr-interpolated`，占 0.33%），`estimated = 0`；每个词带 `alignment_provider: "faster-whisper-word"`。
- 每份材料 `processing.stages.alignment` 记录 `anchored_count / interpolated_count / word_count`；完整批次报告在 `data/eval/alignment_run.json`。

`backend/acoustic_evidence.py` 基于真实词时间戳计算：弱读词表及弱读形式（如 `and → /ən/`、`to → /tə/`、`of → /əv/`）、每个词的时长 ms、词间 gap、句内语速和最大停顿。问答题诊断与卡点句诊断都会返回 `acousticEvidence`，并在 `primary.reason` 后追加可核对的声学证据，例如：

> “and” 弱读成 /ən/，实测时长 80ms（26.42–26.50s），你没听出来

只有词时间戳不是 `estimated` 时才会生成声学证据；如果模型尚未安装或音频无法解码，诊断理由不会编造时长或弱读结论。

人工复核小样本位于 `data/eval/alignment_manual.json`：3 套音频各 20 词，共 60 个词边界。标注流程是先由独立的 wav2vec2 帧级强制对齐生成候选，再逐词对照真实波形能量包络复核；每套的 20 词都完整覆盖对应证据句。`scripts/eval_alignment.py --gate` 使用 faster-whisper 词时间戳 vs 参考标注计算 MAE，并检查证据句起止、语音能量、词序与真实音频范围：

| 测试集 | 材料 | 词数 | 起点 MAE | 终点 MAE | 边界 MAE | ≤100ms 比例 | 证据句 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| alignment-manual-1 | `museum-night-tour` | 20 | 226.0 ms | 135.0 ms | 180.5 ms | 25.0% | PASS |
| alignment-manual-2 | `campus-sustainability` | 20 | 243.0 ms | 113.0 ms | 178.0 ms | 42.5% | PASS |
| alignment-manual-3 | `cet6-2022-12-set1-conv-1` | 20 | 212.0 ms | 132.0 ms | 172.0 ms | 32.5% | PASS |
| 整体 | 3 套 | 60 | - | - | **176.8 ms** | 35.8% | **3/3** |

`base.en` 的 Whisper 注意力时间戳容易把停顿并入词首，因此相对独立参考边界的 MAE 约 177ms，但仍是真实声学对齐而不是按词长均分；模型默认可在环境变量切换为 `small.en` 等更大模型以换取更高精度与更高 CPU/下载成本。该评测是 60 词小样本，用于持续回归，不代表所有音频的误差上限；门禁默认上限为 250ms，可用 `--max-mae-ms` 调整。

```powershell
python -m pip install -r requirements.txt
python scripts\realign_library.py --model base.en --apply
python scripts\eval_alignment.py --gate
python scripts\test_acoustic_evidence.py
python scripts\test_alignment_data.py
```

相关环境变量：`TINGDIAN_ASR_PROVIDER=auto|faster-whisper|openai`、`TINGDIAN_FASTER_WHISPER_MODEL=base.en`、`TINGDIAN_FASTER_WHISPER_DEVICE=cpu`、`TINGDIAN_FASTER_WHISPER_COMPUTE_TYPE=int8`、`TINGDIAN_FASTER_WHISPER_THREADS`、`TINGDIAN_FASTER_WHISPER_BEAM_SIZE`；中国大陆网络可在 `.env` 设置 `HF_ENDPOINT=https://hf-mirror.com`。

`requirements.txt` 已显式包含 `faster-whisper`、`av`（PyAV）与 `numpy`，干净 Python 环境执行 `python -m pip install -r requirements.txt` 后可直接运行 `test_alignment_data.py` 与 `eval_alignment.py`，不再依赖另一个已装包的环境。

### 前测 / 14 天后测与提升证明

- 首次进入且没有前测记录时，界面会引导完成一套固定的 5 题基线测；题组复用 `campus-service` 和 `career-workshop` 两道材料音频与题目。
- 基线测和后测结果写入 `assessment` 事件，字段包含 `phase: pre|post`、`score`、`total`、`correctCount`、`percentage`。
- `GET /api/profile` 的 `progress` 字段返回 `pre / post / daysSincePre / daysUntilPost / postDue / completed / improvement`。
- 基线后 14 天内显示倒计时；满 14 天时画像页提示进行后测；完成后展示两次分数、正确率和提升幅度。
- 固定演示身份 `learner-demo` 已包含一组前后测演示：基线 `2/5`、后测 `4/5`，提升 `+2 题 / +40 个百分点`。

## 学习闭环

1. **B0 行为事件埋点**：前端把答题、卡点增删、跟读阶段、遮原文复听、生词标记、诊断与复盘写入 `POST /api/events`，后端追加保存到 `data/events.jsonl`。
2. **B4 错因诊断**：答错题或标记卡点时，结合依据句、连读标注、同义替换、干扰项、历史事件和真实词级声学证据（弱读词时长、词间停顿、语速），输出结构化错因、证据句、证据强度（高/中/低）和可执行的下一步步骤。外部 AI 开启时模型从 9 类错因中选择并强制引用依据句，校验失败或超时整条回退规则引擎；两者都不使用伪概率百分比，界面明确标注实际诊断来源并展示声学证据句。
3. **B5 能力画像**：从事件流聚合主旨理解、细节捕捉、推断判断、数字信息、场景词汇、语音辨识六个维度，给出分数、最弱项、相对优势和近 7 天趋势。
4. **B6 推题与间隔复习**：根据最弱维度与最近错因推荐下一套材料、同考法迁移题或专项材料；答错题自动进入间隔复习队列，按 `1 → 3 → 7 → 15 → 30` 天递增，遗忘后回到 10 分钟后再复习。

顶部“能力画像”和复盘卡都可以打开动态画像面板，查看推荐、到期错题卡并进行“重听原句 / 还不熟 / 掌握了”操作。

## 处理边界

当前后端已经负责材料目录、上传持久化、音频流、异步内容处理、词级时间戳、音标拆解、解题补全和复盘存储。部分能力仍保留可替换的本地近似方案：

- 内置 24 份材料已全部用 faster-whisper 真对齐；上传材料默认优先本地 faster-whisper，首次使用会下载模型（约 145MB，`base.en`）。音频单独上传依赖可用的自动转录 provider（faster-whisper 或开启外部 AI 后的 OpenAI）；二者均不可用时应补充原文。已提供原文的材料在模型不可用或解码失败时仍会回退句界估算；句界可在前端手动修正并同步重排词时间。
- 外部 OpenAI 转写仅作为可选的第二 provider，需要显式开启外部 AI 并配置密钥；DeepSeek 解题增强与诊断 AI 已经验证可用。
- 完整四六级考纲词表命中仍需接入权威词表；上传材料当前使用 CMU 词典加规则回退生成发音拆解。
- 当前不包含账号、云同步、发音评测和公开题库。

## 文件说明

- `index.html` / `styles.css` / `app.js`：前端页面、视觉系统、状态机与音频引擎
- `server.py`：全栈 HTTP 服务、API 路由和 Range 音频流
- `backend/materials.py`：材料目录、上传存储、复盘存储与文件管理
- `backend/upload_builder.py`：上传材料分句、时间估算、题目解析与规则扫描
- `backend/ai_pipeline.py`：异步对齐、音标/重读、解题增强与 LLM provider
- `backend/acoustic_evidence.py`：弱读词时长、词间 gap、语速与诊断声学证据生成
- `backend/learning_agent.py`：事件流、错因诊断、能力画像、推荐与间隔复习
- `backend/diagnosis_ai.py`：9 类错因 AI 选择、依据句校验、诊断缓存与规则回退
- `backend/planning.py`：备考 Agent、阶段任务白名单、LLM 选择约束与整单回退
- `backend/adaptive_practice.py`：错因→同类题/复练句映射、最新诊断聚焦与 `targeted_practice` 任务生成
- `backend/question_generator.py`：基于原文证据的自动出题与严格校验
- `scripts/evaluate_question_generator.py`：上下文工程出题评测与通过率报告
- `scripts/eval_diagnosis.py`：规则 / bare / few-shot 错因诊断实测与门禁
- `scripts/realign_library.py`：用 faster-whisper 批量替换材料库 estimated 词时间戳
- `scripts/eval_alignment.py`：3 套 ×20 词时间戳 MAE 与真实音频证据句验收
- `scripts/test_acoustic_evidence.py`：弱读词、停顿、声学理由与诊断集成测试
- `scripts/test_alignment_data.py`：材料库真对齐完整性与 MAE 门禁测试
- `scripts/test_audio_supply.py`：音频单独上传、自动转录、自动出题与质检分支测试
- `scripts/test_diagnosis_ai.py`：诊断 AI 校验、回退、缓存和集成测试
- `scripts/seed_demo_learning.py`：生成固定 learnerId 的干净演示学习数据
- `vendor/cmudict-data/`：CMU 发音词典原始数据及许可证
- `data/library/`：系统材料数据
- `data/papers/`：整套试卷编排与 Section 元数据
- `assets/papers/`：全真模考分组音频
- `assets/`：演示及系统材料音频
- `scripts/smoke_test.py`：Edge + Playwright 端到端测试
- `scripts/test_planning_agent.py`：12 个合成 learner 状态与 9 条硬校验验收
- `scripts/test_adaptive_planning.py`：9 错因映射、明日重点变化、默认 LLM 计划器与诊断承接验收
- `scripts/build_library.py`：内置材料离线批量构建脚本
- `library_sources/`：原创仿真材料的原文、题目和音频清单

运行后端测试前，先在同一 Python 环境执行 `python -m pip install -r requirements.txt`（显式包含 `av` / PyAV、`numpy`、`faster-whisper`）。`test_diagnosis_ai.py` 每次会创建唯一临时目录和唯一 learnerId，可重复或并发运行，不会读取正式 `data/events.jsonl` 或其他测试的用户事件。

运行冒烟测试前先启动 `python server.py`，然后执行：

```powershell
python scripts/smoke_test.py
```

测试会验证后端试卷与材料目录、25 题全真模考、8 段音频顺序播放、加权计分、专项自由练、上传持久化、音频 Range、三遍循环计数、遮原文复听、后端复盘记录、生词本、PNG 导出和移动端无横向溢出。
