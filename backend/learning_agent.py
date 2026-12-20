from __future__ import annotations

import json
import gzip
import math
import os
import re
import secrets
import shutil
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .acoustic_evidence import append_acoustic_evidence, build_acoustic_evidence
from .adaptive_practice import build_adaptive_bundle
from .diagnosis_ai import DIAGNOSIS_CODES, DiagnosisAI, build_diagnosis_next_steps
from .materials import MaterialError, MaterialStore


UTC = timezone.utc
EVENT_FIELDS = {
    "type",
    "materialId",
    "groupId",
    "paperId",
    "step",
    "questionId",
    "questionNumber",
    "questionType",
    "dimension",
    "selected",
    "answer",
    "correct",
    "stem",
    "options",
    "evidence",
    "evidenceText",
    "sentenceIndex",
    "sentenceText",
    "stage",
    "speed",
    "action",
    "label",
    "result",
    "cardId",
    "annotationUid",
    "reason",
    "code",
    "providerUsed",
    "fallback",
    "phase",
    "score",
    "total",
    "correctCount",
    "percentage",
}

DIMENSIONS = {
    "main_idea": "主旨理解",
    "detail": "细节捕捉",
    "inference": "推断判断",
    "number": "数字信息",
    "scene_vocab": "场景词汇",
    "phonetic": "语音辨识",
}

REVIEW_INTERVALS_SECONDS = [0, 1 * 86400, 3 * 86400, 7 * 86400, 15 * 86400, 30 * 86400]


def evidence_strength(score: int) -> dict:
    if score >= 3:
        return {"evidenceStrength": "high", "evidenceLabel": "证据强度：强"}
    if score == 2:
        return {"evidenceStrength": "medium", "evidenceLabel": "证据强度：中"}
    return {"evidenceStrength": "low", "evidenceLabel": "证据强度：弱"}


def utc_now() -> datetime:
    return datetime.now(UTC)


def utc_iso(value: datetime | None = None) -> str:
    return (value or utc_now()).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def clean_text(value: Any, limit: int = 300) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()[:limit]


def safe_number(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number == number else None


class LearningService:
    def __init__(self, store: MaterialStore):
        self.store = store
        self.events_path = self.store.data_dir / "events.jsonl"
        self.archive_dir = self.store.data_dir / "event_archive"
        self.review_path = self.store.data_dir / "review_cards.json"
        self._lock = threading.RLock()
        self.events_path.parent.mkdir(parents=True, exist_ok=True)
        self.archive_dir.mkdir(parents=True, exist_ok=True)
        self.max_event_lines = self._env_int("TINGDIAN_EVENT_MAX_LINES", 5000, 5)
        self.max_archives = self._env_int("TINGDIAN_EVENT_MAX_ARCHIVES", 12, 1)
        self.profile_window_days = self._env_int("TINGDIAN_PROFILE_WINDOW_DAYS", 90, 1)
        self.diagnosis_focus_days = self._env_int("TINGDIAN_DIAGNOSIS_FOCUS_DAYS", 14, 1)
        try:
            self.timezone_offset_minutes = int(os.environ.get("TINGDIAN_TIMEZONE_OFFSET_MINUTES", "480"))
        except ValueError:
            self.timezone_offset_minutes = 480
        if not self.events_path.exists():
            self.events_path.touch()
        self._event_count = self._count_event_lines()
        if not self.review_path.exists():
            self._atomic_write_json(self.review_path, [])
        from .planning import PlanningAgent

        self.planner = PlanningAgent(self.store.data_dir / "plans.json")
        self.diagnosis_ai = DiagnosisAI(self.store.data_dir / "diagnosis_cache.json")

    @staticmethod
    def _env_int(name: str, default: int, minimum: int) -> int:
        try:
            return max(minimum, int(os.environ.get(name, str(default))))
        except ValueError:
            return default

    def _count_event_lines(self) -> int:
        try:
            with self.events_path.open("r", encoding="utf-8") as handle:
                return sum(1 for line in handle if line.strip())
        except OSError:
            return 0

    def _rotate_events_locked(self) -> None:
        if not self.events_path.exists() or self.events_path.stat().st_size == 0:
            self._event_count = 0
            return
        stamp = utc_now().strftime("%Y%m%d-%H%M%S")
        archive_path = self.archive_dir / f"events-{stamp}-{secrets.token_hex(2)}.jsonl.gz"
        with self.events_path.open("rb") as source, gzip.open(archive_path, "wb", compresslevel=6) as target:
            shutil.copyfileobj(source, target, length=64 * 1024)
        self.events_path.write_text("", encoding="utf-8")
        self._event_count = 0
        archives = sorted(self.archive_dir.glob("events-*.jsonl.gz"), key=lambda path: path.name)
        for old in archives[:-self.max_archives]:
            try:
                old.unlink()
            except OSError:
                pass

    def _atomic_write_json(self, path: Path, value: Any) -> None:
        fd, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(value, handle, ensure_ascii=False, indent=2)
            os.replace(temporary_name, path)
        except Exception:
            try:
                os.unlink(temporary_name)
            except OSError:
                pass
            raise

    def _read_review_cards(self) -> list[dict]:
        try:
            payload = json.loads(self.review_path.read_text(encoding="utf-8"))
            return payload if isinstance(payload, list) else []
        except (OSError, json.JSONDecodeError):
            return []

    def append_event(self, payload: dict, user_id: str = "local", event_time: datetime | None = None) -> dict:
        if not isinstance(payload, dict):
            raise MaterialError("事件内容必须是对象")
        event_type = clean_text(payload.get("type"), 40).lower()
        if not event_type or not re.fullmatch(r"[a-z][a-z0-9_]*", event_type):
            raise MaterialError("事件类型不正确")
        event = {
            key: payload.get(key)
            for key in EVENT_FIELDS
            if key in payload
        }
        event["type"] = event_type
        event["userId"] = clean_text(user_id or "local", 90)
        event["id"] = f"evt-{int(time.time() * 1000)}-{secrets.token_hex(3)}"
        event["timestamp"] = utc_iso(event_time)
        if isinstance(event.get("options"), list):
            event["options"] = [clean_text(option, 180) for option in event["options"][:4]]
        if "providerUsed" in event:
            event["providerUsed"] = clean_text(event.get("providerUsed"), 30) or "rules"
        if "fallback" in event:
            raw_fallback = event.get("fallback")
            event["fallback"] = raw_fallback is True or str(raw_fallback).strip().lower() in {"1", "true", "yes"}
        for key in ("materialId", "groupId", "paperId", "questionId", "cardId"):
            if key in event and event[key] is not None:
                event[key] = clean_text(event[key], 90)
        line = json.dumps(event, ensure_ascii=False, separators=(",", ":"))
        if len(line.encode("utf-8")) > 24 * 1024:
            raise MaterialError("单条事件过大")
        with self._lock:
            if self._event_count >= self.max_event_lines:
                self._rotate_events_locked()
            with self.events_path.open("a", encoding="utf-8") as handle:
                handle.write(line + "\n")
                handle.flush()
            self._event_count += 1
            if event_type == "answer" and event.get("correct") is False:
                self._upsert_review_card(event, user_id=event["userId"])
        return event

    def list_events(
        self,
        *,
        material_id: str | None = None,
        event_type: str | None = None,
        user_id: str | None = None,
        limit: int = 1000,
         ascending: bool = True,
        include_archived: bool = False,
        since: datetime | None = None,
    ) -> list[dict]:
        events: list[dict] = []
        archive_paths: list[Path] = []
        if include_archived:
            archive_paths = sorted(self.archive_dir.glob("events-*.jsonl.gz"), key=lambda path: path.name)
            if since is not None:
                filtered_paths = []
                for path in archive_paths:
                    match = re.match(r"events-(\d{8})-(\d{6})-", path.name)
                    if match:
                        try:
                            archive_time = datetime.strptime(
                                match.group(1) + match.group(2), "%Y%m%d%H%M%S"
                            ).replace(tzinfo=UTC)
                            if archive_time < since:
                                continue
                        except ValueError:
                            pass
                    filtered_paths.append(path)
                archive_paths = filtered_paths

        def extend_from_lines(lines):
            for line in lines:
                if not line.strip():
                    continue
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if material_id and event.get("materialId") != material_id and event.get("groupId") != material_id and event.get("paperId") != material_id:
                    continue
                if event_type and event.get("type") != event_type:
                    continue
                if user_id is not None and event.get("userId", "local") != user_id:
                    continue
                if since is not None:
                    event_time = parse_iso(event.get("timestamp"))
                    if event_time is None or event_time < since:
                        continue
                events.append(event)

        for archive_path in archive_paths:
            try:
                with gzip.open(archive_path, "rt", encoding="utf-8", errors="ignore") as handle:
                    extend_from_lines(handle)
            except OSError:
                continue
        with self._lock:
            try:
                active_lines = self.events_path.read_text(encoding="utf-8").splitlines()
            except OSError:
                active_lines = []
        extend_from_lines(active_lines)
        events.sort(key=lambda event: (event.get("timestamp", ""), event.get("id", "")))
        max_events = self.max_event_lines * (self.max_archives + 1)
        limit = max(1, min(int(limit or 1000), max_events))
        events = events[-limit:]
        return events if ascending else list(reversed(events))

    def _upsert_review_card(self, event: dict, user_id: str = "local") -> dict | None:
        question_id = clean_text(event.get("questionId"), 90)
        if not question_id and event.get("questionNumber") is not None:
            question_id = f"number:{clean_text(event.get('questionNumber'), 20)}"
        material_id = event.get("groupId") or event.get("materialId") or event.get("paperId")
        if not question_id or not material_id:
            return None
        user_id = clean_text(user_id or "local", 90)
        card_id = f"{user_id}:{material_id}:{question_id}"
        now = utc_now()
        with self._lock:
            cards = self._read_review_cards()
            card = next((item for item in cards if item.get("id") == card_id), None)
            if card is None:
                card = {
                    "id": card_id,
                    "userId": user_id,
                    "materialId": material_id,
                    "paperId": event.get("paperId"),
                    "questionId": question_id,
                    "questionNumber": event.get("questionNumber"),
                    "questionType": clean_text(event.get("questionType"), 80),
                    "dimension": event.get("dimension") or self.classify_dimension(event),
                    "stem": clean_text(event.get("stem"), 400),
                    "options": event.get("options") if isinstance(event.get("options"), list) else [],
                    "answer": event.get("answer"),
                    "selected": event.get("selected"),
                    "evidence": event.get("evidence"),
                    "evidenceText": clean_text(event.get("evidenceText"), 500),
                    "intervalIndex": 0,
                    "dueAt": utc_iso(now),
                    "createdAt": utc_iso(now),
                    "lastReviewedAt": None,
                    "lastWrongAt": utc_iso(now),
                    "wrongCount": 1,
                    "reviewCount": 0,
                    "lapses": 0,
                }
                cards.append(card)
            else:
                card["selected"] = event.get("selected")
                card["lastWrongAt"] = utc_iso(now)
                card["wrongCount"] = int(card.get("wrongCount", 0)) + 1
                if not card.get("dueAt"):
                    card["dueAt"] = utc_iso(now)
            self._atomic_write_json(self.review_path, cards)
            return card

    def review_card(self, card_id: str, result: str, user_id: str | None = None) -> dict:
        result = result if result in {"know", "again"} else "again"
        now = utc_now()
        with self._lock:
            cards = self._read_review_cards()
            card = next((item for item in cards if item.get("id") == card_id), None)
            if not card or (user_id is not None and card.get("userId", "local") != user_id):
                raise MaterialError("找不到这张错题复习卡")
            index = int(card.get("intervalIndex", 0))
            if result == "know":
                index = min(len(REVIEW_INTERVALS_SECONDS) - 1, index + 1)
                due = now + timedelta(seconds=REVIEW_INTERVALS_SECONDS[index])
            else:
                index = 0
                card["lapses"] = int(card.get("lapses", 0)) + 1
                due = now + timedelta(minutes=10)
            card["intervalIndex"] = index
            card["dueAt"] = utc_iso(due)
            card["lastReviewedAt"] = utc_iso(now)
            card["reviewCount"] = int(card.get("reviewCount", 0)) + 1
            card["lastResult"] = result
            self._atomic_write_json(self.review_path, cards)
        self.append_event(
            {
                "type": "flashcard_review",
                "materialId": card.get("materialId"),
                "groupId": card.get("materialId"),
                "paperId": card.get("paperId"),
                "cardId": card_id,
                "questionId": card.get("questionId"),
                "questionType": card.get("questionType"),
                "dimension": "scene_vocab" if card.get("dimension") == "scene_vocab" else card.get("dimension"),
                "correct": result == "know",
                "result": result,
            },
            user_id=card.get("userId", "local"),
        )
        return {**card, "nextInterval": self._human_interval(card)}

    def _human_interval(self, card: dict) -> str:
        due = parse_iso(card.get("dueAt"))
        if not due:
            return "现在"
        delta = int((due - utc_now()).total_seconds())
        if delta <= 60:
            return "现在"
        if delta < 3500:
            return f"{max(1, math.ceil(delta / 60))} 分钟后"
        if delta < 23 * 3600:
            return f"{max(1, math.ceil(delta / 3600))} 小时后"
        return f"{max(1, math.ceil(delta / 86400))} 天后"

    @staticmethod
    def classify_dimension(event: dict) -> str:
        explicit = clean_text(event.get("dimension"), 30)
        if explicit in DIMENSIONS:
            return explicit
        question_type = clean_text(event.get("questionType"), 80).lower()
        stem = clean_text(event.get("stem"), 200).lower()
        options = " ".join(clean_text(item, 80) for item in event.get("options", []) if isinstance(event.get("options"), list))
        if any(token in question_type for token in ("数字", "时间", "频率", "价格")) or re.search(r"\b(how many|how much|how often|when|what time|percent|minutes?)\b", stem):
            return "number"
        if (
            any(token in question_type for token in ("主旨", "话题", "主题"))
            or ("目的" in question_type and "细节" not in question_type)
            or any(token in stem for token in ("mainly", "main purpose", "purpose of"))
        ):
            return "main_idea"
        if any(token in question_type for token in ("推断", "态度", "建议", "行动", "观点")) or any(token in stem for token in ("suggest", "probably do", "attitude", "infer", "plan to", "intend to", "going to")):
            return "inference"
        if any(token in question_type for token in ("词义", "场景")) or re.search(r"\b(mean|meaning|refer to)\b", stem):
            return "scene_vocab"
        if re.search(r"\b\d+\b", options):
            return "number"
        return "detail"

    @staticmethod
    def event_key(event: dict) -> tuple[str, str] | None:
        """Stable join key for answer/diagnosis events across practice and exam mode."""
        group_id = clean_text(event.get("groupId") or event.get("materialId") or event.get("paperId"), 90)
        question_id = clean_text(event.get("questionId"), 90)
        if not question_id and event.get("questionNumber") is not None:
            question_id = f"number:{clean_text(event.get('questionNumber'), 20)}"
        if not group_id or not question_id:
            return None
        return group_id, question_id

    @staticmethod
    def event_keys(event: dict) -> set[tuple[str, str]]:
        """Return both id and number keys so partial events can still join."""
        group_id = clean_text(event.get("groupId") or event.get("materialId") or event.get("paperId"), 90)
        if not group_id:
            return set()
        keys: set[tuple[str, str]] = set()
        question_id = clean_text(event.get("questionId"), 90)
        if question_id:
            keys.add((group_id, question_id))
        if event.get("questionNumber") is not None:
            number = clean_text(event.get("questionNumber"), 20)
            if number:
                keys.add((group_id, f"number:{number}"))
        return keys

    def diagnose_bundle(self, payload: dict, user_id: str = "local") -> tuple[dict, dict]:
        material_id = clean_text(payload.get("groupId") or payload.get("materialId"), 90)
        if not material_id:
            raise MaterialError("缺少材料标识")
        material = self.store.get_material(material_id, user_id=user_id)
        question_id = clean_text(payload.get("questionId"), 90)
        question = next((item for item in material.get("questions", []) if str(item.get("id")) == question_id), None)
        if not question:
            # Fall back to question number/index for library paper groups.
            question_number = payload.get("questionNumber")
            question = next((item for item in material.get("questions", []) if item.get("number") == question_number), None)
        if not question:
            raise MaterialError("找不到对应题目")

        selected = payload.get("selected")
        answer = question.get("answer")
        correct = selected == answer if selected is not None else False
        evidence_index = int(question.get("evidence", 0) or 0)
        sentences = material.get("sentences", [])
        evidence_sentence = sentences[evidence_index] if 0 <= evidence_index < len(sentences) else {}
        evidence_text = evidence_sentence.get("text", "")
        question_type = question.get("type") or question.get("question_type") or ""
        dimension = self.classify_dimension(
            {
                "questionType": question_type,
                "stem": question.get("stem", ""),
                "options": question.get("options", []),
            }
        )
        events = self.list_events(
            material_id=material_id,
            user_id=user_id,
            limit=400,
            include_archived=True,
            since=utc_now() - timedelta(days=self.profile_window_days),
        )
        sentence_events = [
            event for event in events
            if event.get("sentenceIndex") == evidence_index or event.get("evidence") == evidence_index
        ]
        stuck_count = sum(1 for event in sentence_events if event.get("type") == "stuck" and event.get("action") != "remove")
        recall_count = sum(1 for event in sentence_events if event.get("type") == "relisten")
        feedback_count = sum(1 for event in sentence_events if event.get("type") == "annotation_feedback")
        annotations = evidence_sentence.get("annotations", [])
        traps = question.get("traps", [])
        replacements = question.get("replacements", [])
        signals = question.get("signals", [])
        learner_signals = {
            "stuckCount": stuck_count,
            "recallCount": recall_count,
            "annotationFeedbackCount": feedback_count,
        }
        acoustic_evidence = build_acoustic_evidence(material, evidence_index, learner_signals=learner_signals)

        options = question.get("options", [])
        selected_text = options[selected] if isinstance(selected, int) and 0 <= selected < len(options) else ""
        correct_text = options[answer] if isinstance(answer, int) and 0 <= answer < len(options) else ""
        evidence_words = self._content_words(evidence_text)
        selected_overlap = sorted(self._content_words(selected_text) & evidence_words)
        correct_overlap = sorted(self._content_words(correct_text) & evidence_words)

        candidates: list[dict] = []
        if dimension == "main_idea":
            candidates.append(
                {
                    "code": "main_idea_miss",
                    "label": DIAGNOSIS_CODES["main_idea_miss"]["label"],
                    "dimension": "main_idea",
                    "evidenceScore": 2,
                    "reason": "题目考的是主旨、目的或整体结论，局部词句没有串成完整意思，导致概括偏离。",
                }
            )
        elif dimension == "scene_vocab":
            candidates.append(
                {
                    "code": "scene_vocab_miss",
                    "label": DIAGNOSIS_CODES["scene_vocab_miss"]["label"],
                    "dimension": "scene_vocab",
                    "evidenceScore": 2,
                    "reason": "题干或选项依赖场景词与固定搭配，关键词在听音时没有及时激活。",
                }
            )
        if selected_overlap and "原词陷阱" in traps:
            candidates.append(
                {
                    "code": "exact_word_trap",
                    "label": "审题陷阱 · 原词干扰",
                    "dimension": "inference" if dimension in {"inference", "detail"} else dimension,
                    "evidenceScore": 3,
                    "reason": f"错选项含有原文原词 {'、'.join(selected_overlap[:3])}，但原词所在句子没有回答问题；这是典型的视听一致陷阱。",
                }
            )
        elif traps:
            candidates.append(
                {
                    "code": "option_trap",
                    "label": f"审题陷阱 · {traps[0]}",
                    "dimension": "inference" if dimension in {"inference", "detail"} else dimension,
                    "evidenceScore": 2,
                    "reason": f"依据句与正确选项之间存在概括或逻辑转换，错选项带有“{traps[0]}”的特征。",
                }
            )

        if annotations and (stuck_count > 0 or feedback_count > 0 or recall_count > 0):
            top = annotations[feedback_count % len(annotations)] if feedback_count else annotations[0]
            candidates.append(
                {
                    "code": "phonetic_linking",
                    "label": "语音辨识 · 连读弱读",
                    "dimension": "phonetic",
                    "evidenceScore": 3 if feedback_count > 0 or stuck_count >= 2 else 2,
                    "reason": f"依据句包含疑似{top.get('type', '连读弱读')}“{top.get('title', '')}”，而且你曾标记卡点或反馈没听出来。",
                }
            )
        elif stuck_count > 0 or recall_count > 0:
            candidates.append(
                {
                    "code": "phonetic_stream",
                    "label": "语音辨识 · 语速与音变",
                    "dimension": "phonetic",
                    "evidenceScore": 3 if stuck_count > 0 and recall_count > 0 else 2,
                    "reason": "你曾把这句标为卡点或重新复听，问题更可能出现在连续语流、弱读或信息处理速度。",
                }
            )

        if dimension == "number" or re.search(r"\b\d+\b", selected_text):
            candidates.append(
                {
                    "code": "number_confusion",
                    "label": "数字信息 · 时间/频率混淆",
                    "dimension": "number",
                    "evidenceScore": 3 if dimension == "number" else 2,
                    "reason": "题干或选项涉及时间、频率或数量，答案依赖数字及其单位的准确保留。",
                }
            )

        if replacements and dimension != "phonetic":
            replacement = replacements[0]
            candidates.append(
                {
                    "code": "synonym_miss",
                    "label": "同义替换未识别",
                    "dimension": "detail" if dimension == "number" else dimension,
                    "evidenceScore": 2,
                    "reason": f"原文“{clean_text(replacement.get('to'), 60)}”被改写为选项“{clean_text(replacement.get('from'), 60)}”，听觉里听到的表达和选项字面不一致。",
                }
            )

        if not candidates:
            candidates.append(
                {
                    "code": "information_miss",
                    "label": "信息遗漏 · 细节未定位",
                    "dimension": dimension,
                    "evidenceScore": 1,
                    "reason": f"依据句 S{evidence_index + 1:02d} 与正确选项之间的联系没有在听的过程中被捕捉到。",
                }
            )

        candidates.sort(key=lambda item: item["evidenceScore"], reverse=True)
        for candidate in candidates:
            rank = int(candidate.pop("evidenceScore", 1))
            candidate.update(evidence_strength(rank))
        primary = candidates[0]
        primary["reason"] = append_acoustic_evidence(primary["reason"], acoustic_evidence)
        next_steps = self._diagnosis_next_steps(primary, evidence_index, material_id)
        rule_result = {
            "materialId": material_id,
            "questionId": question.get("id"),
            "questionNumber": question.get("number"),
            "correct": correct,
            "provider": "rules",
            "providerLabel": "本地规则引擎",
            "providerNote": "证据强度来自原文标注、选项重合度和历史事件规则命中，不代表模型概率。",
            "primary": primary,
            "secondary": candidates[1:3],
            "evidence": {
                "sentenceIndex": evidence_index,
                "text": evidence_text,
                "annotations": annotations[:4],
                "signalWords": signals[:5],
            },
            "acousticEvidence": acoustic_evidence,
            "nextSteps": next_steps,
            "summary": f"{primary['label']}：{primary['reason']}",
            "generatedAt": utc_iso(),
        }
        diagnosis_context = {
            "materialId": material_id,
            "questionId": question.get("id") or question_id,
            "questionNumber": question.get("number"),
            "questionType": question_type,
            "questionDimension": dimension,
            "stem": question.get("stem", ""),
            "options": options,
            "answer": answer,
            "correctOption": correct_text,
            "selected": selected,
            "selectedOption": selected_text,
            "evidenceSentenceIndex": evidence_index,
            "evidenceText": evidence_text,
            "annotations": [
                {"type": item.get("type"), "title": item.get("title")}
                for item in annotations[:4]
                if isinstance(item, dict)
            ],
            "traps": traps,
            "replacements": replacements,
            "signals": signals,
            "learnerSignals": {
                "stuckCount": stuck_count,
                "recallCount": recall_count,
                "annotationFeedbackCount": feedback_count,
            },
            "acousticEvidence": acoustic_evidence,
        }
        return diagnosis_context, rule_result

    def diagnose(self, payload: dict, user_id: str = "local", *, use_llm: bool = True) -> dict:
        context, rule_result = self.diagnose_bundle(payload, user_id=user_id)
        return self.diagnosis_ai.diagnose(context, rule_result, use_llm=use_llm)

    def diagnose_sentence(self, payload: dict, user_id: str = "local") -> dict:
        material_id = clean_text(payload.get("groupId") or payload.get("materialId"), 90)
        if not material_id:
            raise MaterialError("缺少材料标识")
        material = self.store.get_material(material_id, user_id=user_id)
        try:
            sentence_index = int(payload.get("sentenceIndex"))
        except (TypeError, ValueError) as exc:
            raise MaterialError("句子序号不正确") from exc
        sentences = material.get("sentences", [])
        if sentence_index < 0 or sentence_index >= len(sentences):
            raise MaterialError("找不到对应句子")
        sentence = sentences[sentence_index]
        annotations = sentence.get("annotations", [])
        events = self.list_events(
            material_id=material_id,
            user_id=user_id,
            limit=400,
            include_archived=True,
            since=utc_now() - timedelta(days=self.profile_window_days),
        )
        sentence_events = [event for event in events if event.get("sentenceIndex") == sentence_index]
        feedback_count = sum(1 for event in sentence_events if event.get("type") == "annotation_feedback")
        stuck_count = sum(1 for event in sentence_events if event.get("type") == "stuck" and event.get("action") != "remove")
        recall_count = sum(1 for event in sentence_events if event.get("type") == "relisten")
        learner_signals = {
            "stuckCount": stuck_count,
            "recallCount": recall_count,
            "annotationFeedbackCount": feedback_count,
        }
        acoustic_evidence = build_acoustic_evidence(material, sentence_index, learner_signals=learner_signals)

        if annotations:
            top = annotations[feedback_count % len(annotations)] if feedback_count else annotations[0]
            primary = {
                "code": "phonetic_linking",
                "label": f"语音辨识 · {top.get('type', '连读弱读')}",
                "dimension": "phonetic",
                "evidenceScore": 3 if feedback_count > 0 or stuck_count >= 2 else 2,
                "reason": f"这一句检测到“{top.get('title', '')}”等疑似音变，卡点位置与这些连读/弱读边界重合。",
            }
        else:
            primary = {
                "code": "phonetic_stream",
                "label": "语音辨识 · 语速与信息处理",
                "dimension": "phonetic",
                "evidenceScore": 3 if stuck_count > 0 and recall_count > 0 else 2,
                "reason": "这一句没有明显规则连读，但仍被你标记为卡点，更像是语速、重音切分或短时记忆跟不上。",
            }
        primary_rank = int(primary.pop("evidenceScore", 1))
        primary.update(evidence_strength(primary_rank))
        primary["reason"] = append_acoustic_evidence(primary["reason"], acoustic_evidence)
        return {
            "materialId": material_id,
            "sentenceIndex": sentence_index,
            "provider": "rules",
            "providerLabel": "本地规则引擎",
            "providerNote": "卡点强度来自规则音变标注与你的卡点/反馈事件，不代表模型概率。",
            "primary": primary,
            "secondary": [],
            "evidence": {"sentenceIndex": sentence_index, "text": sentence.get("text", ""), "annotations": annotations[:4]},
            "acousticEvidence": acoustic_evidence,
            "nextSteps": self._diagnosis_next_steps(primary, sentence_index, material_id),
            "summary": f"{primary['label']}：{primary['reason']}",
            "generatedAt": utc_iso(),
        }

    @staticmethod
    def _content_words(text: str) -> set[str]:
        stop = {"a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in", "is", "it", "of", "on", "or", "that", "the", "to", "with"}
        words = re.findall(r"[a-z0-9]+", (text or "").lower())
        return {word[: len(word) - 1] if len(word) > 4 and word.endswith("s") else word for word in words if word not in stop}

    @staticmethod
    def _diagnosis_next_steps(primary: dict, evidence_index: int, material_id: str) -> list[dict]:
        return build_diagnosis_next_steps(primary, evidence_index, material_id)

    def profile(self, user_id: str = "local", window_days: int | None = None) -> dict:
        effective_window = max(1, int(window_days or self.profile_window_days))
        cutoff = utc_now() - timedelta(days=effective_window)
        events = self.list_events(
            limit=self.max_event_lines * (self.max_archives + 1),
            user_id=user_id,
            include_archived=True,
            since=cutoff,
        )
        diagnosis_overrides: dict[tuple[str, str], str] = {}
        for event in events:
            if event.get("type") == "diagnosis" and event.get("dimension") in DIMENSIONS:
                for key in self.event_keys(event):
                    diagnosis_overrides[key] = event["dimension"]

        stats = {
            key: {"attempts": 0, "correct": 0, "stuck": 0, "feedback": 0, "practice": 0, "diagnoses": 0}
            for key in DIMENSIONS
        }
        event_counts: dict[str, int] = {}
        answer_days: dict[str, list[bool]] = {}
        recent_mistakes: list[dict] = []

        for event in events:
            event_type = event.get("type", "")
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
            if event_type == "answer":
                dimension = event.get("dimension") if event.get("dimension") in DIMENSIONS else self.classify_dimension(event)
                override = next(
                    (diagnosis_overrides[key] for key in self.event_keys(event) if key in diagnosis_overrides),
                    None,
                )
                if override:
                    dimension = override
                stats[dimension]["attempts"] += 1
                correct = bool(event.get("correct"))
                if correct:
                    stats[dimension]["correct"] += 1
                else:
                    recent_mistakes.append(
                        {
                            "materialId": event.get("groupId") or event.get("materialId"),
                            "questionId": event.get("questionId"),
                            "questionType": event.get("questionType"),
                            "dimension": dimension,
                            "timestamp": event.get("timestamp"),
                        }
                    )
                date_key = clean_text(event.get("timestamp"), 10)[:10]
                if date_key:
                    answer_days.setdefault(date_key, []).append(correct)
            elif event_type == "stuck" and event.get("action") != "remove":
                stats["phonetic"]["stuck"] += 1
            elif event_type == "annotation_feedback":
                stats["phonetic"]["feedback"] += 1
            elif event_type in {"shadow", "relisten"}:
                stats["phonetic"]["practice"] += 1
            elif event_type == "word_add":
                stats["scene_vocab"]["practice"] += 1
            elif event_type == "flashcard_review":
                dimension = event.get("dimension") if event.get("dimension") in DIMENSIONS else "detail"
                stats[dimension]["attempts"] += 1
                if event.get("correct"):
                    stats[dimension]["correct"] += 1
                date_key = clean_text(event.get("timestamp"), 10)[:10]
                if date_key:
                    answer_days.setdefault(date_key, []).append(bool(event.get("correct")))
            elif event_type == "diagnosis":
                dimension = event.get("dimension")
                if dimension in stats:
                    stats[dimension]["diagnoses"] += 1

        dimensions = []
        for key, label in DIMENSIONS.items():
            item = stats[key]
            accuracy = round(item["correct"] / item["attempts"] * 100) if item["attempts"] else None
            score = accuracy
            if key == "phonetic":
                signal_score = max(0, 100 - item["stuck"] * 12 - item["feedback"] * 8 + min(10, item["practice"] * 2))
                if score is None:
                    score = signal_score if item["stuck"] or item["feedback"] or item["practice"] else None
                else:
                    score = round(score * 0.72 + signal_score * 0.28)
            elif score is None and key == "scene_vocab" and item["practice"]:
                score = 60
            status = "暂无数据" if score is None else "稳定" if score >= 80 else "待加强" if score >= 60 else "薄弱"
            dimensions.append(
                {
                    "key": key,
                    "label": label,
                    "score": score,
                    "accuracy": accuracy,
                    "attempts": item["attempts"],
                    "correct": item["correct"],
                    "signals": item["stuck"] + item["feedback"],
                    "practice": item["practice"],
                    "diagnoses": item["diagnoses"],
                    "status": status,
                }
            )

        scored = [item for item in dimensions if item["score"] is not None]
        scored.sort(key=lambda item: item["score"])
        weakest = scored[0] if scored else None
        strongest = sorted(scored, key=lambda item: item["score"], reverse=True)[0] if scored else None

        trend = []
        for date_key in sorted(answer_days)[-7:]:
            values = answer_days[date_key]
            trend.append(
                {
                    "date": date_key,
                    "answers": len(values),
                    "accuracy": round(sum(1 for value in values if value) / len(values) * 100) if values else 0,
                }
            )

        review_cards = [
            card for card in self._read_review_cards()
            if card.get("userId", "local") == user_id
        ]
        now = utc_now()
        for card in review_cards:
            due = parse_iso(card.get("dueAt"))
            card["due"] = due is None or due <= now
            card["nextInterval"] = self._human_interval(card)
        due_cards = sorted(
            [card for card in review_cards if card.get("due")],
            key=lambda card: card.get("dueAt") or "",
        )

        local_tz = timezone(timedelta(minutes=self.timezone_offset_minutes))
        today_date = utc_now().astimezone(local_tz).date()
        event_dates = {
            event_time.astimezone(local_tz).date()
            for event in events
            for event_time in [parse_iso(event.get("timestamp"))]
            if event_time is not None
        }
        cursor = today_date if today_date in event_dates else today_date - timedelta(days=1) if (today_date - timedelta(days=1)) in event_dates else None
        streak_days = 0
        while cursor is not None and cursor in event_dates:
            streak_days += 1
            cursor -= timedelta(days=1)
        today_events = [
            event for event in events
            if (parse_iso(event.get("timestamp")) or utc_now()).astimezone(local_tz).date() == today_date
        ]
        adaptive_bundle = build_adaptive_bundle(events, self.store, focus_days=self.diagnosis_focus_days)
        diagnosis_focus = adaptive_bundle["focus"]
        targeted_task = adaptive_bundle["task"]
        recommendations = self._recommendations(weakest, dimensions, events)
        today_plan, daily_goal = self._build_today_plan(
            weakest=weakest,
            due_cards=due_cards,
            today_events=today_events,
            recommendations=recommendations,
            targeted_task=targeted_task,
        )
        allowed_material_ids = [item.get("id") for item in recommendations if item.get("kind") == "material" and item.get("id")]
        allowed_material_ids.extend(card.get("materialId") for card in due_cards if card.get("materialId"))
        allowed_material_ids.extend(card.get("materialId") for card in review_cards if card.get("materialId") and not card.get("due"))
        if targeted_task and targeted_task.get("materialId"):
            allowed_material_ids.append(targeted_task["materialId"])
        if not allowed_material_ids:
            allowed_material_ids = ["campus-service"]
        planning_result = self.planner.plan(
            user_id,
            {
                "date": today_date.isoformat(),
                "dailyMinutes": daily_goal["minutes"],
                "weakest": weakest,
                "dueCards": due_cards,
                "upcomingCards": [card for card in review_cards if not card.get("due")],
                "candidates": today_plan,
                "diagnosisFocus": diagnosis_focus,
                "targetedTask": targeted_task,
                "allowedMaterialIds": list(dict.fromkeys(allowed_material_ids)),
            },
        )
        today_plan = planning_result["today_plan"]
        daily_goal = planning_result["daily_goal"]
        planning_meta = planning_result["planning"]
        assessment_progress = self._build_assessment_progress(events)

        return {
            "userId": user_id,
            "windowDays": effective_window,
            "provider": "rules",
            "providerLabel": "本地规则引擎",
            "methodology": "六维分数由答题正确率、卡点、反馈、跟读和复习事件按规则汇总得到，不代表模型概率。",
            "generatedAt": utc_iso(),
            "totalEvents": len(events),
            "totalAnswers": sum(item["attempts"] for item in stats.values()),
            "accuracy": round(sum(item["correct"] for item in stats.values()) / max(1, sum(item["attempts"] for item in stats.values())) * 100) if sum(item["attempts"] for item in stats.values()) else None,
            "dimensions": dimensions,
            "weakest": weakest,
            "strongest": strongest,
            "trend": trend,
            "eventCounts": event_counts,
            "recentMistakes": list(reversed(recent_mistakes[-8:])),
            "review": {
                "total": len(review_cards),
                "due": len(due_cards),
                "dueCards": due_cards[:8],
                "upcoming": [card for card in sorted(review_cards, key=lambda card: card.get("dueAt") or "") if not card.get("due")][:5],
            },
            "daily_goal": daily_goal,
            "streak_days": streak_days,
            "today_plan": today_plan,
            "planning": planning_meta,
            "progress": assessment_progress,
            "recommendations": recommendations,
            "evaluation": self.evaluation(user_id=user_id, events=events),
        }

    def _build_today_plan(
        self,
        *,
        weakest: dict | None,
        due_cards: list[dict],
        today_events: list[dict],
        recommendations: list[dict],
        targeted_task: dict | None = None,
    ) -> tuple[list[dict], dict]:
        weak_key = weakest.get("key") if weakest else None
        weak_label = weakest.get("label") if weakest else "能力摸底"
        step_by_dimension = {
            "main_idea": 1,
            "detail": 3,
            "inference": 3,
            "number": 5,
            "scene_vocab": 3,
            "phonetic": 3,
        }
        material_candidates = [item for item in recommendations if item.get("kind") == "material"]
        recommended_material = (material_candidates[0] if material_candidates else (recommendations[0] if recommendations else {})).get("id", "campus-service")

        answer_events = [event for event in today_events if event.get("type") == "answer"]
        today_diagnosis_overrides: dict[tuple[str, str], str] = {}
        for event in today_events:
            if event.get("type") == "diagnosis" and event.get("dimension") in DIMENSIONS:
                for key in self.event_keys(event):
                    today_diagnosis_overrides[key] = event["dimension"]
        if weak_key:
            related_answers = []
            for event in answer_events:
                effective_dimension = next(
                    (today_diagnosis_overrides[key] for key in self.event_keys(event) if key in today_diagnosis_overrides),
                    None,
                )
                if not effective_dimension:
                    effective_dimension = event.get("dimension") if event.get("dimension") in DIMENSIONS else self.classify_dimension(event)
                if effective_dimension == weak_key:
                    related_answers.append(event)
            weak_progress = min(3, len(related_answers))
            weak_title = f"完成 3 道「{weak_label}」专项练习"
            weak_subtitle = f"针对当前最弱项，建议约 6 分钟"
        else:
            weak_progress = min(3, len(answer_events))
            weak_title = "完成 3 道能力摸底题"
            weak_subtitle = "先建立六维能力基线，建议约 6 分钟"

        weak_task = {
            "id": "weak_dimension",
            "kind": "weak_dimension",
            "title": weak_title,
            "subtitle": weak_subtitle,
            "targetStep": step_by_dimension.get(weak_key, 1),
            "materialId": recommended_material,
            "sentenceIndex": None,
            "progress": weak_progress,
            "target": 3,
            "completed": weak_progress >= 3,
            "estimatedMinutes": 6,
        }

        if due_cards:
            reviewed_card_ids = {
                event.get("cardId")
                for event in today_events
                if event.get("type") == "flashcard_review" and event.get("correct")
            }
            reviewed_due = sum(1 for card in due_cards if card.get("id") in reviewed_card_ids)
            review_task = {
                "id": "due_review",
                "kind": "review_card",
                "title": f"复习 {len(due_cards)} 张到期错题卡",
                "subtitle": "按艾宾浩斯节奏先处理今天到期的卡片",
                "targetStep": 5,
                "materialId": due_cards[0].get("materialId"),
                "sentenceIndex": due_cards[0].get("evidence"),
                "progress": min(len(due_cards), reviewed_due),
                "target": len(due_cards),
                "completed": reviewed_due >= len(due_cards),
                "estimatedMinutes": 5,
            }
        else:
            recall_count = sum(1 for event in today_events if event.get("type") == "relisten")
            review_task = {
                "id": "blind_recall",
                "kind": "relisten",
                "title": "遮原文复听 1 句",
                "subtitle": "没有到期错题卡时，复听一句旧卡点",
                "targetStep": 5,
                "materialId": recommended_material,
                "sentenceIndex": None,
                "progress": min(1, recall_count),
                "target": 1,
                "completed": recall_count >= 1,
                "estimatedMinutes": 5,
            }

        slow_loops = sum(
            1 for event in today_events
            if event.get("type") == "shadow" and event.get("stage") == "slow"
        )
        shadow_task = {
            "id": "shadow_once",
            "kind": "shadow",
            "title": "选 1 句完成 0.75× 慢听两遍",
            "subtitle": "跟着重拍和句尾衔接开口读，再回原速",
            "targetStep": 4,
            "materialId": recommended_material,
            "sentenceIndex": None,
            "progress": min(2, slow_loops),
            "target": 2,
            "completed": slow_loops >= 2,
            "estimatedMinutes": 4,
        }

        daily_goal = {
            "minutes": 15,
            "questions": 3,
            "shadow_sentences": 1,
            "description": "3 道题 + 1 句跟读，约 15 分钟",
        }
        tasks = [weak_task, review_task, shadow_task]
        if targeted_task:
            tasks.insert(0, dict(targeted_task))
        return tasks, daily_goal

    @staticmethod
    def _assessment_summary(event: dict) -> dict:
        total = int(event.get("total") or 0)
        score = int(event.get("score") if event.get("score") is not None else event.get("correctCount") or 0)
        percentage = round(score / total * 100, 1) if total else float(event.get("percentage") or 0)
        return {
            "score": score,
            "total": total,
            "percentage": percentage,
            "completedAt": event.get("timestamp"),
            "materialId": event.get("materialId"),
        }

    def _build_assessment_progress(self, events: list[dict]) -> dict:
        assessments = [
            event for event in events
            if event.get("type") == "assessment" and event.get("phase") in {"pre", "post"}
        ]
        assessments.sort(key=lambda event: event.get("timestamp", ""))
        pre_event = next((event for event in assessments if event.get("phase") == "pre"), None)
        pre_time = parse_iso(pre_event.get("timestamp")) if pre_event else None
        post_event = next(
            (
                event for event in assessments
                if event.get("phase") == "post"
                and pre_event
                and (parse_iso(event.get("timestamp")) or utc_now()) >= (pre_time or utc_now())
            ),
            None,
        )
        now = utc_now()
        days_since_pre = max(0, int((now - pre_time).total_seconds() // 86400)) if pre_time else None
        required_days = 14
        days_until_post = max(0, required_days - days_since_pre) if days_since_pre is not None else required_days
        pre = self._assessment_summary(pre_event) if pre_event else None
        post = self._assessment_summary(post_event) if post_event else None
        improvement = None
        if pre and post:
            improvement = {
                "scoreDelta": post["score"] - pre["score"],
                "percentageDelta": round(post["percentage"] - pre["percentage"], 1),
                "label": f"{post['score'] - pre['score']:+d} 题 · {round(post['percentage'] - pre['percentage'], 1):+g} 个百分点",
            }
        return {
            "requiredDays": required_days,
            "pre": pre,
            "post": post,
            "daysSincePre": days_since_pre,
            "daysUntilPost": days_until_post,
            "postDue": bool(pre and not post and days_since_pre is not None and days_since_pre >= required_days),
            "completed": bool(pre and post),
            "improvement": improvement,
        }

    def evaluation(self, user_id: str = "local", events: list[dict] | None = None) -> dict:
        if events is None:
            events = self.list_events(
                limit=self.max_event_lines * (self.max_archives + 1),
                user_id=user_id,
                include_archived=True,
                since=utc_now() - timedelta(days=self.profile_window_days),
            )
        feedback_events = [
            event for event in events
            if event.get("type") == "diagnosis_feedback" and event.get("result") in {"accurate", "inaccurate", "unsure"}
        ]
        confirmed = sum(1 for event in feedback_events if event.get("result") == "accurate")
        rejected = sum(1 for event in feedback_events if event.get("result") == "inaccurate")
        unsure = sum(1 for event in feedback_events if event.get("result") == "unsure")
        judged = confirmed + rejected
        accuracy = round(confirmed / judged * 100, 1) if judged else None
        by_dimension: dict[str, dict] = {}
        for event in feedback_events:
            dimension = event.get("dimension") if event.get("dimension") in DIMENSIONS else "other"
            item = by_dimension.setdefault(
                dimension,
                {"key": dimension, "label": DIMENSIONS.get(dimension, "其他"), "confirmed": 0, "rejected": 0, "unsure": 0},
            )
            result = event.get("result")
            if result == "accurate":
                item["confirmed"] += 1
            elif result == "inaccurate":
                item["rejected"] += 1
            else:
                item["unsure"] += 1
        dimensions = []
        for item in by_dimension.values():
            dimension_judged = item["confirmed"] + item["rejected"]
            dimensions.append(
                {
                    **item,
                    "judged": dimension_judged,
                    "accuracy": round(item["confirmed"] / dimension_judged * 100, 1) if dimension_judged else None,
                }
            )
        return {
            "feedbackCount": len(feedback_events),
            "confirmed": confirmed,
            "rejected": rejected,
            "unsure": unsure,
            "judged": judged,
            "accuracy": accuracy,
            "dimensions": sorted(dimensions, key=lambda item: item["judged"], reverse=True),
            "note": "准确率是用户主动点击“准确/不准确”后的自选择样本指标，不计入“不确定”，不是随机抽样准确率；无反馈时显示待实测。",
            "updatedAt": utc_iso(),
        }

    def _recommendations(self, weakest: dict | None, dimensions: list[dict], events: list[dict]) -> list[dict]:
        weak_key = weakest["key"] if weakest else "detail"
        opened = {
            event.get("materialId")
            for event in events
            if event.get("type") == "material_open" and event.get("materialId")
        }
        reasons = {
            "phonetic": ("语音辨识最弱：先拆解连读弱读，再做慢速跟读", 3),
            "main_idea": ("主旨题需要先抓开头主题句和结尾结论", 1),
            "detail": ("细节题失分最多：练定位依据句与同义替换", 3),
            "inference": ("推断题需要识别转折、因果和言外之意", 3),
            "number": ("数字信息容易混淆时间、频率和单位", 5),
            "scene_vocab": ("场景词汇影响即时反应：用原句声音复习生词", 3),
        }
        reason, step = reasons.get(weak_key, ("先完成一套完整练习建立能力基线", 1))
        recommendations: list[dict] = []

        papers = self.store.list_papers()
        if papers and weak_key in {"main_idea", "detail", "inference", "number"}:
            paper = papers[0]
            recommendations.append(
                {
                    "kind": "paper",
                    "id": paper["id"],
                    "title": paper["title"],
                    "subtitle": f"{paper.get('question_count', 0)} 题 · 限时 {paper.get('time_limit_minutes', 25)} 分钟",
                    "reason": reason,
                    "targetDimension": weak_key,
                    "targetStep": step,
                }
            )

        candidates = []
        for summary in self.store.list_materials():
            if summary.get("source") != "library" or summary.get("paper_id"):
                continue
            try:
                material = self.store.get_material(summary["id"])
            except MaterialError:
                continue
            annotation_count = sum(len(sentence.get("annotations", [])) for sentence in material.get("sentences", []))
            word_count = len(material.get("wordbook", []))
            score = 0
            if weak_key == "phonetic":
                score = annotation_count * 3
            elif weak_key == "scene_vocab":
                score = word_count * 5 + len(material.get("sentences", []))
            elif weak_key == "main_idea":
                metadata = " ".join(
                    clean_text(value, 100)
                    for value in (
                        summary.get("category"),
                        summary.get("group_type"),
                        summary.get("section_label"),
                        material.get("category"),
                        material.get("group_type"),
                        material.get("section_label"),
                        material.get("title"),
                    )
                    if value
                ).lower()
                sentence_count = len(material.get("sentences", []))
                question_count = len(material.get("questions", []))
                if any(token in metadata for token in ("篇章", "passage", "短文", "section c")):
                    score = 16
                elif sentence_count >= 4 and question_count >= 3:
                    score = 10
                elif sentence_count >= 5:
                    score = 7
                else:
                    score = 2
            score += max(0, 4 - (1 if summary["id"] in opened else 0))
            candidates.append((score, summary, material))

        candidates.sort(key=lambda item: item[0], reverse=True)
        for _, summary, material in candidates[:3]:
            recommendations.append(
                {
                    "kind": "material",
                    "id": summary["id"],
                    "title": material.get("title", summary.get("title")),
                    "subtitle": material.get("subtitle", ""),
                    "reason": reason,
                    "targetDimension": weak_key,
                    "targetStep": step,
                }
            )
        if not recommendations:
            recommendations.append(
                {
                    "kind": "material",
                    "id": "campus-service",
                    "title": "校园服务通知 · 校园对话",
                    "subtitle": "先完成一套单篇训练",
                    "reason": reason,
                    "targetDimension": weak_key,
                    "targetStep": step,
                }
            )
        return recommendations[:4]
