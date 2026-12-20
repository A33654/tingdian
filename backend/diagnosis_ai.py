from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import socket
import tempfile
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from .acoustic_evidence import append_acoustic_evidence
from .ai_pipeline import EnrichmentService, allow_external_ai


UTC = timezone.utc
PROMPT_VERSION = "w1-v2-acoustic"
MAX_CACHE_ENTRIES = 300


DIAGNOSIS_CODES: dict[str, dict[str, str]] = {
    "exact_word_trap": {
        "label": "审题陷阱 · 原词干扰",
        "dimension": "inference",
        "definition": "错选项包含依据句里的原词，但该原词所在句并未支持这个选项，属于听到原词就误选。",
    },
    "option_trap": {
        "label": "审题陷阱 · 逻辑干扰",
        "dimension": "inference",
        "definition": "错选项通过因果倒置、范围扩大、无中生有、行动错位或曲解比较等方式改写依据句。",
    },
    "synonym_miss": {
        "label": "同义替换未识别",
        "dimension": "detail",
        "definition": "正确选项对依据句做了同义改写或概括，听懂了原表达却没有对应到正确选项。",
    },
    "number_confusion": {
        "label": "数字信息 · 时间/频率混淆",
        "dimension": "number",
        "definition": "时间、频率、数量、价格或条件中的数字与单位没有准确对应。",
    },
    "main_idea_miss": {
        "label": "主旨遗漏 · 全局信息未抓住",
        "dimension": "main_idea",
        "definition": "只抓住局部词句，没有把整段目的、主旨或核心结论归纳出来。",
    },
    "scene_vocab_miss": {
        "label": "场景词汇 · 关键词未反应",
        "dimension": "scene_vocab",
        "definition": "场景词、固定搭配或关键词在听音时没有及时激活，导致句意断裂。",
    },
    "information_miss": {
        "label": "信息遗漏 · 细节未定位",
        "dimension": "detail",
        "definition": "依据句与正确选项之间的联系没有在听的过程中被捕捉到，且没有明显语音或逻辑陷阱。",
    },
    "phonetic_linking": {
        "label": "语音辨识 · 连读弱读",
        "dimension": "phonetic",
        "definition": "依据句存在连读、弱读、失去爆破或同化等音变，导致词边界没有听出来。",
    },
    "phonetic_stream": {
        "label": "语音辨识 · 语速与信息流",
        "dimension": "phonetic",
        "definition": "依据句没有明显音变标注，但语速、重音切分或信息密度让短时记忆跟不上。",
    },
}

DIAGNOSIS_CODE_ORDER = list(DIAGNOSIS_CODES)


def utc_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def clean_text(value: Any, limit: int = 400) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()[:limit]


def diagnosis_dimension(code: str, fallback_dimension: str | None = None) -> str:
    fallback = fallback_dimension if fallback_dimension in {
        "main_idea", "detail", "inference", "number", "scene_vocab", "phonetic"
    } else "detail"
    if code in {"phonetic_linking", "phonetic_stream"}:
        return "phonetic"
    if code == "number_confusion":
        return "number"
    if code == "main_idea_miss":
        return "main_idea"
    if code == "scene_vocab_miss":
        return "scene_vocab"
    if code in {"exact_word_trap", "option_trap"}:
        return "inference" if fallback in {"inference", "detail"} else fallback
    if code == "synonym_miss":
        return "detail" if fallback in {"number", "phonetic"} else fallback
    return fallback


def diagnosis_label(code: str, context: dict | None = None) -> str:
    if code == "option_trap":
        traps = [clean_text(item, 30) for item in (context or {}).get("traps", []) if clean_text(item, 30)]
        trap = next((item for item in traps if item != "原词陷阱"), "逻辑干扰")
        return f"审题陷阱 · {trap}"
    return DIAGNOSIS_CODES.get(code, {}).get("label", "错因待分析")


def evidence_strength(score: int) -> dict:
    if score >= 3:
        return {"evidenceStrength": "high", "evidenceLabel": "证据强度：强"}
    if score == 2:
        return {"evidenceStrength": "medium", "evidenceLabel": "证据强度：中"}
    return {"evidenceStrength": "low", "evidenceLabel": "证据强度：弱"}


def build_diagnosis_next_steps(primary: dict, evidence_index: int, material_id: str) -> list[dict]:
    if primary.get("dimension") == "phonetic":
        return [
            {"label": "看原文发音拆解", "step": 3, "sentenceIndex": evidence_index, "materialId": material_id},
            {"label": "0.75× 跟读两遍", "step": 4, "sentenceIndex": evidence_index, "materialId": material_id},
        ]
    if primary.get("dimension") == "number":
        return [
            {"label": "复听数字依据句", "step": 5, "sentenceIndex": evidence_index, "materialId": material_id},
            {"label": "回看原文替换", "step": 3, "sentenceIndex": evidence_index, "materialId": material_id},
        ]
    if primary.get("code") in {"exact_word_trap", "option_trap"}:
        return [
            {"label": "核对依据句与陷阱", "step": 3, "sentenceIndex": evidence_index, "materialId": material_id},
            {"label": "遮原文再听一遍", "step": 5, "sentenceIndex": evidence_index, "materialId": material_id},
        ]
    return [
        {"label": "回看依据句", "step": 3, "sentenceIndex": evidence_index, "materialId": material_id},
        {"label": "把该句加入循环跟读", "step": 4, "sentenceIndex": evidence_index, "materialId": material_id},
    ]


def _few_shot_examples() -> list[dict]:
    return [
        {
            "input": {
                "question": {
                    "stem": "What is the new sports center looking for?",
                    "options": ["Student helpers", "New gym teachers", "Football equipment", "Extra classrooms"],
                    "correctIndex": 0,
                    "correctOption": "Student helpers",
                    "selectedIndex": 1,
                    "selectedOption": "New gym teachers",
                    "type": "目的细节",
                    "dimension": "detail",
                },
                "evidence": {
                    "sentenceIndex": 2,
                    "text": "The new sports center is looking for student helpers to manage equipment in the gym.",
                    "annotations": [{"type": "辅音+元音连读", "title": "manage + equipment"}],
                },
                "questionAnalysis": {
                    "traps": [],
                    "replacements": [{"from": "Student helpers", "to": "student helpers to manage equipment"}],
                    "signals": [],
                },
                "learnerSignals": {"stuckCount": 0, "recallCount": 0, "annotationFeedbackCount": 0},
            },
            "output": {
                "code": "exact_word_trap",
                "reason": "错选项 “New gym teachers” 复用了依据句里的 “gym” 一词，但依据句 “student helpers to manage equipment in the gym” 说明招募的是管理器材的学生助手，并没有招体育老师；这是听到原词就误选。",
                "evidence_quote": "student helpers to manage equipment in the gym",
                "evidence_sentence_index": 2,
            },
        },
        {
            "input": {
                "question": {
                    "stem": "What will the ticket money support?",
                    "options": ["Repairs to the museum building", "Free art classes for local children", "A new museum restaurant", "The city bus service"],
                    "correctIndex": 1,
                    "correctOption": "Free art classes for local children",
                    "selectedIndex": 0,
                    "selectedOption": "Repairs to the museum building",
                    "type": "目的细节",
                    "dimension": "detail",
                },
                "evidence": {
                    "sentenceIndex": 2,
                    "text": "Tickets cost ten dollars, and all money from the tours will support free art classes for local children.",
                    "annotations": [{"type": "辅音+元音连读", "title": "dollars + and"}],
                },
                "questionAnalysis": {
                    "traps": ["无中生有"],
                    "replacements": [{"from": "Free art classes for local children", "to": "support free art classes for local children"}],
                    "signals": [],
                },
                "learnerSignals": {"stuckCount": 0, "recallCount": 0, "annotationFeedbackCount": 0},
            },
            "output": {
                "code": "option_trap",
                "reason": "依据句 “all money from the tours will support free art classes for local children” 说的是支持儿童免费美术课，错选项却改成修缮博物馆，属于无中生有的逻辑陷阱。",
                "evidence_quote": "all money from the tours will support free art classes for local children",
                "evidence_sentence_index": 2,
            },
        },
        {
            "input": {
                "question": {
                    "stem": "Why is the woman worried?",
                    "options": ["She has no experience planting", "She is busy every Friday", "She has not paid the fee", "Her friends dislike the project"],
                    "correctIndex": 0,
                    "correctOption": "She has no experience planting",
                    "selectedIndex": 1,
                    "selectedOption": "She is busy every Friday",
                    "type": "原因细节",
                    "dimension": "detail",
                },
                "evidence": {
                    "sentenceIndex": 2,
                    "text": "That sounds useful. I have never planted anything, so I'm worried about making mistakes.",
                    "annotations": [{"type": "辅音+元音连读", "title": "planted + anything"}],
                },
                "questionAnalysis": {
                    "traps": [],
                    "replacements": [{"from": "She has no experience planting", "to": "I have never planted anything"}],
                    "signals": [],
                },
                "learnerSignals": {"stuckCount": 0, "recallCount": 0, "annotationFeedbackCount": 0},
            },
            "output": {
                "code": "synonym_miss",
                "reason": "正确选项把依据句 “I have never planted anything” 概括成 “no experience planting”；你选了原文没有提到的 “busy every Friday”，核心是没有识别这组同义替换。",
                "evidence_quote": "I have never planted anything",
                "evidence_sentence_index": 2,
            },
        },
        {
            "input": {
                "question": {
                    "stem": "When can the man use the card after filling the form?",
                    "options": ["After one week", "Next month", "Later this afternoon", "Tomorrow morning"],
                    "correctIndex": 2,
                    "correctOption": "Later this afternoon",
                    "selectedIndex": 0,
                    "selectedOption": "After one week",
                    "type": "时间细节",
                    "dimension": "number",
                },
                "evidence": {
                    "sentenceIndex": 4,
                    "text": "If you complete the form now, you can use it later this afternoon.",
                    "annotations": [{"type": "功能词弱读", "title": "complete + the"}],
                },
                "questionAnalysis": {
                    "traps": ["无中生有"],
                    "replacements": [{"from": "Later this afternoon", "to": "you can use it later this afternoon"}],
                    "signals": [],
                },
                "learnerSignals": {"stuckCount": 0, "recallCount": 0, "annotationFeedbackCount": 0},
            },
            "output": {
                "code": "number_confusion",
                "reason": "依据句 “you can use it later this afternoon” 给出的时间是当天下午；错选 “After one week” 把时间换成了下一周，属于时间信息混淆。",
                "evidence_quote": "you can use it later this afternoon",
                "evidence_sentence_index": 4,
            },
        },
        {
            "input": {
                "question": {
                    "stem": "What can visitors see during the night tours?",
                    "options": ["Newly painted portraits", "A restored collection of ancient maps", "Historical bicycles", "Modern science models"],
                    "correctIndex": 1,
                    "correctOption": "A restored collection of ancient maps",
                    "selectedIndex": 3,
                    "selectedOption": "Modern science models",
                    "type": "细节理解",
                    "dimension": "detail",
                },
                "evidence": {
                    "sentenceIndex": 1,
                    "text": "Visitors will be able to see a newly restored collection of ancient maps and join short talks by museum historians.",
                    "annotations": [{"type": "辅音+元音连读", "title": "collection + of"}, {"type": "功能词弱读", "title": "able + to"}],
                },
                "questionAnalysis": {
                    "traps": ["原词陷阱", "无中生有"],
                    "replacements": [{"from": "A restored collection of ancient maps", "to": "a newly restored collection of ancient maps"}],
                    "signals": [],
                },
                "learnerSignals": {"stuckCount": 2, "recallCount": 1, "annotationFeedbackCount": 1},
            },
            "output": {
                "code": "phonetic_linking",
                "reason": "你在这句标记过卡点并反馈没听出来；依据句 “a newly restored collection of ancient maps” 中存在 collection + of 连读和弱读，导致核心名词短语没抓住，只能凭零散词猜测。",
                "evidence_quote": "a newly restored collection of ancient maps",
                "evidence_sentence_index": 1,
            },
        },
    ]


def _normalize_grounding(value: Any) -> str:
    text = str(value or "").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = text.lower()
    text = re.sub(r"[^a-z0-9']+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _word_count(value: str) -> int:
    return len(re.findall(r"[a-z0-9]+(?:'[a-z]+)?", value.lower()))


def _strip_code_fence(value: str) -> str:
    text = value.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _compact_context(context: dict) -> dict:
    annotations = []
    for item in context.get("annotations", [])[:3]:
        if not isinstance(item, dict):
            continue
        annotations.append(
            {
                "type": clean_text(item.get("type"), 30),
                "title": clean_text(item.get("title"), 60),
            }
        )
    replacements = []
    for item in context.get("replacements", [])[:3]:
        if not isinstance(item, dict):
            continue
        replacements.append(
            {
                "from": clean_text(item.get("from"), 160),
                "to": clean_text(item.get("to"), 160),
            }
        )
    signals = [clean_text(item, 50) for item in context.get("signals", [])[:5] if clean_text(item, 50)]
    traps = [clean_text(item, 30) for item in context.get("traps", [])[:5] if clean_text(item, 30)]
    compact = {
        "question": {
            "stem": clean_text(context.get("stem"), 360),
            "options": [clean_text(item, 180) for item in context.get("options", [])[:6]],
            "correctIndex": context.get("answer"),
            "correctOption": clean_text(context.get("correctOption"), 180),
            "selectedIndex": context.get("selected"),
            "selectedOption": clean_text(context.get("selectedOption"), 180),
            "type": clean_text(context.get("questionType"), 60),
            "dimension": clean_text(context.get("questionDimension"), 30),
        },
        "evidence": {
            "sentenceIndex": context.get("evidenceSentenceIndex"),
            "text": clean_text(context.get("evidenceText"), 600),
            "annotations": annotations,
        },
        "questionAnalysis": {
            "traps": traps,
            "replacements": replacements,
            "signals": signals,
        },
        "learnerSignals": {
            "stuckCount": int(context.get("learnerSignals", {}).get("stuckCount") or 0),
            "recallCount": int(context.get("learnerSignals", {}).get("recallCount") or 0),
            "annotationFeedbackCount": int(context.get("learnerSignals", {}).get("annotationFeedbackCount") or 0),
        },
    }
    acoustic = context.get("acousticEvidence") or {}
    if isinstance(acoustic, dict) and acoustic.get("available"):
        focus = acoustic.get("focusWeakWord") or {}
        compact["acousticEvidence"] = {
            "available": True,
            "aligned": bool(acoustic.get("aligned")),
            "provider": acoustic.get("provider"),
            "evidenceLine": clean_text(acoustic.get("evidenceLine"), 260),
            "maxGapMs": acoustic.get("maxGapMs"),
            "speechRateWps": acoustic.get("speechRateWps"),
            "focusWeakWord": {
                "word": clean_text(focus.get("word"), 40),
                "weakForm": clean_text(focus.get("weakForm"), 20),
                "durationMs": focus.get("durationMs"),
                "reduced": focus.get("reduced"),
            } if focus else None,
        }
    return compact


def build_diagnosis_prompt(context: dict, variant: str = "fewshot") -> tuple[str, str]:
    code_lines = []
    for code in DIAGNOSIS_CODE_ORDER:
        info = DIAGNOSIS_CODES[code]
        code_lines.append(f"- {code}：{info['label']}。{info['definition']}")
    template = {
        "code": "<九选一 code>",
        "reason": "<中文解释，必须原样包含下面 evidence_quote 的英文片段>",
        "evidence_quote": "<evidence.text 中逐字连续的英文片段，至少 3 个词>",
        "evidence_sentence_index": context.get("evidenceSentenceIndex"),
    }
    system = (
        "你是四六级听力错因诊断器。请根据题目、用户错选、正确选项、唯一依据句和学习信号，从下面 9 个错因 code 中选出最主要的一个。\n"
        + "\n".join(code_lines)
        + "\n判定顺序（必须从第 1 条开始依次判断，先命中先停止）：\n"
        "1. 学习信号：仅当 learnerSignals 的 stuckCount、recallCount、annotationFeedbackCount 至少一个大于 0 时，才可选语音类。有 annotations 选 phonetic_linking，无 annotations 选 phonetic_stream；三个计数全为 0 时禁止选任何 phonetic_* code，不要因为存在 annotations 就猜语音问题。\n"
        "2. 主旨：若 question.dimension 是 main_idea，或题干明确问 mainly / main idea / main purpose，选 main_idea_miss。\n"
        "3. 数字：若 question.dimension 是 number，或正确答案与错选的关键差别是时间、频率、数量、价格，选 number_confusion。\n"
        "4. 带标注的原词陷阱：若 questionAnalysis.traps 含“原词陷阱”，且 selectedOption 复用了 evidence 中的核心实词（与考点相关的名词、动词、形容词），选 exact_word_trap。只有 more、the 等虚词/泛词重合不算。\n"
        "5. 未标注的原词陷阱：若 questionAnalysis.traps 为空，selectedOption 仍复用了 evidence 中的核心实词，却把它放进错误对象、错误行动或错误时间，选 exact_word_trap。即使 traps 为空也必须检查这一条。\n"
        "6. 同义替换：若 questionAnalysis.traps 为空，correctOption 对 evidence 做了同义改写或概括（例如 book→reserve、never planted→no experience planting），且 selectedOption 没有复用 evidence 核心实词，选 synonym_miss。replacements 非空本身不代表一定选 synonym_miss；如果 correctOption 基本照搬 evidence 原句，不能选 synonym_miss。\n"
        "7. 已标注的逻辑陷阱：若前面未命中且 questionAnalysis.traps 非空，选 option_trap（例如因果倒置、范围扩大、无中生有、行动错位、数字偷换或曲解比较）。不要因为它看起来像“没听清”就改选 information_miss。\n"
        "8. 未标注的逻辑陷阱：若 traps 为空，但 selectedOption 借用依据句里的时间、地点、对象等元素，编出原文没有的具体福利、事件、限制、因果、范围或行动，选 option_trap。\n"
        "9. 信息遗漏：仅当 traps 为空、correctOption 基本照搬依据句、且 selectedOption 只是与原文无关的干扰项时，选 information_miss。\n"
        "\n硬性输出规则：\n"
        "1. code 只能是上面 9 个值之一，不能自造或改写。\n"
        "2. evidence_quote 必须逐字摘自 evidence.text（不改写、不翻译），至少 3 个英文单词；reason 必须是中文解释，并原样包含同一个 evidence_quote。\n"
        f"3. evidence_sentence_index 必须是整数 {context.get('evidenceSentenceIndex')}。\n"
        "4. 不输出 confidence、概率或原文没有的信息；只返回一个 JSON 对象。\n"
        "若输入含 acousticEvidence，请结合其中的弱读词时长或停顿解释错因；不得编造输入中没有的声学数字，服务端会在输出理由后补充声学证据。\n"
        f"5. 必须严格采用此字段模板：{json.dumps(template, ensure_ascii=False)}"
    )
    if variant == "fewshot":
        system += "\n下面是 5 个非评测材料示例，请严格沿用证据引用方式：" + json.dumps(_few_shot_examples(), ensure_ascii=False)
    user = json.dumps(_compact_context(context), ensure_ascii=False)
    return system, user


def verify_diagnosis(raw: Any, context: dict) -> dict:
    result = {
        "schemaValid": False,
        "grounded": False,
        "verified": False,
        "errors": [],
        "code": None,
        "reason": None,
        "evidenceQuote": None,
        "evidenceSentenceIndex": None,
    }
    if not isinstance(raw, dict):
        result["errors"].append("invalid_schema")
        return result

    code = clean_text(raw.get("code"), 50).lower()
    reason = clean_text(raw.get("reason"), 360)
    quote = clean_text(raw.get("evidence_quote"), 260).strip().strip('"“”')
    raw_index = raw.get("evidence_sentence_index")
    if isinstance(raw_index, bool):
        index = None
    elif isinstance(raw_index, int):
        index = raw_index
    elif isinstance(raw_index, str) and raw_index.strip().isdigit():
        index = int(raw_index.strip())
    else:
        index = None
    result.update({"code": code or None, "reason": reason or None, "evidenceQuote": quote or None, "evidenceSentenceIndex": index})

    schema_errors = []
    if code not in DIAGNOSIS_CODES:
        schema_errors.append("invalid_code")
    if index is None:
        schema_errors.append("invalid_evidence_index")
    if len(reason) < 10:
        schema_errors.append("reason_too_short")
    if not quote:
        schema_errors.append("missing_evidence_quote")
    result["schemaValid"] = not schema_errors

    expected_index = context.get("evidenceSentenceIndex")
    evidence_norm = _normalize_grounding(context.get("evidenceText"))
    quote_norm = _normalize_grounding(quote)
    reason_norm = _normalize_grounding(reason)
    grounding_errors = []
    if index is not None and expected_index is not None and index != expected_index:
        grounding_errors.append("evidence_index_mismatch")
    if quote and _word_count(quote) < 3:
        grounding_errors.append("quote_too_short")
    if quote_norm and evidence_norm and quote_norm not in evidence_norm:
        grounding_errors.append("ungrounded_quote")
    if quote_norm and reason_norm and quote_norm not in reason_norm:
        grounding_errors.append("quote_not_in_reason")
    result["grounded"] = not grounding_errors and bool(quote_norm) and bool(evidence_norm)
    result["errors"] = schema_errors + grounding_errors
    result["verified"] = result["schemaValid"] and result["grounded"]
    return result


class DiagnosisAI:
    def __init__(
        self,
        cache_path: Path | str | None = None,
        *,
        llm_call: Callable[[str, str], Any] | None = None,
        prompt_variant: str = "fewshot",
        respect_external_gate: bool = True,
        provider_name: str | None = None,
    ):
        self.cache_path = Path(cache_path) if cache_path else None
        self.llm_call = llm_call
        self.prompt_variant = prompt_variant if prompt_variant in {"bare", "fewshot"} else "fewshot"
        self.respect_external_gate = respect_external_gate
        self.provider_name = provider_name
        self._lock = threading.RLock()
        self._cache: dict[str, dict] = {}
        if self.cache_path:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            self._load_cache()

    def _load_cache(self) -> None:
        if not self.cache_path or not self.cache_path.exists():
            return
        try:
            payload = json.loads(self.cache_path.read_text(encoding="utf-8"))
            if isinstance(payload, dict):
                self._cache = {
                    str(key): value
                    for key, value in payload.items()
                    if isinstance(value, dict) and isinstance(value.get("diagnosis"), dict)
                }
        except (OSError, json.JSONDecodeError):
            self._cache = {}

    def _atomic_write_cache(self) -> None:
        if not self.cache_path:
            return
        fd, temporary = tempfile.mkstemp(prefix=f".{self.cache_path.name}.", dir=str(self.cache_path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(self._cache, handle, ensure_ascii=False, indent=2)
            os.replace(temporary, self.cache_path)
        except Exception:
            try:
                os.unlink(temporary)
            except OSError:
                pass

    def _cache_get(self, key: str) -> tuple[dict, dict] | None:
        with self._lock:
            entry = self._cache.get(key)
            if not entry:
                return None
            return copy.deepcopy(entry["diagnosis"]), copy.deepcopy(entry.get("meta") or {})

    def _cache_set(self, key: str, diagnosis: dict, meta: dict) -> None:
        with self._lock:
            self._cache[key] = {"storedAt": utc_iso(), "diagnosis": copy.deepcopy(diagnosis), "meta": copy.deepcopy(meta)}
            while len(self._cache) > MAX_CACHE_ENTRIES:
                oldest_key = next(iter(self._cache))
                self._cache.pop(oldest_key, None)
            try:
                self._atomic_write_cache()
            except OSError:
                pass

    @staticmethod
    def _requested_mode() -> str:
        raw = os.environ.get("TINGDIAN_DIAGNOSIS_PROVIDER", "auto").strip().lower()
        return raw if raw in {"rules", "auto", "llm"} else "auto"

    @staticmethod
    def _timeout_seconds() -> float:
        try:
            return max(1.0, min(90.0, float(os.environ.get("TINGDIAN_DIAGNOSIS_TIMEOUT_SECONDS", "45"))))
        except ValueError:
            return 45.0

    @staticmethod
    def _provider_config() -> dict | None:
        provider = EnrichmentService._active_llm_provider()
        if provider == "deepseek":
            api_key = os.environ.get("DEEPSEEK_API_KEY", "")
            base_url = os.environ.get("TINGDIAN_LLM_BASE_URL", "https://api.deepseek.com")
            model = os.environ.get("TINGDIAN_LLM_MODEL") or "deepseek-chat"
            label = "DeepSeek AI 诊断"
        elif provider == "openai":
            api_key = os.environ.get("OPENAI_API_KEY", "")
            base_url = os.environ.get("TINGDIAN_OPENAI_BASE_URL") or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1"
            model = os.environ.get("TINGDIAN_LLM_MODEL") or "gpt-4.1-mini"
            label = "OpenAI AI 诊断"
        else:
            return None
        if not api_key:
            return None
        return {
            "provider": provider,
            "api_key": api_key,
            "base_url": base_url,
            "model": model,
            "label": label,
            "identity": f"{provider}:{model}",
        }

    def _effective_config(self) -> dict | None:
        if self.llm_call is not None:
            name = self.provider_name or "custom"
            return {
                "provider": "custom",
                "api_key": "",
                "base_url": "",
                "model": name,
                "label": "AI 错因诊断" if name == "custom" else f"{name} AI 诊断",
                "identity": f"custom:{name}",
                "custom": True,
            }
        return self._provider_config()

    def _call_provider(self, config: dict, system: str, user: str) -> tuple[str, dict]:
        if self.llm_call is not None:
            response = self.llm_call(system, user)
            if isinstance(response, tuple) and len(response) == 2:
                raw, usage = response
                return raw, usage if isinstance(usage, dict) else {}
            return response, {}
        payload = {
            "model": config["model"],
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "response_format": {"type": "json_object"},
            "temperature": 0.05,
            "max_tokens": 520,
        }
        body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        last_error: Exception | None = None
        attempts = 2
        for attempt in range(attempts):
            request = urllib.request.Request(
                f"{config['base_url'].rstrip('/')}/chat/completions",
                data=body_bytes,
                headers={"Authorization": f"Bearer {config['api_key']}", "Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(request, timeout=self._timeout_seconds()) as response:
                    body = json.loads(response.read().decode("utf-8"))
                content = body.get("choices", [{}])[0].get("message", {}).get("content", "")
                return content, body.get("usage", {}) if isinstance(body.get("usage"), dict) else {}
            except urllib.error.HTTPError as exc:
                last_error = exc
                if exc.code not in {429, 500, 502, 503, 504} or attempt + 1 >= attempts:
                    raise
            except (socket.timeout, TimeoutError):
                raise
            except urllib.error.URLError as exc:
                last_error = exc
                if attempt + 1 >= attempts:
                    raise
            except OSError as exc:
                last_error = exc
                if attempt + 1 >= attempts:
                    raise
            time.sleep(0.6 * (attempt + 1))
        if last_error:
            raise last_error
        raise RuntimeError("llm_request_failed")

    @staticmethod
    def _parse_raw_response(raw: Any) -> tuple[Any, str | None]:
        if isinstance(raw, dict):
            return raw, None
        if isinstance(raw, list):
            return None, "invalid_schema"
        text = _strip_code_fence(str(raw or ""))
        if not text:
            return None, "empty_response"
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            return None, "invalid_json"
        return parsed, None

    @staticmethod
    def _context_key(context: dict) -> str:
        payload = json.dumps(_compact_context(context), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    @staticmethod
    def _meta(
        *,
        requested: str,
        provider_used: str,
        variant: str,
        config: dict | None,
        attempted: bool = False,
        schema_valid: bool | None = None,
        grounded: bool | None = None,
        verified: bool | None = None,
        fallback: bool = False,
        fallback_reason: str | None = None,
        cached: bool = False,
        latency_ms: float | None = None,
        evidence_quote: str | None = None,
        errors: list[str] | None = None,
        usage: dict | None = None,
        raw_code: str | None = None,
    ) -> dict:
        return {
            "requestedProvider": requested,
            "providerUsed": provider_used,
            "promptVariant": variant,
            "model": config.get("model") if config else None,
            "attempted": attempted,
            "schemaValid": schema_valid,
            "grounded": grounded,
            "verified": verified,
            "fallback": fallback,
            "fallbackReason": fallback_reason,
            "cached": cached,
            "latencyMs": latency_ms,
            "evidenceQuote": evidence_quote,
            "rawCode": raw_code,
            "verificationErrors": errors or [],
            "usage": usage or {},
        }

    @staticmethod
    def _rule_result(rule_result: dict, meta: dict, fallback_note: bool = False) -> dict:
        result = copy.deepcopy(rule_result)
        result["diagnosisMeta"] = meta
        if fallback_note:
            base_note = clean_text(result.get("providerNote"), 400)
            result["providerNote"] = "AI 诊断未通过校验或暂不可用，已回退本地规则引擎。" + base_note
        return result

    def diagnose(self, context: dict, rule_result: dict, *, use_llm: bool = True) -> dict:
        requested = self._requested_mode()
        variant = self.prompt_variant
        if not use_llm or requested == "rules":
            meta = self._meta(requested=requested, provider_used="rules", variant=variant, config=None)
            return self._rule_result(rule_result, meta)
        if self.respect_external_gate and not allow_external_ai():
            meta = self._meta(requested=requested, provider_used="rules", variant=variant, config=None)
            return self._rule_result(rule_result, meta)
        config = self._effective_config()
        if not config:
            meta = self._meta(requested=requested, provider_used="rules", variant=variant, config=None)
            return self._rule_result(rule_result, meta)

        cache_key = hashlib.sha256(
            json.dumps(
                {
                    "promptVersion": PROMPT_VERSION,
                    "variant": variant,
                    "provider": config["identity"],
                    "context": self._context_key(context),
                },
                ensure_ascii=False,
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()
        cached = self._cache_get(cache_key)
        if cached:
            diagnosis, cached_meta = cached
            cached_meta.update({"cached": True, "latencyMs": 0.0, "requestedProvider": requested})
            diagnosis["diagnosisMeta"] = cached_meta
            return diagnosis

        system, user = build_diagnosis_prompt(context, variant)
        started = time.perf_counter()
        raw_response: Any = None
        usage: dict = {}
        error_reason: str | None = None
        try:
            raw_response, usage = self._call_provider(config, system, user)
        except (socket.timeout, TimeoutError):
            error_reason = "timeout"
        except urllib.error.URLError as exc:
            reason = getattr(exc, "reason", None)
            error_reason = "timeout" if isinstance(reason, (socket.timeout, TimeoutError)) else f"llm_error:{type(exc).__name__}"
        except Exception as exc:
            error_reason = f"llm_error:{type(exc).__name__}"
        latency_ms = round((time.perf_counter() - started) * 1000, 1)

        parsed, parse_error = (None, error_reason) if error_reason else self._parse_raw_response(raw_response)
        verification = verify_diagnosis(parsed, context) if parsed is not None and not parse_error else {
            "schemaValid": False,
            "grounded": False,
            "verified": False,
            "errors": [parse_error] if parse_error else ["invalid_schema"],
            "code": None,
            "reason": None,
            "evidenceQuote": None,
            "evidenceSentenceIndex": None,
        }

        if not verification["verified"]:
            failure = parse_error or (verification["errors"][0] if verification["errors"] else "verification_failed")
            meta = self._meta(
                requested=requested,
                provider_used="rules",
                variant=variant,
                config=config,
                attempted=True,
                schema_valid=verification["schemaValid"],
                grounded=verification["grounded"],
                verified=False,
                fallback=True,
                fallback_reason=failure,
                latency_ms=latency_ms,
                evidence_quote=verification.get("evidenceQuote"),
                errors=verification["errors"],
                usage=usage,
                raw_code=verification.get("code"),
            )
            result = self._rule_result(rule_result, meta, fallback_note=True)
            self._cache_set(cache_key, result, meta)
            return result

        code = verification["code"]
        reason = verification["reason"]
        rule_primary = rule_result.get("primary") or {}
        fallback_dimension = context.get("questionDimension") or rule_primary.get("dimension")
        dimension = diagnosis_dimension(code, fallback_dimension)
        if code == rule_primary.get("code"):
            strength = {
                "evidenceStrength": rule_primary.get("evidenceStrength", "medium"),
                "evidenceLabel": rule_primary.get("evidenceLabel", "证据强度：中"),
            }
        else:
            strength = evidence_strength(2)
        primary = {
            "code": code,
            "label": diagnosis_label(code, context),
            "dimension": dimension,
            "reason": append_acoustic_evidence(reason, context.get("acousticEvidence")),
            **strength,
        }
        secondary = [
            item for item in (rule_result.get("secondary") or [])
            if isinstance(item, dict) and item.get("code") != code
        ][:2]
        evidence_index = int(context.get("evidenceSentenceIndex") or 0)
        material_id = clean_text(context.get("materialId"), 90)
        next_steps = build_diagnosis_next_steps(primary, evidence_index, material_id)
        meta = self._meta(
            requested=requested,
            provider_used="llm",
            variant=variant,
            config=config,
            attempted=True,
            schema_valid=True,
            grounded=True,
            verified=True,
            fallback=False,
            fallback_reason=None,
            latency_ms=latency_ms,
            evidence_quote=verification["evidenceQuote"],
            errors=[],
            usage=usage,
            raw_code=code,
        )
        result = {
            **copy.deepcopy(rule_result),
            "provider": "llm",
            "providerLabel": config["label"],
            "providerNote": "由 AI 从 9 类错因中选择，已校验理由逐字引用依据句；证据强度由服务端映射，不代表模型概率。",
            "primary": primary,
            "secondary": secondary,
            "nextSteps": next_steps,
            "summary": f"{primary['label']}：{primary['reason']}",
            "acousticEvidence": copy.deepcopy(context.get("acousticEvidence") or {"available": False}),
            "generatedAt": utc_iso(),
            "diagnosisMeta": meta,
        }
        self._cache_set(cache_key, result, meta)
        return result

