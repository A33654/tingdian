from __future__ import annotations

import json
import os
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.planning import PlanningAgent, STAGES, stage_for_days, validate_plan


def task(task_id: str, kind: str, minutes: int = 5, step: int = 3) -> dict:
    return {
        "id": task_id,
        "kind": kind,
        "title": f"任务 {task_id}",
        "subtitle": "合成任务",
        "targetStep": step,
        "materialId": "campus-service",
        "sentenceIndex": 0,
        "progress": 0,
        "target": 1,
        "completed": False,
        "estimatedMinutes": minutes,
    }


def context(today: date, *, due: bool = True) -> dict:
    due_cards = [
        {"id": "card-1", "materialId": "campus-service", "evidence": 2, "due": True}
    ] if due else []
    return {
        "date": today.isoformat(),
        "dailyMinutes": 15,
        "dueCards": due_cards,
        "upcomingCards": [{"id": "card-up", "materialId": "campus-service", "evidence": 1, "due": False}],
        "candidates": [
            task("weak_dimension", "weak_dimension", 6, 3),
            task("due_review", "review_card", 5, 5) if due else task("blind_recall", "relisten", 5, 5),
            task("shadow_once", "shadow", 4, 4),
        ],
        "allowedMaterialIds": ["campus-service"],
    }


def set_exam_date(agent: PlanningAgent, user_id: str, today: date, days: int, minutes: int = 15) -> None:
    exam = (today + timedelta(days=days)).isoformat()
    agent.update_settings(user_id, exam, minutes)


def main() -> None:
    temp = ROOT / ".test-planning-tmp"
    if temp.exists():
        shutil.rmtree(temp)
    temp.mkdir()
    previous_plan_provider = os.environ.get("TINGDIAN_PLAN_PROVIDER")
    os.environ["TINGDIAN_PLAN_PROVIDER"] = "rules"
    try:
        today = date.today()
        agent = PlanningAgent(temp / "plans.json")
        cases = []

        # Cases 1-6: stage boundaries and whitelist.
        for index, (days, expected_stage) in enumerate([
            (30, "foundation"), (22, "foundation"), (21, "reinforcement"),
            (8, "reinforcement"), (7, "sprint"), (3, "sprint"),
        ], start=1):
            user = f"learner-plan-{index}"
            set_exam_date(agent, user, today, days)
            result = agent.plan(user, context(today))
            plan = result["today_plan"]
            assert result["planning"]["stage"] == expected_stage
            assert len(plan) == 3
            assert all(item["kind"] in STAGES[expected_stage]["allowed_kinds"] for item in plan)
            assert sum(item["estimatedMinutes"] for item in plan) <= 15
            assert all(item.get("reason") for item in plan)
            cases.append((user, days, expected_stage, len(plan)))

        # Case 7: 2 days before exam, only review cards remain, budget capped at 10.
        user7 = "learner-plan-7"
        set_exam_date(agent, user7, today, 2, minutes=25)
        result7 = agent.plan(user7, context(today, due=True))
        assert result7["planning"]["stage"] == "pre_exam"
        assert result7["daily_goal"]["minutes"] == 10
        assert result7["daily_goal"]["questions"] == 0
        assert result7["daily_goal"]["shadow_sentences"] == 0
        assert len(result7["today_plan"]) >= 1
        assert all(item["kind"] == "review_card" for item in result7["today_plan"])
        assert all("复习卡" in item["reason"] for item in result7["today_plan"])
        assert sum(item["estimatedMinutes"] for item in result7["today_plan"]) <= 10
        assert all("不能" not in item["title"] for item in result7["today_plan"])

        # Case 8: 1 day before exam with only an upcoming card, still show review cards only.
        user8 = "learner-plan-8"
        set_exam_date(agent, user8, today, 1)
        ctx8 = context(today, due=False)
        result8 = agent.plan(user8, ctx8)
        assert result8["planning"]["stage"] == "pre_exam"
        assert len(result8["today_plan"]) == 1
        assert result8["today_plan"][0]["id"] == "upcoming_review"
        assert all(item["kind"] == "review_card" for item in result8["today_plan"])
        assert sum(item["estimatedMinutes"] for item in result8["today_plan"]) <= 10

        # No review cards available: do not fabricate a task or fall back to recall/shadow.
        ctx8["upcomingCards"] = []
        empty_result = agent.plan(user8, ctx8)
        assert empty_result["today_plan"] == []
        assert empty_result["daily_goal"]["minutes"] == 10

        # Case 9: yesterday completion 1/3 reduces today's target count to 2.
        user9 = "learner-plan-9"
        set_exam_date(agent, user9, today, 14)
        data = agent._read()
        data[user9]["snapshots"] = [
            {
                "date": (today - timedelta(days=1)).isoformat(),
                "stage": "reinforcement",
                "provider": "rules",
                "dailyMinutes": 15,
                "plan": [
                    {**task("a", "weak_dimension"), "completed": True, "progress": 1, "target": 1},
                    {**task("b", "review_card"), "completed": False},
                    {**task("c", "shadow"), "completed": False},
                ],
            }
        ]
        agent._atomic_write(data)
        result9 = agent.plan(user9, context(today, due=False))
        assert len(result9["today_plan"]) == 2

        # Case 10: yesterday completion 3/3 keeps three tasks and snapshots stay <= 14 days.
        user10 = "learner-plan-10"
        set_exam_date(agent, user10, today, 14)
        data = agent._read()
        old_snapshots = [
            {"date": (today - timedelta(days=offset)).isoformat(), "stage": "reinforcement", "provider": "rules", "dailyMinutes": 15, "plan": []}
            for offset in range(15, 1, -1)
        ]
        old_snapshots.append(
            {
                "date": (today - timedelta(days=1)).isoformat(),
                "stage": "reinforcement", "provider": "rules", "dailyMinutes": 15,
                "plan": [
                    {**task("a", "weak_dimension"), "completed": True, "progress": 1, "target": 1},
                    {**task("b", "review_card"), "completed": True, "progress": 1, "target": 1},
                    {**task("c", "shadow"), "completed": True, "progress": 1, "target": 1},
                ],
            }
        )
        data[user10]["snapshots"] = old_snapshots
        agent._atomic_write(data)
        result10 = agent.plan(user10, context(today))
        assert len(result10["today_plan"]) == 3
        assert len(agent.get_record(user10)["snapshots"]) <= 14

        # Case 11: LLM may choose ids and reasons only; all numeric fields come from server candidates.
        os.environ.pop("TINGDIAN_PLAN_PROVIDER", None)
        valid_selector = lambda ctx, candidates, count: [
            {"id": item["id"], "reason": f"模型理由：选择 {item['kind']}"}
            for item in candidates[:count]
        ]
        llm_agent = PlanningAgent(temp / "plans-llm.json", llm_selector=valid_selector)
        user11 = "learner-plan-11"
        set_exam_date(llm_agent, user11, today, 14)
        expected_context = context(today)
        result11 = llm_agent.plan(user11, expected_context)
        assert result11["planning"]["requestedProvider"] == "llm"
        assert result11["planning"]["providerUsed"] == "llm"
        assert all(item["reason"].startswith("模型理由") for item in result11["today_plan"])
        for selected in result11["today_plan"]:
            original = next(item for item in expected_context["candidates"] if item["id"] == selected["id"])
            for numeric in ("estimatedMinutes", "progress", "target", "targetStep"):
                assert selected[numeric] == original[numeric]

        # Case 12: duplicate LLM selection fails validation and rolls back the whole plan to rules.
        invalid_selector = lambda ctx, candidates, count: [
            {"id": candidates[0]["id"], "reason": "重复选择"} for _ in range(count)
        ]
        bad_agent = PlanningAgent(temp / "plans-bad-llm.json", llm_selector=invalid_selector)
        user12 = "learner-plan-12"
        set_exam_date(bad_agent, user12, today, 14)
        result12 = bad_agent.plan(user12, context(today))
        assert result12["planning"]["providerUsed"] == "rules"
        assert "llm_duplicate" in (result12["planning"]["fallbackReason"] or "")
        assert len({item["id"] for item in result12["today_plan"]}) == len(result12["today_plan"])

        # Nine hard validation codes.
        base = [dict(item) for item in result12["today_plan"]]
        expected_count = len(base)
        codes = set()
        mutations = [
            lambda p: p[0].__setitem__("kind", "bogus"),
            lambda p: p[0].__setitem__("estimatedMinutes", 999),
            lambda p: p[0].__setitem__("materialId", "missing-material"),
            lambda p: p[1].__setitem__("id", p[0]["id"]),
            lambda p: None,
            lambda p: p[0].__setitem__("targetStep", 9),
            lambda p: p[0].__setitem__("reason", ""),
            lambda p: p[0].update({"progress": 2, "target": 1, "completed": False}),
            lambda p: p[0].__setitem__("estimatedMinutes", "five"),
        ]
        for index, mutate in enumerate(mutations):
            plan = [dict(item) for item in base]
            mutate(plan)
            count = expected_count + 1 if index == 4 else expected_count
            errors = validate_plan(
                plan, stage="reinforcement", budget_minutes=15,
                allowed_materials={"campus-service"}, expected_count=count,
            )
            codes.update(item["code"] for item in errors)
        assert codes == {"E_KINDS", "E_BUDGET", "E_MATERIAL", "E_DUP", "E_COUNT", "E_STEP", "E_TEXT", "E_TARGET", "E_NUMERIC"}, codes

        record = agent.get_record(user10)
        assert record and record["examDate"] and record["dailyMinutes"] == 15
        assert record["current"] and record["current"]["plan"]
    finally:
        if previous_plan_provider is None:
            os.environ.pop("TINGDIAN_PLAN_PROVIDER", None)
        else:
            os.environ["TINGDIAN_PLAN_PROVIDER"] = previous_plan_provider
        shutil.rmtree(temp, ignore_errors=True)

    print("Planning Agent acceptance passed: 12 synthetic learner states and 9 hard validation codes.")


if __name__ == "__main__":
    main()
