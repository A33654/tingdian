from __future__ import annotations

import json
import os
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.adaptive_practice import build_adaptive_bundle, latest_diagnosis_focus
from backend.diagnosis_ai import DIAGNOSIS_CODE_ORDER
from backend.learning_agent import LearningService, utc_now
from backend.materials import MaterialStore
from backend.planning import PlanningAgent, validate_plan


def task(task_id: str, kind: str, minutes: int, step: int, material_id: str = "campus-service") -> dict:
    return {
        "id": task_id,
        "kind": kind,
        "title": f"任务 {task_id}",
        "subtitle": "合成任务",
        "targetStep": step,
        "materialId": material_id,
        "sentenceIndex": 0,
        "progress": 0,
        "target": 1,
        "completed": False,
        "estimatedMinutes": minutes,
    }


def main() -> None:
    temp = ROOT / ".test-adaptive-tmp"
    if temp.exists():
        shutil.rmtree(temp)
    (temp / "data").mkdir(parents=True)
    shutil.copytree(ROOT / "data" / "library", temp / "data" / "library")
    previous_provider = os.environ.pop("TINGDIAN_PLAN_PROVIDER", None)
    try:
        store = MaterialStore(temp, data_dir=temp / "data")
        now = utc_now()
        stamp = now.isoformat().replace("+00:00", "Z")

        # Every one of the 9 diagnosis codes maps to a real library question or sentence target.
        targets = {}
        for index, code in enumerate(DIAGNOSIS_CODE_ORDER):
            events = [
                {
                    "id": f"evt-map-{index}",
                    "type": "diagnosis",
                    "code": code,
                    "label": code,
                    "dimension": "detail",
                    "groupId": "museum-night-tour",
                    "questionId": "museum-night-tour-q2",
                    "timestamp": stamp,
                }
            ]
            bundle = build_adaptive_bundle(events, store)
            assert bundle["focus"] and bundle["target"] and bundle["task"], code
            task_item = bundle["task"]
            assert task_item["kind"] == "targeted_practice"
            assert task_item["targetErrorCode"] == code
            assert task_item["estimatedMinutes"] == 4
            target_material = store.get_material(bundle["target"]["materialId"])
            assert target_material.get("questions"), code
            if bundle["target"].get("questionId"):
                assert any(item.get("id") == bundle["target"]["questionId"] for item in target_material["questions"])
            targets[code] = (task_item["materialId"], task_item.get("questionId"), task_item["title"])
        assert targets["exact_word_trap"][:2] != targets["number_confusion"][:2]
        assert targets["main_idea_miss"][:2] != targets["phonetic_linking"][:2]

        # Old diagnosis events without a code still resolve from the saved label/dimension.
        legacy = {
            "id": "evt-legacy",
            "type": "diagnosis",
            "label": "审题陷阱 · 原词干扰",
            "dimension": "inference",
            "timestamp": stamp,
        }
        assert latest_diagnosis_focus([legacy])["code"] == "exact_word_trap"
        legacy_number = {"type": "diagnosis", "dimension": "number", "label": "", "timestamp": stamp}
        assert latest_diagnosis_focus([legacy_number])["code"] == "number_confusion"

        # Today's already-decided plan stays stable while the focus for tomorrow follows the latest diagnosis.
        service = LearningService(store)
        user_id = "learner-adaptive"
        p0 = service.profile(user_id=user_id)
        initial_kinds = [item["kind"] for item in p0["today_plan"]]
        assert p0["planning"]["diagnosisCode"] is None
        assert p0["planning"]["nextDay"]["task"] is None

        service.append_event(
            {
                "type": "diagnosis",
                "code": "exact_word_trap",
                "label": "审题陷阱 · 原词干扰",
                "dimension": "inference",
                "materialId": "museum-night-tour",
                "groupId": "museum-night-tour",
                "questionId": "museum-night-tour-q2",
                "reason": "错选复用了原词 library。",
                "providerUsed": "llm",
                "fallback": False,
            },
            user_id=user_id,
            event_time=now + timedelta(seconds=1),
        )
        p1 = service.profile(user_id=user_id)
        next1 = p1["planning"]["nextDay"]
        assert next1["diagnosisCode"] == "exact_word_trap"
        assert next1["diagnosisLabel"] == "审题陷阱 · 原词干扰"
        assert next1["diagnosis"]["providerUsed"] == "llm" and next1["diagnosis"]["fallback"] is False
        assert next1["task"]["kind"] == "targeted_practice"
        assert next1["task"]["targetErrorCode"] == "exact_word_trap"
        assert "原词干扰" in next1["task"]["title"]
        assert next1["mapping"]["materialId"] == next1["task"]["materialId"]
        assert next1["mapping"]["questionNumber"] is not None
        assert [item["kind"] for item in p1["today_plan"]] == initial_kinds, "today's decided plan should not be rewritten mid-day"
        assert p1["planning"]["targetedTaskId"] is None

        service.append_event(
            {
                "type": "diagnosis",
                "code": "number_confusion",
                "label": "数字信息 · 时间/频率混淆",
                "dimension": "number",
                "materialId": "museum-night-tour",
                "groupId": "museum-night-tour",
                "questionId": "museum-night-tour-q3",
                "reason": "时间信息混淆。",
                "providerUsed": "rules",
                "fallback": True,
            },
            user_id=user_id,
            event_time=now + timedelta(seconds=2),
        )
        p2 = service.profile(user_id=user_id)
        next2 = p2["planning"]["nextDay"]
        assert next2["diagnosisCode"] == "number_confusion"
        assert next2["diagnosis"]["providerUsed"] == "rules" and next2["diagnosis"]["fallback"] is True
        assert next2["task"]["targetErrorCode"] == "number_confusion"
        assert "数字信息" in next2["task"]["title"]
        assert next2["task"]["materialId"] != next1["task"]["materialId"]
        assert [item["kind"] for item in p2["today_plan"]] == initial_kinds

        # Clearing today's decision cache regenerates today's plan with the latest diagnosis task.
        service.planner.update_settings(user_id, (date.today() + timedelta(days=30)).isoformat(), 15)
        p3 = service.profile(user_id=user_id)
        assert p3["planning"]["targetedTaskId"] == "targeted_practice_number_confusion"
        assert len(p3["today_plan"]) == 3
        adaptive_task = next(item for item in p3["today_plan"] if item["kind"] == "targeted_practice")
        assert adaptive_task["targetErrorCode"] == "number_confusion"
        allowed = {item["materialId"] for item in p3["today_plan"]}
        assert validate_plan(
            p3["today_plan"],
            stage=p3["planning"]["stage"],
            budget_minutes=15,
            allowed_materials=allowed,
            expected_count=len(p3["today_plan"]),
        ) == []

        # Tomorrow's context: default provider is llm, it must carry the diagnosis target, and only copies numbers.
        tomorrow = date.today() + timedelta(days=1)
        tomorrow_events = service.list_events(user_id=user_id, include_archived=True)
        bundle = build_adaptive_bundle(tomorrow_events, store)
        target_task = bundle["task"]
        candidates = [
            target_task,
            task("weak_dimension", "weak_dimension", 6, 3),
            task("blind_recall", "blind_recall", 5, 5),
            task("shadow_once", "shadow", 4, 4),
        ]
        tomorrow_context = {
            "date": tomorrow.isoformat(),
            "dailyMinutes": 15,
            "dueCards": [],
            "upcomingCards": [],
            "candidates": candidates,
            "diagnosisFocus": bundle["focus"],
            "targetedTask": target_task,
            "allowedMaterialIds": sorted({item["materialId"] for item in candidates}),
        }
        seen_selector = {}

        def selector(context: dict, selectable: list[dict], count: int) -> list[dict]:
            seen_selector["candidates"] = selectable
            seen_selector["focus"] = context.get("diagnosisFocus")
            chosen = [selectable[0]] + selectable[1:count]
            return [{"id": item["id"], "reason": "模型理由：承接最近错因，安排同类题迁移。"} for item in chosen]

        llm_agent = PlanningAgent(temp / "plans-llm.json", llm_selector=selector)
        llm_agent.update_settings("tomorrow-learner", (date.today() + timedelta(days=30)).isoformat(), 15)
        llm_result = llm_agent.plan("tomorrow-learner", tomorrow_context)
        assert llm_result["planning"]["requestedProvider"] == "llm"
        assert llm_result["planning"]["providerUsed"] == "llm"
        assert len(seen_selector["candidates"]) == 4, "LLM selector should choose from a larger candidate pool"
        assert seen_selector["focus"]["code"] == "number_confusion"
        assert llm_result["planning"]["targetedTaskId"] == "targeted_practice_number_confusion"
        assert any(item["kind"] == "targeted_practice" for item in llm_result["today_plan"])
        for selected in llm_result["today_plan"]:
            original = next(item for item in candidates if item["id"] == selected["id"])
            for numeric in ("estimatedMinutes", "progress", "target", "targetStep"):
                assert selected[numeric] == original[numeric]

        # A selector that ignores the diagnosis focus is rejected and falls back to the rule plan, which includes it.
        bad_agent = PlanningAgent(
            temp / "plans-bad.json",
            llm_selector=lambda _context, selectable, count: [
                {"id": item["id"], "reason": "忽略诊断"} for item in selectable[1:count + 1]
            ],
        )
        bad_agent.update_settings("bad-learner", (date.today() + timedelta(days=30)).isoformat(), 15)
        bad_result = bad_agent.plan("bad-learner", tomorrow_context)
        assert bad_result["planning"]["requestedProvider"] == "llm"
        assert bad_result["planning"]["providerUsed"] == "rules"
        assert bad_result["planning"]["fallbackReason"] == "llm_missing_diagnosis_focus"
        assert any(item["kind"] == "targeted_practice" for item in bad_result["today_plan"])

        # Pre-exam remains review-card-only, even when a diagnosis focus exists.
        pre_agent = PlanningAgent(temp / "plans-pre.json")
        pre_agent.update_settings("pre-learner", (date.today() + timedelta(days=2)).isoformat(), 25)
        pre_context = {
            **tomorrow_context,
            "dueCards": [{"id": "card-pre", "materialId": "museum-night-tour", "evidence": 2, "due": True}],
            "candidates": candidates,
        }
        pre_result = pre_agent.plan("pre-learner", pre_context)
        assert pre_result["planning"]["stage"] == "pre_exam"
        assert all(item["kind"] == "review_card" for item in pre_result["today_plan"])
        assert pre_result["planning"]["nextDay"]["task"] is None
        assert "考前" in pre_result["planning"]["nextDay"]["reason"]
    finally:
        if previous_provider is not None:
            os.environ["TINGDIAN_PLAN_PROVIDER"] = previous_provider
        shutil.rmtree(temp, ignore_errors=True)

    print("Adaptive planning tests passed: 9-code error→question mapping, tomorrow focus changes, default LLM selector, diagnosis guard and pre-exam restriction.")


if __name__ == "__main__":
    main()

