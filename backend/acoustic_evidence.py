from __future__ import annotations

import re
from typing import Any


WEAK_WORD_FORMS = {
    "a": "/ə/",
    "an": "/ən/",
    "and": "/ən/",
    "are": "/ər/",
    "as": "/əz/",
    "at": "/ət/",
    "can": "/kən/",
    "could": "/kəd/",
    "for": "/fər/",
    "from": "/frəm/",
    "had": "/əd/",
    "has": "/əz/",
    "have": "/əv/",
    "her": "/ər/",
    "him": "/ɪm/",
    "his": "/ɪz/",
    "of": "/əv/",
    "or": "/ər/",
    "some": "/səm/",
    "than": "/ðən/",
    "that": "/ðət/",
    "the": "/ðə/",
    "them": "/ðəm/",
    "to": "/tə/",
    "us": "/əs/",
    "was": "/wəz/",
    "were": "/wər/",
    "would": "/wəd/",
    "you": "/jə/",
    "your": "/jər/",
}

PAUSE_GAP_MS = 180.0


def _clean(value: Any, limit: int = 120) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()[:limit]


def normalize_word(value: Any) -> str:
    return re.sub(r"^[^a-z0-9']+|[^a-z0-9']+$", "", str(value or "").lower())


def _number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number == number else None


def _learner_has_signal(signals: dict | None) -> bool:
    if not isinstance(signals, dict):
        return False
    return any(int(signals.get(key) or 0) > 0 for key in ("stuckCount", "recallCount", "annotationFeedbackCount"))


def analyze_sentence_acoustic(sentence: dict, learner_signals: dict | None = None) -> dict:
    raw_words = [item for item in (sentence.get("words") or []) if isinstance(item, dict)]
    words = []
    for item in raw_words:
        start = _number(item.get("start"))
        end = _number(item.get("end"))
        word = _clean(item.get("word"), 80)
        normalized = _clean(item.get("normalized"), 80) or normalize_word(word)
        if start is None or end is None or not normalized:
            continue
        if end < start:
            start, end = end, start
        words.append(
            {
                "word": word,
                "normalized": normalized,
                "start": max(0.0, start),
                "end": max(0.0, end),
                "source": item.get("source") or "unknown",
                "alignment_provider": item.get("alignment_provider"),
            }
        )
    words.sort(key=lambda item: (item["start"], item["end"]))
    if not words:
        return {
            "available": False,
            "aligned": False,
            "reason": "no_word_timestamps",
            "evidenceLine": "",
            "clues": [],
            "weakWords": [],
            "gaps": [],
        }

    durations = [max(0.0, item["end"] - item["start"]) for item in words]
    content_durations = [
        duration for item, duration in zip(words, durations)
        if item["normalized"] not in WEAK_WORD_FORMS and duration > 0
    ]
    content_durations.sort()
    median_content = content_durations[len(content_durations) // 2] if content_durations else 0.0
    reduced_threshold = max(0.09, min(0.18, median_content * 0.55)) if median_content else 0.18

    annotations = [item for item in (sentence.get("annotations") or []) if isinstance(item, dict)]
    annotation_targets: dict[int, dict] = {}
    for annotation in annotations:
        annotation_type = _clean(annotation.get("type"), 40)
        if not any(token in annotation_type for token in ("弱读", "功能词")):
            continue
        title = _clean(annotation.get("title"), 80)
        right_side = title.split("+")[-1] if "+" in title else ""
        right_tokens = re.findall(r"[A-Za-z']+", right_side)
        target_norm = normalize_word(right_tokens[0]) if right_tokens else ""
        after_index = annotation.get("afterIndex")
        after_norm = normalize_word(annotation.get("after"))
        start_index = after_index + 1 if isinstance(after_index, int) and not isinstance(after_index, bool) else 0
        chosen = None
        if target_norm in WEAK_WORD_FORMS:
            ordered = list(range(max(0, start_index), len(words))) + list(range(0, max(0, start_index)))
            chosen = next((index for index in ordered if words[index]["normalized"] == target_norm), None)
        if chosen is None and isinstance(after_index, int) and not isinstance(after_index, bool):
            for index in range(max(0, after_index + 1), min(len(words), after_index + 3)):
                if words[index]["normalized"] in WEAK_WORD_FORMS:
                    chosen = index
                    break
        if chosen is None and after_norm:
            after_pos = next((index for index, item in enumerate(words) if item["normalized"] == after_norm), None)
            if after_pos is not None and after_pos + 1 < len(words) and words[after_pos + 1]["normalized"] in WEAK_WORD_FORMS:
                chosen = after_pos + 1
        if chosen is not None:
            annotation_targets[chosen] = annotation

    gaps = []
    for index in range(len(words) - 1):
        current, following = words[index], words[index + 1]
        gap_s = max(0.0, following["start"] - current["end"])
        gap_ms = round(gap_s * 1000, 1)
        if gap_ms >= 30:
            gaps.append(
                {
                    "leftWord": current["word"],
                    "rightWord": following["word"],
                    "leftIndex": index,
                    "rightIndex": index + 1,
                    "gapMs": gap_ms,
                    "at": round(following["start"], 3),
                }
            )
    gaps.sort(key=lambda item: item["gapMs"], reverse=True)

    weak_entries = []
    for index, (item, duration) in enumerate(zip(words, durations)):
        duration_ms = round(duration * 1000, 1)
        gap_after_ms = 0.0
        if index + 1 < len(words):
            gap_after_ms = round(max(0.0, words[index + 1]["start"] - item["end"]) * 1000, 1)
        annotation = annotation_targets.get(index)
        annotated_weak = annotation is not None
        weak_form = WEAK_WORD_FORMS.get(item["normalized"])
        if not weak_form:
            continue
        reduced = duration <= reduced_threshold
        weak_entries.append(
            {
                "index": index,
                "word": item["word"],
                "normalized": item["normalized"],
                "start": round(item["start"], 3),
                "end": round(item["end"], 3),
                "durationMs": duration_ms,
                "gapAfterMs": gap_after_ms,
                "weakForm": weak_form,
                "reduced": reduced,
                "annotated": annotated_weak,
                "annotationTitle": _clean(annotation.get("title"), 80) if annotation else None,
            }
        )

    reduced_weak = [item for item in weak_entries if item["reduced"]]
    focus_weak = min(reduced_weak, key=lambda entry: (entry["durationMs"], not entry["annotated"])) if reduced_weak else None
    if focus_weak is None:
        focus_weak = next((item for item in weak_entries if item["annotated"]), None)
    if focus_weak is None and weak_entries:
        focus_weak = min(weak_entries, key=lambda entry: entry["durationMs"])

    sentence_start = _number(sentence.get("start"))
    sentence_end = _number(sentence.get("end"))
    if sentence_start is None:
        sentence_start = words[0]["start"]
    if sentence_end is None:
        sentence_end = words[-1]["end"]
    sentence_start = max(0.0, min(float(sentence_start), words[0]["start"]))
    sentence_end = max(float(sentence_end), words[-1]["end"])
    span = max(0.05, sentence_end - sentence_start)
    speech_rate = round(len(words) / span, 2)
    learner_signal = _learner_has_signal(learner_signals)

    clues = []
    if focus_weak:
        clue = (
            f"“{focus_weak['word']}” 弱读成 {focus_weak['weakForm']}，"
            f"实测时长 {focus_weak['durationMs']:.0f}ms（{focus_weak['start']:.2f}–{focus_weak['end']:.2f}s）"
        )
        if focus_weak["gapAfterMs"] >= PAUSE_GAP_MS:
            clue += f"，后接 {focus_weak['gapAfterMs']:.0f}ms 停顿"
        clues.append(clue)
    if gaps and gaps[0]["gapMs"] >= PAUSE_GAP_MS:
        gap = gaps[0]
        clues.append(
            f"“{gap['leftWord']}” 与 “{gap['rightWord']}” 之间有 {gap['gapMs']:.0f}ms 停顿（{gap['at']:.2f}s）"
        )
    clues.append(f"该句 {len(words)} 词 / {span:.2f}s，语速 {speech_rate:.1f} 词/秒")

    if focus_weak:
        evidence_line = clues[0]
        if learner_signal:
            evidence_line += "，你没听出来"
        elif focus_weak["reduced"]:
            evidence_line += "，容易被当成背景音带过"
    elif gaps and gaps[0]["gapMs"] >= PAUSE_GAP_MS:
        gap = gaps[0]
        evidence_line = (
            f"“{gap['leftWord']}” 与 “{gap['rightWord']}” 之间有 {gap['gapMs']:.0f}ms 停顿"
            f"（{gap['at']:.2f}s），切分点容易漏听"
        )
    else:
        evidence_line = f"该句 {len(words)} 词 / {span:.2f}s，语速 {speech_rate:.1f} 词/秒，重读实词容易挤在一起"

    provider = next((item.get("alignment_provider") for item in words if item.get("alignment_provider")), None)
    if not provider:
        provider = "local-estimated" if all(item["source"] == "estimated" for item in words) else "asr-aligned"
    return {
        "available": True,
        "aligned": provider != "local-estimated" and all(item["source"] != "estimated" for item in words),
        "provider": provider,
        "sentenceIndex": sentence.get("index"),
        "sentenceStart": round(sentence_start, 3),
        "sentenceEnd": round(sentence_end, 3),
        "wordCount": len(words),
        "speechRateWps": speech_rate,
        "medianContentMs": round(median_content * 1000, 1),
        "maxGapMs": gaps[0]["gapMs"] if gaps else 0.0,
        "weakWords": weak_entries[:6],
        "gaps": gaps[:4],
        "focusWeakWord": focus_weak,
        "clues": clues,
        "evidenceLine": evidence_line,
    }


def build_acoustic_evidence(material: dict, sentence_index: int, learner_signals: dict | None = None) -> dict:
    sentences = material.get("sentences") or []
    sentence = next(
        (
            item for item in sentences
            if item.get("index") == sentence_index
        ),
        None,
    )
    if not isinstance(sentence, dict):
        return {
            "available": False,
            "aligned": False,
            "reason": "sentence_not_found",
            "evidenceLine": "",
            "clues": [],
            "weakWords": [],
            "gaps": [],
        }
    prepared = dict(sentence)
    if not prepared.get("words"):
        prepared["words"] = [
            word for word in (material.get("words") or [])
            if word.get("sentence_index") == sentence_index
        ]
    result = analyze_sentence_acoustic(prepared, learner_signals=learner_signals)
    result["materialId"] = material.get("id")
    result["audioUrl"] = material.get("audio_url")
    return result


def append_acoustic_evidence(reason: str, acoustic: dict | None) -> str:
    raw = _clean(reason, 500).strip()
    if not isinstance(acoustic, dict) or not acoustic.get("available") or not acoustic.get("evidenceLine"):
        return raw
    if "声学证据：" in raw:
        return raw
    base = raw.rstrip("。 ")
    return f"{base}。声学证据：{acoustic['evidenceLine']}。" if base else f"声学证据：{acoustic['evidenceLine']}。"

