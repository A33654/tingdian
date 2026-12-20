from __future__ import annotations

import argparse
from datetime import timedelta
import json
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.learning_agent import LearningService, utc_now
from backend.materials import MaterialStore


def reset_learning_files(service: LearningService, store: MaterialStore) -> None:
    with service._lock:
        service.events_path.write_text("", encoding="utf-8")
        service.review_path.write_text("[]", encoding="utf-8")
        store.recaps_path.write_text("[]", encoding="utf-8")
        service.planner._atomic_write({})
        if service.diagnosis_ai.cache_path:
            service.diagnosis_ai._cache.clear()
            if service.diagnosis_ai.cache_path.exists():
                service.diagnosis_ai.cache_path.write_text("{}\n", encoding="utf-8")
        service._event_count = 0


def has_existing_learning_data(service: LearningService, store: MaterialStore) -> bool:
    try:
        if service.events_path.exists() and service.events_path.stat().st_size > 0:
            return True
        if service.review_path.exists() and json.loads(service.review_path.read_text(encoding="utf-8") or "[]"):
            return True
        if store.recaps_path.exists() and json.loads(store.recaps_path.read_text(encoding="utf-8") or "[]"):
            return True
    except (OSError, json.JSONDecodeError):
        return True
    return False


def seed(learner_id: str, force: bool = False) -> dict:
    store = MaterialStore(ROOT)
    service = LearningService(store)
    if has_existing_learning_data(service, store) and not force:
        raise RuntimeError("检测到已有学习数据；此脚本会清空所有 learner 的 events / review_cards / recaps，确认后请加 --force")
    reset_learning_files(service, store)
    material_id = "museum-night-tour"
    material = store.get_material(material_id)
    questions = material.get("questions", [])
    answers = [questions[0]["answer"], 0, questions[2]["answer"]]

    service.append_event(
        {
            "type": "assessment",
            "phase": "pre",
            "materialId": "assessment-baseline",
            "score": 2,
            "total": 5,
            "correctCount": 2,
            "percentage": 40.0,
        },
        user_id=learner_id,
        event_time=utc_now() - timedelta(days=16),
    )

    service.append_event(
        {
            "type": "material_open",
            "materialId": material_id,
            "groupId": material_id,
            "label": material.get("title", ""),
        },
        user_id=learner_id,
    )

    for index, (question, selected) in enumerate(zip(questions, answers)):
        correct = selected == question["answer"]
        event_payload = {
            "type": "answer",
            "materialId": material_id,
            "groupId": material_id,
            "questionId": question.get("id"),
            "questionNumber": question.get("number") or index + 1,
            "questionType": question.get("type") or "",
            "dimension": LearningService.classify_dimension(
                {
                    "questionType": question.get("type") or "",
                    "stem": question.get("stem") or "",
                    "options": question.get("options") or [],
                }
            ),
            "selected": selected,
            "answer": question["answer"],
            "correct": correct,
            "stem": question.get("stem"),
            "options": question.get("options"),
            "evidence": question.get("evidence"),
            "evidenceText": material["sentences"][question["evidence"]]["text"],
        }
        service.append_event(event_payload, user_id=learner_id)
        if not correct:
            diagnosis = service.diagnose(
                {
                    "materialId": material_id,
                    "groupId": material_id,
                    "questionId": question.get("id"),
                    "selected": selected,
                },
                user_id=learner_id,
            )
            service.append_event(
                {
                    "type": "diagnosis",
                    "materialId": material_id,
                    "groupId": material_id,
                    "questionId": question.get("id"),
                    "questionType": question.get("type") or "",
                    "dimension": diagnosis["primary"]["dimension"],
                    "code": diagnosis["primary"]["code"],
                    "providerUsed": (diagnosis.get("diagnosisMeta") or {}).get("providerUsed") or diagnosis.get("provider"),
                    "fallback": bool((diagnosis.get("diagnosisMeta") or {}).get("fallback")),
                    "label": diagnosis["primary"]["label"],
                    "reason": diagnosis["primary"]["reason"],
                },
                user_id=learner_id,
            )
            service.append_event(
                {
                    "type": "diagnosis_feedback",
                    "materialId": material_id,
                    "groupId": material_id,
                    "questionId": question.get("id"),
                    "questionNumber": question.get("number") or index + 1,
                    "questionType": question.get("type") or "",
                    "dimension": diagnosis["primary"]["dimension"],
                    "label": diagnosis["primary"]["label"],
                    "result": "accurate",
                },
                user_id=learner_id,
            )

    sentence_index = 1
    sentence_text = material["sentences"][sentence_index]["text"]
    service.append_event(
        {
            "type": "stuck",
            "materialId": material_id,
            "groupId": material_id,
            "sentenceIndex": sentence_index,
            "sentenceText": sentence_text,
            "action": "add",
        },
        user_id=learner_id,
    )
    for stage, speed in (("slow", 0.75), ("slow", 0.75), ("normal", 1.0)):
        service.append_event(
            {
                "type": "shadow",
                "materialId": material_id,
                "groupId": material_id,
                "sentenceIndex": sentence_index,
                "sentenceText": sentence_text,
                "stage": stage,
                "speed": speed,
                "action": "loop_complete",
            },
            user_id=learner_id,
        )
    service.append_event(
        {
            "type": "relisten",
            "materialId": material_id,
            "groupId": material_id,
            "sentenceIndex": sentence_index,
            "sentenceText": sentence_text,
            "action": "complete",
            "result": "new",
        },
        user_id=learner_id,
    )

    store.add_recap(
        {
            "title": material.get("title", "Museum Night Tours"),
            "elapsed": 386,
            "stuck": 1,
            "words": len(material.get("wordbook", [])),
            "correct": 2,
            "total": 3,
            "replacements": questions[0].get("replacements", [])[:3],
            "hardest": [sentence_text],
            "material_id": material_id,
        },
        user_id=learner_id,
    )
    service.append_event(
        {
            "type": "assessment",
            "phase": "post",
            "materialId": "assessment-baseline",
            "score": 4,
            "total": 5,
            "correctCount": 4,
            "percentage": 80.0,
        },
        user_id=learner_id,
    )

    profile = service.profile(user_id=learner_id)
    return {
        "learner_id": learner_id,
        "events": profile.get("totalEvents"),
        "answers": profile.get("totalAnswers"),
        "weakest": (profile.get("weakest") or {}).get("label"),
        "due_reviews": (profile.get("review") or {}).get("due"),
        "diagnosis_accuracy": (profile.get("evaluation") or {}).get("accuracy"),
        "assessment_gain": ((profile.get("progress") or {}).get("improvement") or {}).get("scoreDelta"),
        "recaps": len(store.list_recaps(user_id=learner_id)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Reset learning data and create a clean demo learner.")
    parser.add_argument("--learner-id", default="learner-demo")
    parser.add_argument("--force", action="store_true", help="确认清空所有 learner 的 events / review_cards / recaps")
    args = parser.parse_args()
    try:
        result = seed(args.learner_id, force=args.force)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2) from exc
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"Demo URL: http://127.0.0.1:4173/?learner={result['learner_id']}")


if __name__ == "__main__":
    main()
