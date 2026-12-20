from __future__ import annotations

import json
import math
import os
import tempfile
import threading
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

from .ai_pipeline import EnrichmentService, allow_external_ai


UTC = timezone.utc
STAGES = {
    "foundation": {
        "label": "基础期",
        "allowed_kinds": {"weak_dimension", "targeted_practice", "review_card", "blind_recall", "shadow", "material_practice"},
        "description": "打牢语音辨识与题型基础",
    },
    "reinforcement": {
        "label": "强化期",
        "allowed_kinds": {"weak_dimension", "targeted_practice", "review_card", "blind_recall", "shadow", "exam_drill", "material_practice"},
        "description": "围绕弱项强化并加入限时训练",
    },
    "sprint": {
        "label": "冲刺期",
        "allowed_kinds": {"weak_dimension", "targeted_practice", "review_card", "blind_recall", "shadow", "exam_drill"},
        "description": "以错题和高频卡点为主，减少新输入",
    },
    "pre_exam": {
        "label": "考前",
        "allowed_kinds": {"review_card"},
        "description": "只保留错题复习卡，维持轻量回忆",
    },
}
KIND_ALIASES = {"relisten": "blind_recall", "due_review": "review_card"}


def next_day(value: str) -> str:
    return (date.fromisoformat(value) + timedelta(days=1)).isoformat()


def safe_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("date 必须是 YYYY-MM-DD") from exc


class PlanValidationError(ValueError):
    def __init__(self, errors: list[dict]):
        self.errors = errors
        super().__init__(", ".join(item["code"] for item in errors))


def stage_for_days(days_to_exam: int) -> str:
    if days_to_exam > 21:
        return "foundation"
    if days_to_exam >= 8:
        return "reinforcement"
    if days_to_exam >= 3:
        return "sprint"
    return "pre_exam"


def validate_plan(
    plan: list[dict],
    *,
    stage: str,
    budget_minutes: int,
    allowed_materials: set[str],
    expected_count: int,
) -> list[dict]:
    errors: list[dict] = []

    def add(code: str, message: str, task_id: str | None = None) -> None:
        errors.append({"code": code, "message": message, "taskId": task_id})

    if not isinstance(plan, list) or len(plan) != expected_count:
        add("E_COUNT", f"任务数量必须为 {expected_count}")
    allowed_kinds = STAGES[stage]["allowed_kinds"]
    seen_ids: set[str] = set()
    total_minutes = 0
    for task in plan if isinstance(plan, list) else []:
        task_id = str(task.get("id") or "")
        kind = str(task.get("kind") or "")
        if kind not in allowed_kinds:
            add("E_KINDS", f"阶段 {stage} 不允许任务类型 {kind}", task_id)
        if not task_id or task_id in seen_ids:
            add("E_DUP", f"任务 id 缺失或重复：{task_id}", task_id)
        seen_ids.add(task_id)
        material_id = task.get("materialId")
        if not material_id or material_id not in allowed_materials:
            add("E_MATERIAL", f"材料不在允许列表：{material_id}", task_id)
        step = task.get("targetStep")
        if isinstance(step, bool) or not isinstance(step, int) or not 1 <= step <= 6:
            add("E_STEP", f"targetStep 非法：{step}", task_id)
        title = str(task.get("title") or "").strip()
        reason = str(task.get("reason") or "").strip()
        if not title or not reason or len(title) > 120 or len(reason) > 240:
            add("E_TEXT", "title/reason 缺失或超长", task_id)
        target = task.get("target")
        progress = task.get("progress")
        if isinstance(target, bool) or not isinstance(target, int) or target <= 0:
            add("E_TARGET", f"target 非法：{target}", task_id)
        elif isinstance(progress, bool) or not isinstance(progress, int) or progress < 0 or progress > target:
            add("E_TARGET", f"progress 非法：{progress}/{target}", task_id)
        elif bool(task.get("completed")) != (progress >= target):
            add("E_TARGET", "completed 与 progress 不一致", task_id)
        minutes = task.get("estimatedMinutes")
        if isinstance(minutes, bool) or not isinstance(minutes, (int, float)) or not math.isfinite(minutes) or minutes <= 0:
            add("E_NUMERIC", f"estimatedMinutes 非法：{minutes}", task_id)
        else:
            total_minutes += float(minutes)
    if total_minutes > budget_minutes + 1e-6:
        add("E_BUDGET", f"总时长 {total_minutes:g} 超过每日预算 {budget_minutes}")
    return errors


class PlanningAgent:
    def __init__(
        self,
        plans_path: Path,
        *,
        llm_selector: Callable[[dict, list[dict], int], list[dict]] | None = None,
    ):
        self.plans_path = Path(plans_path)
        self.plans_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.plans_path.exists():
            self._atomic_write({})
        self.llm_selector = llm_selector
        self._lock = threading.RLock()

    def _atomic_write(self, payload: dict) -> None:
        fd, temporary = tempfile.mkstemp(prefix=f".{self.plans_path.name}.", dir=str(self.plans_path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, ensure_ascii=False, indent=2)
            os.replace(temporary, self.plans_path)
        except Exception:
            try:
                os.unlink(temporary)
            except OSError:
                pass
            raise

    def _read(self) -> dict:
        try:
            payload = json.loads(self.plans_path.read_text(encoding="utf-8"))
            return payload if isinstance(payload, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def get_record(self, user_id: str) -> dict | None:
        with self._lock:
            return self._read().get(user_id)

    def update_settings(self, user_id: str, exam_date: str, daily_minutes: int) -> dict:
        parsed = safe_date(exam_date)
        if parsed < date.today():
            raise ValueError("考试日期不能早于今天")
        if isinstance(daily_minutes, bool) or not isinstance(daily_minutes, int) or not 5 <= daily_minutes <= 120:
            raise ValueError("每日学习分钟数必须是 5–120 的整数")
        with self._lock:
            data = self._read()
            record = data.setdefault(user_id, self._default_record(parsed.isoformat()))
            record["examDate"] = parsed.isoformat()
            record["dailyMinutes"] = daily_minutes
            record["current"] = None
            data[user_id] = record
            self._atomic_write(data)
            return record

    @staticmethod
    def _default_record(exam_date: str) -> dict:
        return {"examDate": exam_date, "dailyMinutes": 15, "current": None, "snapshots": []}

    def plan(self, user_id: str, context: dict) -> dict:
        today_value = context["date"]
        today_date = safe_date(today_value)
        with self._lock:
            data = self._read()
            record = data.get(user_id)
            if not record:
                record = self._default_record((today_date + timedelta(days=30)).isoformat())
                data[user_id] = record
            exam_date = safe_date(record.get("examDate") or (today_date + timedelta(days=30)).isoformat())
            days_to_exam = max(0, (exam_date - today_date).days)
            stage = stage_for_days(days_to_exam)
            configured_minutes = int(record.get("dailyMinutes") or 15)
            budget = min(configured_minutes, 10) if stage == "pre_exam" else configured_minutes

            candidate_pool = self._prepare_candidates(context, stage, budget, days_to_exam)
            yesterday = (today_date - timedelta(days=1)).isoformat()
            yesterday_snapshot = next(
                (item for item in record.get("snapshots", []) if item.get("date") == yesterday),
                None,
            )
            yesterday_rate = None
            if yesterday_snapshot and yesterday_snapshot.get("plan"):
                plan_items = yesterday_snapshot["plan"]
                yesterday_rate = sum(1 for item in plan_items if item.get("completed")) / len(plan_items)
            requested_count = self._target_count(stage, yesterday_rate, len(candidate_pool))
            budgeted_count = self._budgeted_count(candidate_pool, requested_count, budget)
            rule_candidates = self._limit_candidates(candidate_pool, budgeted_count, stage)
            target_count = len(rule_candidates)
            rule_plan = [self._with_rule_reason(dict(task), stage, days_to_exam) for task in rule_candidates]
            allowed_materials = set(context.get("allowedMaterialIds") or [])
            allowed_materials.update(str(task.get("materialId")) for task in candidate_pool if task.get("materialId"))
            allowed_materials.update(str(task.get("materialId")) for task in rule_plan if task.get("materialId"))
            requested_provider = os.environ.get("TINGDIAN_PLAN_PROVIDER", "llm").strip().lower()

            cached = record.get("current")
            plan_result = None
            provider_used = "rules"
            fallback_reason = None
            if cached and cached.get("date") == today_value:
                plan_result = self._rehydrate_cached(cached.get("plan", []), candidate_pool, allowed_materials, stage, budget, target_count)
                if plan_result:
                    provider_used = cached.get("providerUsed", "rules")
                    fallback_reason = cached.get("fallbackReason")

            if plan_result is None:
                if requested_provider == "llm":
                    llm_context = {
                        **context,
                        "daysToExam": days_to_exam,
                        "dailyMinutes": budget,
                        "yesterdayCompletion": yesterday_rate,
                        "dueCardCount": len(context.get("dueCards") or []),
                    }
                    llm_plan, llm_fallback = self._try_llm_plan(llm_context, candidate_pool, target_count, stage, budget, allowed_materials)
                    if llm_plan:
                        plan_result = llm_plan
                        provider_used = "llm"
                    else:
                        fallback_reason = llm_fallback
                if plan_result is None:
                    plan_result = rule_plan
                    provider_used = "rules"
                    rule_errors = validate_plan(rule_plan, stage=stage, budget_minutes=budget, allowed_materials=allowed_materials, expected_count=target_count)
                    if rule_errors:
                        raise PlanValidationError(rule_errors)

            current = {
                "date": today_value,
                "daysToExam": days_to_exam,
                "stage": stage,
                "providerUsed": provider_used,
                "requestedProvider": requested_provider,
                "fallbackReason": fallback_reason,
                "budgetMinutes": budget,
                "targetCount": target_count,
                "plan": plan_result,
                "decidedAt": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            }
            record["current"] = current
            snapshots = [item for item in record.get("snapshots", []) if item.get("date") != today_value]
            snapshots.append(
                {
                    "date": today_value,
                    "stage": stage,
                    "provider": provider_used,
                    "dailyMinutes": budget,
                    "plan": plan_result,
                }
            )
            record["snapshots"] = sorted(snapshots, key=lambda item: item.get("date", ""))[-14:]
            data[user_id] = record
            self._atomic_write(data)

        stage_info = STAGES[stage]
        diagnosis_focus = context.get("diagnosisFocus") or None
        tomorrow_date = today_date + timedelta(days=1)
        tomorrow_days = max(0, (exam_date - tomorrow_date).days)
        tomorrow_stage = stage_for_days(tomorrow_days)
        tomorrow_stage_info = STAGES[tomorrow_stage]
        next_task = None
        next_reason = "暂无最近错题诊断，明日继续按薄弱维度与阶段规则规划。"
        next_mapping = None
        if diagnosis_focus:
            candidate_task = context.get("targetedTask")
            if tomorrow_stage == "pre_exam":
                next_reason = f"明日进入考前阶段，只保留错题复习卡；本次错因「{diagnosis_focus.get('label')}」不新增新题。"
            else:
                next_task = candidate_task if isinstance(candidate_task, dict) and candidate_task.get("kind") == "targeted_practice" else None
                if next_task:
                    next_reason = str(next_task.get("reason") or "承接最近错因安排同类题迁移练习。")
                    next_mapping = {
                        "errorCode": diagnosis_focus.get("code"),
                        "materialId": next_task.get("materialId"),
                        "questionId": next_task.get("questionId"),
                        "questionNumber": next_task.get("questionNumber"),
                    }
                else:
                    next_reason = "最近有错题诊断，但暂未找到可用的同考法练习材料。"
        next_day = {
            "date": tomorrow_date.isoformat(),
            "daysToExam": tomorrow_days,
            "stage": tomorrow_stage,
            "stageLabel": tomorrow_stage_info["label"],
            "diagnosis": diagnosis_focus,
            "diagnosisCode": diagnosis_focus.get("code") if diagnosis_focus else None,
            "diagnosisLabel": diagnosis_focus.get("label") if diagnosis_focus else None,
            "task": next_task,
            "mapping": next_mapping,
            "reason": next_reason,
        }
        applied_target = next((item for item in plan_result if item.get("kind") == "targeted_practice"), None)
        return {
            "today_plan": plan_result,
            "daily_goal": {
                "minutes": budget,
                "configuredMinutes": configured_minutes,
                "questions": 0 if stage == "pre_exam" else 3,
                "shadow_sentences": 1 if stage != "pre_exam" else 0,
                "description": f"{stage_info['label']}：{stage_info['description']}，约 {budget} 分钟",
                "examDate": exam_date.isoformat(),
                "daysToExam": days_to_exam,
                "stage": stage,
                "stageLabel": stage_info["label"],
                "provider": provider_used,
                "fallbackReason": fallback_reason,
            },
            "planning": {
                "stage": stage,
                "stageLabel": stage_info["label"],
                "daysToExam": days_to_exam,
                "examDate": exam_date.isoformat(),
                "providerUsed": provider_used,
                "requestedProvider": requested_provider,
                "fallbackReason": fallback_reason,
                "diagnosisCode": diagnosis_focus.get("code") if diagnosis_focus else None,
                "targetedTaskId": applied_target.get("id") if applied_target else None,
                "nextDay": next_day,
            },
        }

    def _prepare_candidates(self, context: dict, stage: str, budget: int, days_to_exam: int) -> list[dict]:
        allowed_kinds = STAGES[stage]["allowed_kinds"]
        raw = []
        for item in context.get("candidates", []):
            task = dict(item)
            task["kind"] = KIND_ALIASES.get(task.get("kind"), task.get("kind"))
            if task.get("kind") not in allowed_kinds:
                continue
            raw.append(task)

        if stage == "pre_exam":
            review_tasks = [task for task in raw if task.get("kind") == "review_card"]
            if not review_tasks and context.get("dueCards"):
                card = context["dueCards"][0]
                review_tasks = [self._review_task(card, "review_card")]
            if not review_tasks and context.get("upcomingCards"):
                card = context["upcomingCards"][0]
                review_tasks = [self._review_task(card, "review_card")]
            raw = review_tasks[:1]
        elif stage in {"sprint"} and not any(task.get("kind") == "exam_drill" for task in raw):
            # Sprint eligible kinds still prioritize existing weak-point/review tasks; no numeric change.
            pass

        fitted: list[dict] = []
        for task in raw:
            minutes = task.get("estimatedMinutes")
            if not isinstance(minutes, (int, float)) or isinstance(minutes, bool) or minutes <= 0:
                minutes = 2
            minutes = min(int(minutes), budget)
            if minutes < 1:
                continue
            task["estimatedMinutes"] = minutes
            fitted.append(task)
        return fitted

    @staticmethod
    def _review_task(card: dict, kind: str) -> dict:
        return {
            "id": "due_review" if card.get("due") else "upcoming_review",
            "kind": kind,
            "title": "复习 1 张错题卡",
            "subtitle": "按艾宾浩斯节奏处理最优先的错题",
            "targetStep": 5,
            "materialId": card.get("materialId") or "campus-service",
            "sentenceIndex": card.get("evidence"),
            "progress": 0,
            "target": 1,
            "completed": False,
            "estimatedMinutes": 5,
        }

    @staticmethod
    def _target_count(stage: str, yesterday_rate: float | None, available: int) -> int:
        if stage == "pre_exam":
            return min(available, 2)
        desired = 2 if yesterday_rate is not None and yesterday_rate < 0.5 else 3
        return min(available, desired)

    @staticmethod
    def _budgeted_count(candidates: list[dict], requested: int, budget: int) -> int:
        durations = sorted((float(item.get("estimatedMinutes") or 0) for item in candidates), reverse=True)
        count = min(max(0, requested), len(durations))
        while count > 0 and sum(durations[:count]) > budget + 1e-6:
            count -= 1
        return count

    @staticmethod
    def _limit_candidates(candidates: list[dict], target_count: int, stage: str) -> list[dict]:
        if len(candidates) <= target_count:
            return candidates
        if stage == "pre_exam":
            return [task for task in candidates if task.get("kind") == "review_card"][:target_count]
        return candidates[:target_count]

    @staticmethod
    def _with_rule_reason(task: dict, stage: str, days_to_exam: int) -> dict:
        label = STAGES[stage]["label"]
        kind = task.get("kind")
        if stage == "pre_exam":
            reason = f"距离考试仅 {days_to_exam} 天，{label}阶段只保留错题复习卡，保持轻量回忆，不开启新题海。"
        elif kind == "weak_dimension":
            reason = f"当前处于{label}，优先用短任务修补最容易失分的薄弱维度。"
        elif kind == "targeted_practice":
            reason = task.get("reason") or "承接最近诊断结果，安排同考法迁移练习。"
        elif kind in {"review_card", "blind_recall"}:
            reason = f"{label}阶段用间隔复习和遮原文复听巩固已经接触过的声音线索。"
        else:
            reason = f"{label}阶段保持跟读强度，帮助把听懂的声音转化为稳定辨认。"
        task["reason"] = reason
        return task

    def _rehydrate_cached(
        self,
        cached_plan: list[dict],
        candidates: list[dict],
        allowed_materials: set[str],
        stage: str,
        budget: int,
        target_count: int,
    ) -> list[dict] | None:
        candidate_map = {task.get("id"): task for task in candidates}
        result = []
        for cached in cached_plan:
            candidate = candidate_map.get(cached.get("id"))
            if not candidate:
                return None
            result.append({**candidate, "reason": cached.get("reason") or candidate.get("reason") or "按当日计划执行"})
        errors = validate_plan(result, stage=stage, budget_minutes=budget, allowed_materials=allowed_materials, expected_count=target_count)
        return result if not errors else None

    def _try_llm_plan(
        self,
        context: dict,
        candidates: list[dict],
        target_count: int,
        stage: str,
        budget: int,
        allowed_materials: set[str],
    ) -> tuple[list[dict] | None, str | None]:
        if not self.llm_selector and not allow_external_ai():
            return None, "external_ai_disabled"
        if not candidates:
            return None, "no_candidates"
        try:
            if self.llm_selector is not None:
                selections = self.llm_selector(context, candidates, target_count)
            else:
                selections = self._call_llm(context, candidates, target_count, stage)
        except Exception as exc:
            return None, f"llm_error:{type(exc).__name__}"
        if not isinstance(selections, list) or len(selections) != target_count:
            return None, "llm_invalid_count"
        candidate_map = {task.get("id"): task for task in candidates}
        result = []
        seen: set[str] = set()
        for selection in selections:
            if not isinstance(selection, dict):
                return None, "llm_invalid_selection"
            task_id = str(selection.get("id") or "")
            if task_id in seen or task_id not in candidate_map:
                return None, "llm_duplicate_or_unknown_task"
            seen.add(task_id)
            task = dict(candidate_map[task_id])
            task["reason"] = str(selection.get("reason") or "").strip()
            result.append(task)
        focus = context.get("diagnosisFocus") or {}
        focus_code = focus.get("code") if isinstance(focus, dict) else None
        if focus_code:
            required_ids = {
                task.get("id") for task in candidates
                if task.get("kind") == "targeted_practice" and task.get("targetErrorCode") == focus_code
            }
            if required_ids and not (seen & required_ids):
                return None, "llm_missing_diagnosis_focus"
        errors = validate_plan(result, stage=stage, budget_minutes=budget, allowed_materials=allowed_materials, expected_count=target_count)
        if errors:
            return None, "validation_failed:" + ",".join(sorted({item["code"] for item in errors}))
        return result, None

    @staticmethod
    def _call_llm(context: dict, candidates: list[dict], target_count: int, stage: str) -> list[dict]:
        provider = EnrichmentService._active_llm_provider()
        if provider == "deepseek":
            api_key = os.environ.get("DEEPSEEK_API_KEY", "")
            base_url = os.environ.get("TINGDIAN_LLM_BASE_URL", "https://api.deepseek.com")
            model = os.environ.get("TINGDIAN_LLM_MODEL") or "deepseek-chat"
        elif provider == "openai":
            api_key = os.environ.get("OPENAI_API_KEY", "")
            base_url = os.environ.get("TINGDIAN_OPENAI_BASE_URL") or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1"
            model = os.environ.get("TINGDIAN_LLM_MODEL") or "gpt-4.1-mini"
        else:
            raise RuntimeError("未配置 LLM provider")
        system = (
            "你是四六级备考计划选择器。只能从候选任务中选择，不得修改任务数量、分钟数、进度、目标、材料或步骤等数值字段。"
            f"必须选择恰好 {target_count} 个互不重复的候选任务，并为每个任务写一句中文理由。"
            "若 diagnosisFocus 非空且候选中有 targeted_practice 的同错因任务，必须选择该任务，并在理由中说明如何承接最近错因进行迁移训练。"
            '只返回 JSON：{"selections":[{"id":"候选id","reason":"中文理由"}]}。'
        )
        required_diagnosis_id = next(
            (
                item.get("id") for item in candidates
                if item.get("kind") == "targeted_practice"
                and isinstance(context.get("diagnosisFocus"), dict)
                and item.get("targetErrorCode") == context["diagnosisFocus"].get("code")
            ),
            None,
        )
        user = json.dumps(
            {
                "stage": stage,
                "daysToExam": context.get("daysToExam"),
                "dailyMinutes": context.get("dailyMinutes"),
                "weakest": context.get("weakest"),
                "dueCardCount": context.get("dueCardCount", 0),
                "yesterdayCompletion": context.get("yesterdayCompletion"),
                "diagnosisFocus": context.get("diagnosisFocus"),
                "requiredDiagnosisTaskId": required_diagnosis_id,
                "candidates": candidates,
                "requiredCount": target_count,
            },
            ensure_ascii=False,
        )
        payload = {
            "model": model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "response_format": {"type": "json_object"},
            "temperature": 0.1,
            "max_tokens": 900,
        }
        request = urllib.request.Request(
            f"{base_url.rstrip('/')}/chat/completions",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            body = json.loads(response.read().decode("utf-8"))
        content = body.get("choices", [{}])[0].get("message", {}).get("content", "{}")
        parsed = json.loads(content)
        return parsed.get("selections") if isinstance(parsed.get("selections"), list) else []
