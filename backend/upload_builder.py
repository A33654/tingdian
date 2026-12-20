from __future__ import annotations

import math
import re


WEAK_WORDS = {
    "a",
    "and",
    "as",
    "at",
    "can",
    "for",
    "from",
    "of",
    "that",
    "the",
    "to",
    "was",
    "were",
}
H_WORDS = {"he", "her", "him", "his"}
VOWEL_START = re.compile(r"^[aeiou]", re.IGNORECASE)
CONSONANT_END = re.compile(r"[bcdfghjklmnpqrstvwxyz]$", re.IGNORECASE)


def split_transcript(text: str) -> list[str]:
    normalized = text.replace("\r", "").strip()
    lines = [line.strip() for line in re.split(r"\n+", normalized) if line.strip()]
    pieces: list[str] = []
    for line in lines:
        if len(line) < 45:
            pieces.append(line)
            continue
        matches = re.findall(r"[^.!?。！？]+[.!?。！？]?", line)
        pieces.extend(item.strip() for item in matches if len(item.strip()) > 2)
    return pieces or ([normalized] if normalized else [])


def clean_word(token: str) -> str:
    return re.sub(r"^[^a-z']+|[^a-z']+$", "", token.lower())


def build_sentences(texts: list[str], duration: float) -> list[dict]:
    duration = max(2.0, float(duration))
    count = len(texts)
    gap = min(0.35, duration * 0.04 / (count - 1)) if count > 1 else 0.0
    cursor = min(0.08, max(0.0, duration * 0.01))
    usable = max(0.8, duration - cursor - 0.12 - gap * (count - 1))
    weights = [max(18, len(re.sub(r"\W", "", text))) for text in texts]
    total_weight = sum(weights)

    sentences: list[dict] = []
    for index, text in enumerate(texts):
        span = weights[index] / total_weight * usable
        start = cursor
        end = min(duration, start + span)
        cursor = end + gap
        tokens = [clean_word(token) for token in text.split()]
        tokens = [token for token in tokens if token]
        annotations = detect_rule_annotations(tokens, index)
        sentences.append(
            {
                "id": f"S{index + 1:02d}",
                "index": index,
                "text": text,
                "start": round(start, 2),
                "end": round(max(end, start + 0.1), 2),
                "ipa": "音标将在离线强制对齐与发音词典处理后补全。",
                "syllables": tokens[:10],
                "stress": [],
                "soundPoints": [
                    "后端已扫描相邻词边界，优先提示辅元连读、功能词弱读、h 脱落和常见缩读。",
                    "上传材料采用浏览器上报的时长估算句界；接入强制对齐服务后可获得精确词级时间戳。",
                ],
                "contrast": {
                    "heard": "按单词逐个清楚的读法",
                    "actual": "以音频中实际发生的弱读、连读和失去爆破为准",
                },
                "annotations": annotations,
                "vocab": [],
            }
        )
    return sentences


def detect_rule_annotations(tokens: list[str], sentence_index: int) -> list[dict]:
    results: list[dict] = []
    used: set[int] = set()
    for index in range(len(tokens) - 1):
        if len(results) >= 5:
            break
        if index in used:
            continue
        left = tokens[index]
        right = tokens[index + 1]
        if not left or not right:
            continue

        item: dict | None = None
        if left == "going" and right == "to":
            item = {
                "title": "going + to",
                "type": "缩读与同化",
                "desc": "going to 在口语里常压缩成一个更短的双音节形式。",
                "sound": "/ˈɡoʊɪŋ tə/ → 接近 /ˈɡɔnə/",
            }
        elif CONSONANT_END.search(left) and right in H_WORDS:
            item = {
                "title": f"{left} + {right}",
                "type": "h 音脱落",
                "desc": f"{right} 开头的 /h/ 在快速口语中常变弱，和前面的辅音黏在一起。",
                "sound": f"{left} + {right} → 去掉 /h/ 后连读",
            }
        elif CONSONANT_END.search(left) and VOWEL_START.search(right):
            item = {
                "title": f"{left} + {right}",
                "type": "辅音+元音连读",
                "desc": f"{left} 的词尾辅音接到 {right} 的开头元音上，两个词之间不留停顿。",
                "sound": f"{left} / {right} → 词尾辅音滑动到下一词",
            }
        elif right in WEAK_WORDS:
            item = {
                "title": f"{left} + {right}",
                "type": "功能词弱读",
                "desc": f"{right} 是常见功能词，在自然语流里通常轻读，元音中心化。",
                "sound": f"{right} 弱化为 /ə/ 或 /ɪ/",
            }

        if item:
            used.update({index, index + 1})
            results.append(
                {
                    **item,
                    "id": f"upload-{sentence_index}-{len(results)}",
                    "uid": f"upload-{sentence_index}:{len(results)}",
                    "after": left,
                    "afterIndex": index,
                }
            )
    return results


def parse_questions(text: str, sentence_count: int) -> list[dict]:
    questions: list[dict] = []
    for line in re.split(r"\n+", text or ""):
        parts = [part.strip() for part in line.split("|")]
        if len(parts) < 7 or not parts[0]:
            continue
        answer = "ABCD".find(parts[5].upper())
        try:
            evidence = int(parts[6]) - 1
        except ValueError:
            continue
        if answer < 0 or sentence_count <= 0:
            continue
        evidence = max(0, min(sentence_count - 1, evidence))
        options = [re.sub(r"^[A-D][.、:\s]+", "", option, flags=re.IGNORECASE) for option in parts[1:5]]
        questions.append(
            {
                "id": f"upload-q{len(questions) + 1}",
                "type": "上传题目",
                "stem": parts[0],
                "options": options,
                "answer": answer,
                "evidence": evidence,
                "explanation": "请结合依据句核对答案；接入大模型后可进一步生成题干、选项与原文的替换解释。",
                "replacements": [],
                "signals": [],
            }
        )
    return questions


def normalize_duration(value: str | float) -> float:
    try:
        duration = float(value)
    except (TypeError, ValueError):
        duration = 60.0
    if not math.isfinite(duration) or duration <= 0:
        duration = 60.0
    return min(duration, 24 * 60 * 60)
