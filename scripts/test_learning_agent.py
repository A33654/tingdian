from __future__ import annotations

import json
import os
import sys
import shutil
import threading
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.learning_agent import LearningService
from backend.ai_pipeline import PipelineService
from backend.materials import MaterialStore


def write_material(path: Path, material_id: str, category: str, group_type: str, sentence_count: int = 1) -> None:
    sentences = [
        {"id": f"S{i + 1:02d}", "index": i, "text": f"Sentence {i + 1}.", "start": i, "end": i + 1, "annotations": []}
        for i in range(sentence_count)
    ]
    payload = {
        "id": material_id,
        "title": material_id,
        "category": category,
        "group_type": group_type,
        "section_label": group_type,
        "duration": sentence_count + 1,
        "sentences": sentences,
        "questions": [
            {"id": f"q{i + 1}", "stem": f"Question {i + 1}?", "options": ["A", "B", "C", "D"], "answer": 0, "evidence": 0}
            for i in range(3)
        ],
        "wordbook": [],
    }
    (path / f"{material_id}.json").write_text(json.dumps(payload), encoding="utf-8")


def main() -> None:
    temp_path = ROOT / ".test-learning-tmp"
    if temp_path.exists():
        shutil.rmtree(temp_path)
    temp_path.mkdir()
    try:
        project = temp_path / "project"
        data = temp_path / "data"
        project.mkdir()
        store = MaterialStore(project, data_dir=data)
        write_material(store.library_dir, "passage-one", "听力篇章", "听力篇章", sentence_count=1)
        write_material(store.library_dir, "dialogue-one", "长对话", "长对话", sentence_count=3)
        service = LearningService(store)

        # Exam mode uses paperId as materialId and a distinct groupId for each group.
        service.append_event(
            {
                "type": "answer",
                "materialId": "paper-1",
                "paperId": "paper-1",
                "groupId": "group-a",
                "questionId": "q1",
                "questionType": "细节理解",
                "dimension": "detail",
                "selected": 1,
                "answer": 0,
                "correct": False,
            }
        )
        service.append_event(
            {
                "type": "diagnosis",
                "materialId": "paper-1",
                "paperId": "paper-1",
                "groupId": "group-a",
                "questionId": "q1",
                "dimension": "phonetic",
            }
        )

        profile = service.profile()
        dimensions = {item["key"]: item for item in profile["dimensions"]}
        assert dimensions["phonetic"]["attempts"] == 1, "exam diagnosis must override the answer dimension"
        assert dimensions["detail"]["attempts"] == 0, "answer must not remain in the pre-diagnosis dimension"

        # Number fallback must still join an answer with a diagnosis that lacks questionId.
        service.append_event(
            {
                "type": "answer",
                "materialId": "paper-number",
                "paperId": "paper-number",
                "groupId": "dialogue-one",
                "questionId": "fallback-q",
                "questionNumber": 2,
                "questionType": "细节理解",
                "dimension": "detail",
                "selected": 1,
                "answer": 0,
                "correct": False,
            },
            user_id="learner-number",
        )
        service.append_event(
            {
                "type": "diagnosis",
                "materialId": "paper-number",
                "paperId": "paper-number",
                "groupId": "dialogue-one",
                "questionNumber": 2,
                "dimension": "number",
            },
            user_id="learner-number",
        )
        number_profile = service.profile(user_id="learner-number")
        number_dims = {item["key"]: item for item in number_profile["dimensions"]}
        assert number_dims["number"]["attempts"] == 1
        assert number_dims["detail"]["attempts"] == 0
        assert LearningService.event_key({"groupId": "dialogue-one", "questionNumber": 2}) == ("dialogue-one", "number:2")

        rule_diagnosis = service.diagnose({"groupId": "dialogue-one", "questionId": "q1", "selected": 1}, use_llm=False)
        assert rule_diagnosis["provider"] == "rules"
        assert "confidence" not in rule_diagnosis["primary"]
        assert rule_diagnosis["primary"]["evidenceStrength"] in {"high", "medium", "low"}
        assert rule_diagnosis["primary"]["evidenceLabel"] in {"证据强度：强", "证据强度：中", "证据强度：弱"}

        recommendations = service._recommendations(
            {"key": "main_idea", "label": "主旨理解", "score": 45},
            profile["dimensions"],
            service.list_events(),
        )
        material_recommendations = [item for item in recommendations if item["kind"] == "material"]
        assert material_recommendations, "main_idea recommendations must include materials"
        assert material_recommendations[0]["id"] == "passage-one", "passage metadata must outrank dialogue for main idea"

        # Learner isolation for events and review cards.
        service.append_event({"type": "answer", "groupId": "group-a", "questionId": "q2", "correct": True, "dimension": "detail"}, user_id="learner-a")
        service.append_event({"type": "answer", "groupId": "group-a", "questionId": "q2", "correct": False, "dimension": "number"}, user_id="learner-b")
        profile_a = service.profile(user_id="learner-a")
        profile_b = service.profile(user_id="learner-b")
        dims_a = {item["key"]: item for item in profile_a["dimensions"]}
        dims_b = {item["key"]: item for item in profile_b["dimensions"]}
        assert dims_a["detail"]["attempts"] == 1 and dims_a["number"]["attempts"] == 0
        assert dims_b["number"]["attempts"] == 1 and dims_b["detail"]["attempts"] == 0
        assert profile_a["review"]["due"] == 0 and profile_b["review"]["due"] == 1
        assert all(event.get("userId") == "learner-a" for event in service.list_events(user_id="learner-a"))

        # Diagnosis accuracy is measured only from explicit user feedback.
        service.append_event({"type": "diagnosis_feedback", "groupId": "group-a", "questionId": "q1", "dimension": "phonetic", "result": "accurate"}, user_id="learner-eval")
        service.append_event({"type": "diagnosis_feedback", "groupId": "group-a", "questionId": "q2", "dimension": "detail", "result": "inaccurate"}, user_id="learner-eval")
        service.append_event({"type": "diagnosis_feedback", "groupId": "group-a", "questionId": "q3", "dimension": "detail", "result": "unsure"}, user_id="learner-eval")
        evaluation = service.evaluation(user_id="learner-eval")
        assert evaluation["feedbackCount"] == 3
        assert evaluation["confirmed"] == 1 and evaluation["rejected"] == 1 and evaluation["unsure"] == 1
        assert evaluation["judged"] == 2 and evaluation["accuracy"] == 50.0

        # Daily plan is generated from weakest dimension, due cards, and today's practice.
        service.append_event(
            {
                "type": "answer", "materialId": "dialogue-one", "groupId": "dialogue-one",
                "questionId": "plan-q", "questionNumber": 1, "questionType": "细节理解",
                "dimension": "detail", "selected": 1, "answer": 0, "correct": False,
                "stem": "Question one?", "options": ["A", "B", "C", "D"], "evidence": 0,
            },
            user_id="learner-plan",
        )
        service.append_event(
            {"type": "stuck", "materialId": "dialogue-one", "groupId": "dialogue-one", "sentenceIndex": 0, "action": "add"},
            user_id="learner-plan",
        )
        for _ in range(2):
            service.append_event(
                {"type": "shadow", "materialId": "dialogue-one", "groupId": "dialogue-one", "sentenceIndex": 0, "stage": "slow", "speed": 0.75, "action": "loop_complete"},
                user_id="learner-plan",
            )
        plan_profile = service.profile(user_id="learner-plan")
        assert plan_profile["daily_goal"]["minutes"] == 15
        assert plan_profile["daily_goal"]["questions"] == 3
        assert plan_profile["daily_goal"]["shadow_sentences"] == 1
        assert plan_profile["streak_days"] == 1
        assert len(plan_profile["today_plan"]) == 3
        plan_by_id = {item["id"]: item for item in plan_profile["today_plan"]}
        assert plan_by_id["weak_dimension"]["target"] == 3
        assert plan_by_id["weak_dimension"]["progress"] == 1
        assert plan_by_id["due_review"]["target"] >= 1
        assert plan_by_id["shadow_once"]["completed"] is True

        # Pre/post assessment progress and 14-day retest gating.
        from datetime import timedelta
        from backend.learning_agent import utc_now

        service.append_event(
            {
                "type": "assessment", "phase": "pre", "materialId": "assessment-baseline",
                "score": 2, "total": 5, "correctCount": 2, "percentage": 40.0,
            },
            user_id="learner-assessment",
            event_time=utc_now() - timedelta(days=15),
        )
        pending_progress = service.profile(user_id="learner-assessment")["progress"]
        assert pending_progress["pre"]["score"] == 2
        assert pending_progress["post"] is None
        assert pending_progress["daysSincePre"] >= 15
        assert pending_progress["postDue"] is True
        service.append_event(
            {
                "type": "assessment", "phase": "post", "materialId": "assessment-baseline",
                "score": 4, "total": 5, "correctCount": 4, "percentage": 80.0,
            },
            user_id="learner-assessment",
        )
        completed_progress = service.profile(user_id="learner-assessment")["progress"]
        assert completed_progress["completed"] is True
        assert completed_progress["postDue"] is False
        assert completed_progress["improvement"]["scoreDelta"] == 2
        assert completed_progress["improvement"]["percentageDelta"] == 40.0

        # Event log rotation and compressed archival.
        rotate_store = MaterialStore(project, data_dir=temp_path / "data-rotate")
        previous_limit = os.environ.get("TINGDIAN_EVENT_MAX_LINES")
        os.environ["TINGDIAN_EVENT_MAX_LINES"] = "5"
        try:
            rotate_service = LearningService(rotate_store)
            for index in range(7):
                rotate_service.append_event({"type": "step_enter", "step": index + 1}, user_id="rotate-user")
            active_lines = [line for line in rotate_service.events_path.read_text(encoding="utf-8").splitlines() if line.strip()]
            archives = list(rotate_service.archive_dir.glob("events-*.jsonl.gz"))
            assert len(active_lines) == 2, "active event log must be capped by rotation"
            assert len(archives) == 1, "rotated log must be compressed into archive"
            merged_events = rotate_service.list_events(
                user_id="rotate-user", include_archived=True, limit=100
            )
            assert len(merged_events) == 7, "profile reads must merge unexpired archived events"
            rotated_profile = rotate_service.profile(user_id="rotate-user")
            assert rotated_profile["totalEvents"] == 7
        finally:
            if previous_limit is None:
                os.environ.pop("TINGDIAN_EVENT_MAX_LINES", None)
            else:
                os.environ["TINGDIAN_EVENT_MAX_LINES"] = previous_limit

        # A forced reprocess while a job is running must queue a deferred rerun.
        pipeline_store = MaterialStore(project, data_dir=temp_path / "data-pipeline")
        upload = pipeline_store.save_upload(
            audio_bytes=b"RIFF-test-audio",
            filename="test.wav",
            transcript="Good morning. This is a short pipeline test.",
            questions_text="What is this?|A test|A movie|A book|A game|A|1",
            duration_value=4.0,
            title_value="Concurrency test",
            owner_id="learner-concurrency",
        )
        pipeline = PipelineService(pipeline_store, max_workers=1)
        original_align = pipeline.alignment.run
        calls = 0
        started = threading.Event()
        release = threading.Event()

        def slow_align(material_id, material):
            nonlocal calls
            calls += 1
            if calls == 1:
                started.set()
                release.wait(timeout=3)
            return original_align(material_id, material)

        pipeline.alignment.run = slow_align
        assert pipeline.enqueue(upload["id"]) is True
        assert started.wait(timeout=2), "pipeline did not start"
        assert pipeline.enqueue(upload["id"], force=True) is False
        release.set()
        deadline = time.time() + 5
        while time.time() < deadline:
            current = pipeline_store.get_material(upload["id"])
            if calls >= 2 and current.get("processing", {}).get("status") == "ready":
                break
            time.sleep(0.05)
        assert calls == 2, "forced reprocess must schedule exactly one deferred rerun"
        assert pipeline_store.get_material(upload["id"])["processing"]["status"] == "ready"
        assert pipeline_store.list_materials(user_id="learner-concurrency")[0]["id"] == upload["id"]
        assert not pipeline_store.list_materials(user_id="another-learner")
    finally:
        shutil.rmtree(temp_path, ignore_errors=True)

    print("Regression tests passed: evidence strength, learner isolation, event rotation, and deferred reprocess queue.")


if __name__ == "__main__":
    main()
