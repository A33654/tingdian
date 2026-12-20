from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Any

from .diagnosis_ai import DIAGNOSIS_CODES


UTC = timezone.utc

CODE_PRACTICE = {
    "exact_word_trap": {
        "focus": "原词干扰",
        "title": "针对「原词干扰」练 1 道同类题",
        "target_step": 2,
        "estimated_minutes": 4,
    },
    "option_trap": {
        "focus": "逻辑陷阱",
        "title": "针对「逻辑陷阱」练 1 道同类题",
        "target_step": 2,
        "estimated_minutes": 4,
    },
    "synonym_miss": {
        "focus": "同义替换",
        "title": "针对「同义替换」练 1 道同类题",
        "target_step": 2,
        "estimated_minutes": 4,
    },
    "number_confusion": {
        "focus": "数字信息",
        "title": "针对「数字信息」练 1 道同类题",
        "target_step": 2,
        "estimated_minutes": 4,
    },
    "main_idea_miss": {
        "focus": "主旨归纳",
        "title": "针对「主旨归纳」练 1 道同类题",
        "target_step": 2,
        "estimated_minutes": 4,
    },
    "scene_vocab_miss": {
        "focus": "场景词汇",
        "title": "针对「场景词汇」练 1 道同类题",
        "target_step": 2,
        "estimated_minutes": 4,
    },
    "information_miss": {
        "focus": "信息定位",
        "title": "针对「信息定位」练 1 道同类题",
        "target_step": 2,
        "estimated_minutes": 4,
    },
    "phonetic_linking": {
        "focus": "连读弱读",
        "title": "复练 1 句「连读弱读」",
        "target_step": 3,
        "estimated_minutes": 4,
    },
    "phonetic_stream": {
        "focus": "语速与信息流",
        "title": "跟读 1 句「语速与信息流」",
        "target_step": 4,
        "estimated_minutes": 4,
    },
}


def _clean(value: Any, limit: int = 240) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()[:limit]


def _parse_time(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def classify_question_dimension(question: dict) -> str:
    question_type = _clean(question.get("questionType") or question.get("type") or question.get("question_type"), 80).lower()
    stem = _clean(question.get("stem"), 240).lower()
    options = " ".join(_clean(item, 90) for item in question.get("options", []) if isinstance(item, str))
    if any(token in question_type for token in ("数字", "时间", "频率", "价格")) or re.search(
        r"\b(how many|how much|how often|when|what time|percent|minutes?)\b", stem
    ):
        return "number"
    if (
        any(token in question_type for token in ("主旨", "话题", "主题"))
        or ("目的" in question_type and "细节" not in question_type)
        or any(token in stem for token in ("mainly", "main purpose", "purpose of"))
    ):
        return "main_idea"
    if any(token in question_type for token in ("推断", "态度", "建议", "行动", "观点")) or any(
        token in stem for token in ("suggest", "probably do", "attitude", "infer", "plan to", "intend to", "going to")
    ):
        return "inference"
    if any(token in question_type for token in ("词义", "场景")) or re.search(r"\b(mean|meaning|refer to)\b", stem):
        return "scene_vocab"
    if re.search(r"\b\d+\b", options):
        return "number"
    return "detail"


def diagnosis_code_for_event(event: dict) -> str | None:
    explicit = _clean(event.get("code"), 50).lower()
    if explicit in DIAGNOSIS_CODES:
        return explicit
    label = _clean(event.get("label"), 120).lower()
    reason = _clean(event.get("reason"), 300).lower()
    combined = f"{label} {reason}"
    if "原词" in combined:
        return "exact_word_trap"
    if "同义" in combined or "同义替换" in combined:
        return "synonym_miss"
    if "数字" in combined and "数字偷换" not in label:
        return "number_confusion"
    if "连读" in label or "弱读" in label:
        return "phonetic_linking"
    if "语速" in label or "信息流" in label or "信息处理" in label:
        return "phonetic_stream"
    if "主旨" in label:
        return "main_idea_miss"
    if "场景词汇" in label:
        return "scene_vocab_miss"
    if "信息遗漏" in label or "细节未定位" in label:
        return "information_miss"
    if "审题陷阱" in label:
        return "option_trap"
    dimension = _clean(event.get("dimension"), 30)
    return {
        "number": "number_confusion",
        "phonetic": "phonetic_stream",
        "main_idea": "main_idea_miss",
        "scene_vocab": "scene_vocab_miss",
        "inference": "option_trap",
        "detail": "information_miss",
    }.get(dimension)


def latest_diagnosis_focus(events: list[dict], *, focus_days: int = 14, now: datetime | None = None) -> dict | None:
    current = now or datetime.now(UTC)
    cutoff = current - timedelta(days=max(1, int(focus_days)))
    diagnoses = []
    for event in events:
        if event.get("type") != "diagnosis":
            continue
        event_time = _parse_time(event.get("timestamp"))
        if event_time is not None and event_time < cutoff:
            continue
        code = diagnosis_code_for_event(event)
        if not code:
            continue
        diagnoses.append((event_time or datetime.min.replace(tzinfo=UTC), str(event.get("id") or ""), event, code))
    if not diagnoses:
        return None
    diagnoses.sort(key=lambda item: (item[0], item[1]))
    _, _, event, code = diagnoses[-1]
    info = DIAGNOSIS_CODES[code]
    material_id = _clean(event.get("groupId") or event.get("materialId") or event.get("paperId"), 90)
    sentence_index = event.get("sentenceIndex")
    if sentence_index is None:
        sentence_index = event.get("evidence")
    return {
        "code": code,
        "label": _clean(event.get("label"), 120) or info["label"],
        "dimension": _clean(event.get("dimension"), 30) or info["dimension"],
        "providerUsed": _clean(event.get("providerUsed"), 30).lower() or "rules",
        "fallback": event.get("fallback") is True or str(event.get("fallback")).strip().lower() in {"1", "true", "yes"},
        "sourceMaterialId": material_id or None,
        "sourceQuestionId": _clean(event.get("questionId"), 90) or None,
        "sourceQuestionNumber": event.get("questionNumber"),
        "sourceSentenceIndex": sentence_index if isinstance(sentence_index, int) and not isinstance(sentence_index, bool) else None,
        "sourceEventId": _clean(event.get("id"), 90) or None,
        "diagnosedAt": event.get("timestamp"),
    }


def _score_question(code: str, question: dict, material: dict, sentence: dict) -> int:
    dimension = classify_question_dimension(question)
    traps = [str(item) for item in question.get("traps", []) if item]
    replacements = question.get("replacements") or []
    annotations = sentence.get("annotations") or []
    question_type = _clean(question.get("type") or question.get("question_type"), 80).lower()
    stem = _clean(question.get("stem"), 240).lower()
    score = 0
    if code == "exact_word_trap":
        if "原词陷阱" in traps:
            score += 12
        elif traps:
            score += 3
        if dimension in {"inference", "detail"}:
            score += 2
    elif code == "option_trap":
        if traps:
            score += 10
            if any(item in traps for item in ("因果倒置", "范围扩大", "无中生有", "行动错位")):
                score += 3
        if dimension in {"inference", "detail"}:
            score += 2
    elif code == "synonym_miss":
        if replacements:
            score += 10
        if dimension in {"detail", "inference"}:
            score += 2
    elif code == "number_confusion":
        if dimension == "number":
            score += 12
        if "数字偷换" in traps:
            score += 6
        if any(token in question_type for token in ("数字", "时间", "频率", "价格")):
            score += 4
    elif code == "main_idea_miss":
        if dimension == "main_idea":
            score += 14
        if any(token in stem for token in ("mainly", "main purpose", "purpose of")):
            score += 6
    elif code == "scene_vocab_miss":
        if dimension == "scene_vocab":
            score += 14
        if sentence.get("vocab"):
            score += 4
        if any(token in _clean(material.get("category"), 80).lower() for token in ("ielts", "场景", "校园", "生活")):
            score += 2
    elif code == "information_miss":
        if dimension == "detail":
            score += 6
        if replacements:
            score += 2
    elif code == "phonetic_linking":
        if annotations:
            score += 12
            if any(any(token in _clean(item.get("type"), 40) for token in ("连读", "弱读", "失去爆破", "同化")) for item in annotations if isinstance(item, dict)):
                score += 4
    elif code == "phonetic_stream":
        words = re.findall(r"[A-Za-z']+", sentence.get("text", ""))
        if len(words) >= 12:
            score += 6
        if annotations:
            score += 2
        if dimension == "detail":
            score += 1
    return score


def select_target_practice(focus: dict, store: Any) -> dict | None:
    code = focus.get("code")
    if code not in CODE_PRACTICE:
        return None
    source_material_id = focus.get("sourceMaterialId")
    source_question_id = focus.get("sourceQuestionId")
    best: tuple[int, int, int, dict, dict, dict] | None = None
    for material_index, summary in enumerate(store.list_materials()):
        if summary.get("source") != "library" or int(summary.get("question_count") or 0) <= 0:
            continue
        material_id = summary.get("id")
        try:
            material = store.get_material(material_id)
        except Exception:
            continue
        sentences = material.get("sentences") or []
        for question_index, question in enumerate(material.get("questions") or []):
            evidence_index = question.get("evidence", 0)
            if isinstance(evidence_index, bool) or not isinstance(evidence_index, int):
                evidence_index = 0
            if evidence_index < 0 or evidence_index >= len(sentences):
                evidence_index = 0
            sentence = sentences[evidence_index] if sentences else {}
            score = _score_question(code, question, material, sentence)
            if material_id != source_material_id:
                score += 5
            elif question.get("id") == source_question_id:
                score -= 25
            candidate = (score, -material_index, -question_index, material, question, sentence)
            if best is None or candidate[:3] > best[:3]:
                best = candidate
    if best is None:
        return None
    _, _, _, material, question, sentence = best
    evidence_index = question.get("evidence", 0)
    sentences = material.get("sentences") or []
    if not isinstance(evidence_index, int) or isinstance(evidence_index, bool) or not 0 <= evidence_index < len(sentences):
        evidence_index = 0 if sentences else None
    question_number = question.get("number")
    if question_number is None:
        for index, item in enumerate(material.get("questions") or [], start=1):
            if item is question:
                question_number = index
                break
    return {
        "materialId": material.get("id"),
        "materialTitle": _clean(material.get("title"), 120),
        "questionId": _clean(question.get("id"), 90) or None,
        "questionNumber": question_number,
        "questionStem": _clean(question.get("stem"), 240),
        "sentenceIndex": evidence_index,
        "evidenceText": _clean(sentence.get("text"), 300),
        "questionType": _clean(question.get("type") or question.get("question_type"), 80),
    }


def build_adaptive_task(focus: dict | None, target: dict | None) -> dict | None:
    if not focus or not target:
        return None
    code = focus["code"]
    practice = CODE_PRACTICE.get(code)
    if not practice:
        return None
    number = target.get("questionNumber")
    question_ref = f"第 {number} 题" if number is not None else "同类题"
    return {
        "id": f"targeted_practice_{code}",
        "kind": "targeted_practice",
        "title": practice["title"],
        "subtitle": f"最近错因：{focus['label']} · 推荐 {target['materialTitle']} {question_ref}",
        "targetStep": practice["target_step"],
        "materialId": target["materialId"],
        "sentenceIndex": target.get("sentenceIndex"),
        "questionId": target.get("questionId"),
        "questionNumber": target.get("questionNumber"),
        "targetErrorCode": code,
        "diagnosisLabel": focus["label"],
        "sourceMaterialId": focus.get("sourceMaterialId"),
        "sourceQuestionId": focus.get("sourceQuestionId"),
        "progress": 0,
        "target": 1,
        "completed": False,
        "estimatedMinutes": practice["estimated_minutes"],
        "reason": f"最近诊断的主要错因是「{focus['label']}」，明日用同考法的新题迁移巩固，避免只记住原题答案。",
    }


def build_adaptive_bundle(events: list[dict], store: Any, *, focus_days: int = 14) -> dict:
    focus = latest_diagnosis_focus(events, focus_days=focus_days)
    target = select_target_practice(focus, store) if focus else None
    task = build_adaptive_task(focus, target)
    return {"focus": focus, "target": target, "task": task}

