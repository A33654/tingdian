from __future__ import annotations

import json
import os
import shutil
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from eval_diagnosis import gate_report, score_records
from backend.adaptive_practice import latest_diagnosis_focus
from backend.diagnosis_ai import (
    DIAGNOSIS_CODES,
    DIAGNOSIS_CODE_ORDER,
    DiagnosisAI,
    diagnosis_dimension,
    verify_diagnosis,
)
from backend.learning_agent import LearningService
from backend.materials import MaterialStore


EVIDENCE_TEXT = (
    "Not yet. Actually, I've been putting off my term paper all week, "
    "so I'm going to stay in the library and finally get it done."
)
QUOTE = "stay in the library and finally get it done"


def make_context(selected: int = 0) -> dict:
    options = [
        "Visit the city library with friends",
        "Buy a new bike before Monday",
        "Stay in the library and finish his term paper",
        "Join a volunteer program on campus",
    ]
    return {
        "materialId": "campus-service",
        "questionId": "q-test",
        "questionNumber": 1,
        "questionType": "行动推断",
        "questionDimension": "inference",
        "stem": "What does the man plan to do this weekend?",
        "options": options,
        "answer": 2,
        "correctOption": options[2],
        "selected": selected,
        "selectedOption": options[selected],
        "evidenceSentenceIndex": 2,
        "evidenceText": EVIDENCE_TEXT,
        "annotations": [{"type": "辅音+元音连读", "title": "putting + off"}],
        "traps": ["原词陷阱"],
        "replacements": [{"from": options[2], "to": QUOTE}],
        "signals": ["actually", "so"],
        "learnerSignals": {"stuckCount": 0, "recallCount": 0, "annotationFeedbackCount": 0},
    }


def make_rule_result() -> dict:
    return {
        "materialId": "campus-service",
        "questionId": "q-test",
        "questionNumber": 1,
        "correct": False,
        "provider": "rules",
        "providerLabel": "本地规则引擎",
        "providerNote": "规则证据说明。",
        "primary": {
            "code": "option_trap",
            "label": "审题陷阱 · 原词陷阱",
            "dimension": "inference",
            "evidenceStrength": "medium",
            "evidenceLabel": "证据强度：中",
            "reason": "规则诊断理由。",
        },
        "secondary": [
            {"code": "synonym_miss", "label": "同义替换未识别", "dimension": "detail", "reason": "规则备选。"}
        ],
        "evidence": {
            "sentenceIndex": 2,
            "text": EVIDENCE_TEXT,
            "annotations": [{"type": "辅音+元音连读", "title": "putting + off"}],
            "signalWords": ["actually", "so"],
        },
        "nextSteps": [],
        "summary": "规则诊断理由。",
        "generatedAt": "2026-12-20T00:00:00Z",
    }


def valid_response(code: str = "exact_word_trap", quote: str = QUOTE, index: int = 2, reason: str | None = None) -> dict:
    return {
        "code": code,
        "reason": reason or f"错选项复用了原词，但依据句 “{quote}” 说明的是留在图书馆完成论文，并非参观。",
        "evidence_quote": quote,
        "evidence_sentence_index": index,
    }


def main() -> None:
    temp = ROOT / f".test-diagnosis-{uuid.uuid4().hex[:12]}"
    temp.mkdir(parents=True)
    tester_user = f"tester-{uuid.uuid4().hex[:12]}"
    previous_gate = os.environ.pop("TINGDIAN_ALLOW_EXTERNAL_AI", None)
    previous_provider = os.environ.pop("TINGDIAN_DIAGNOSIS_PROVIDER", None)
    try:
        assert len(DIAGNOSIS_CODES) == 9 and len(set(DIAGNOSIS_CODE_ORDER)) == 9
        for code in DIAGNOSIS_CODE_ORDER:
            assert diagnosis_dimension(code, "detail") in {"main_idea", "detail", "inference", "number", "scene_vocab", "phonetic"}

        context = make_context()
        rule = make_rule_result()

        # A verified model response replaces only the primary decision and keeps server-owned fields.
        calls = []
        def fake_call(system: str, user: str) -> dict:
            calls.append((system, user))
            return valid_response()

        ai = DiagnosisAI(llm_call=fake_call, respect_external_gate=False, cache_path=None)
        result = ai.diagnose(context, rule)
        meta = result["diagnosisMeta"]
        assert result["provider"] == "llm"
        assert result["primary"]["code"] == "exact_word_trap"
        assert result["primary"]["dimension"] == "inference"
        assert result["primary"]["reason"] == valid_response()["reason"]
        assert meta["attempted"] is True and meta["schemaValid"] is True
        assert meta["grounded"] is True and meta["verified"] is True and meta["fallback"] is False
        assert result["nextSteps"][0]["step"] == 3
        assert len(calls) == 1 and "示例" in calls[0][0]
        assert '"evidence"' in calls[0][1] and '"sentenceIndex": 2' in calls[0][1]

        # Every one of the 9 codes is accepted by the shared verifier and mapped to a safe dimension.
        for code in DIAGNOSIS_CODE_ORDER:
            raw = valid_response(code=code)
            verification = verify_diagnosis(raw, context)
            assert verification["verified"] is True, (code, verification)
            coded_ai = DiagnosisAI(
                llm_call=lambda _system, _user, code=code: valid_response(code=code),
                respect_external_gate=False,
                cache_path=None,
            )
            coded = coded_ai.diagnose(context, rule)
            assert coded["provider"] == "llm" and coded["primary"]["code"] == code
            assert coded["primary"]["label"] and coded["primary"]["dimension"]

        # Unknown code, fabricated quote, and a quote missing from reason all trigger full rollback.
        invalid_cases = [
            (valid_response(code="made_up"), "invalid_code", False, True),
            (valid_response(quote="The library is closed every weekend"), "ungrounded_quote", True, False),
            (
                valid_response(reason="依据句说明他计划留在图书馆完成论文，错选项只复用了 library 原词。"),
                "quote_not_in_reason",
                True,
                False,
            ),
            (valid_response(index=4), "evidence_index_mismatch", True, False),
        ]
        for raw, expected_reason, expected_schema, expected_grounded in invalid_cases:
            failing_ai = DiagnosisAI(
                llm_call=lambda _system, _user, raw=raw: raw,
                respect_external_gate=False,
                cache_path=None,
            )
            fallback = failing_ai.diagnose(context, rule)
            fallback_meta = fallback["diagnosisMeta"]
            assert fallback["provider"] == "rules" and fallback["primary"]["code"] == "option_trap"
            assert fallback_meta["fallback"] is True and fallback_meta["fallbackReason"] == expected_reason
            assert fallback_meta["schemaValid"] is expected_schema and fallback_meta["grounded"] is expected_grounded
            assert "本地规则引擎" in fallback["providerNote"]

        # Timeouts and provider errors fall back to the complete rule diagnosis.
        for exc, expected_reason in [(TimeoutError("slow"), "timeout"), (RuntimeError("down"), "llm_error:RuntimeError")]:
            def broken_call(_system: str, _user: str, exc=exc):
                raise exc
            broken = DiagnosisAI(llm_call=broken_call, respect_external_gate=False, cache_path=None).diagnose(context, rule)
            assert broken["provider"] == "rules"
            assert broken["diagnosisMeta"]["fallback"] is True
            assert broken["diagnosisMeta"]["fallbackReason"] == expected_reason

        # Successful responses are cached by provider, prompt, and context; another selected option misses cache.
        cache_path = temp / "diagnosis_cache.json"
        cache_calls = []
        cached_ai = DiagnosisAI(
            cache_path=cache_path,
            llm_call=lambda system, user: (cache_calls.append(user) or valid_response()),
            respect_external_gate=False,
        )
        first = cached_ai.diagnose(context, rule)
        second = cached_ai.diagnose(context, rule)
        assert len(cache_calls) == 1
        assert first["diagnosisMeta"]["cached"] is False and second["diagnosisMeta"]["cached"] is True
        changed = make_context(selected=1)
        cached_ai.diagnose(changed, rule)
        assert len(cache_calls) == 2

        reloaded = DiagnosisAI(
            cache_path=cache_path,
            llm_call=lambda _system, _user: (_ for _ in ()).throw(AssertionError("disk cache should avoid a second call")),
            respect_external_gate=False,
        )
        from_disk = reloaded.diagnose(context, rule)
        assert from_disk["provider"] == "llm" and from_disk["diagnosisMeta"]["cached"] is True

        # Disabling LLM or external AI never invokes the model and is not counted as a fallback.
        gated_calls = []
        gated = DiagnosisAI(
            llm_call=lambda system, user: (gated_calls.append(user) or valid_response()),
            respect_external_gate=True,
            cache_path=None,
        )
        gated_result = gated.diagnose(context, rule)
        assert gated_result["provider"] == "rules" and gated_result["diagnosisMeta"]["attempted"] is False
        assert gated_result["diagnosisMeta"]["fallback"] is False and not gated_calls
        forced_rules = DiagnosisAI(llm_call=fake_call, respect_external_gate=False, cache_path=None).diagnose(
            context, rule, use_llm=False
        )
        assert forced_rules["provider"] == "rules" and forced_rules["diagnosisMeta"]["attempted"] is False

        # LearningService integration: bundle includes all server evidence, and the LLM path is wired in.
        project = temp / "project"
        data = temp / "data"
        project.mkdir()
        store = MaterialStore(project, data_dir=data)
        material = {
            "id": "diagnosis-demo",
            "title": "Diagnosis Demo",
            "category": "短对话",
            "group_type": "短对话",
            "section_label": "短对话",
            "duration": 4,
            "sentences": [
                {
                    "id": "S01",
                    "index": 0,
                    "text": EVIDENCE_TEXT,
                    "start": 0,
                    "end": 4,
                    "annotations": [{"type": "辅音+元音连读", "title": "putting + off"}],
                }
            ],
            "questions": [
                {
                    "id": "q1",
                    "stem": "What does the man plan to do this weekend?",
                    "options": make_context()["options"],
                    "answer": 2,
                    "evidence": 0,
                    "type": "行动推断",
                    "replacements": [{"from": "Stay in the library and finish his term paper", "to": QUOTE}],
                    "traps": ["原词陷阱"],
                    "signals": ["actually", "so"],
                }
            ],
            "wordbook": [],
        }
        (store.library_dir / "diagnosis-demo.json").write_text(json.dumps(material, ensure_ascii=False), encoding="utf-8")
        service = LearningService(store)
        service.diagnosis_ai = DiagnosisAI(
            cache_path=None,
            llm_call=lambda _system, _user: valid_response(quote="stay in the library and finally get it done", index=0),
            respect_external_gate=False,
        )
        assert service.events_path.resolve() != (ROOT / "data" / "events.jsonl").resolve()
        integrated = service.diagnose({"groupId": "diagnosis-demo", "questionId": "q1", "selected": 0}, user_id=tester_user)
        assert integrated["provider"] == "llm" and integrated["primary"]["code"] == "exact_word_trap"
        assert integrated["evidence"]["sentenceIndex"] == 0
        assert integrated["diagnosisMeta"]["verified"] is True
        assert integrated["diagnosisMeta"]["providerUsed"] == "llm"
        assert integrated["diagnosisMeta"]["fallback"] is False
        base_time = datetime.now(timezone.utc) - timedelta(seconds=10)
        stored_event = service.append_event(
            {
                "type": "diagnosis",
                "groupId": "diagnosis-demo",
                "questionId": "q1",
                "dimension": integrated["primary"]["dimension"],
                "code": integrated["primary"]["code"],
                "label": integrated["primary"]["label"],
                "reason": integrated["primary"]["reason"],
                "providerUsed": integrated["diagnosisMeta"]["providerUsed"],
                "fallback": integrated["diagnosisMeta"]["fallback"],
            },
            user_id=tester_user,
            event_time=base_time,
        )
        assert stored_event["providerUsed"] == "llm" and stored_event["fallback"] is False
        persisted = next(
            event for event in service.list_events(user_id=tester_user, event_type="diagnosis")
            if event.get("id") == stored_event["id"]
        )
        assert persisted["providerUsed"] == "llm" and persisted["fallback"] is False
        focus = latest_diagnosis_focus(service.list_events(user_id=tester_user))
        assert focus["providerUsed"] == "llm" and focus["fallback"] is False
        service.append_event(
            {
                "type": "diagnosis",
                "groupId": "diagnosis-demo",
                "questionId": "q2",
                "dimension": "detail",
                "code": "information_miss",
                "label": "信息遗漏 · 细节未定位",
                "reason": "规则回退诊断。",
                "providerUsed": "rules",
                "fallback": True,
            },
            user_id=tester_user,
            event_time=base_time + timedelta(seconds=1),
        )
        assert len(service.list_events(user_id=tester_user, event_type="diagnosis")) == 2
        fallback_focus = latest_diagnosis_focus(service.list_events(user_id=tester_user))
        assert fallback_focus["providerUsed"] == "rules" and fallback_focus["fallback"] is True

        # Gold set contains valid 9-code labels and a wrong selected index for every item.
        gold = json.loads((ROOT / "data" / "eval" / "gold_questions.json").read_text(encoding="utf-8"))
        assert len(gold) == 30
        for item in gold:
            assert item["expected_primary_code"] in DIAGNOSIS_CODES, item["id"]
            assert item["expected_selected"] != item["expected_answer"], item["id"]
            assert 0 <= item["expected_selected"] < len(item["question"]["options"]), item["id"]

        # Metric and gate math are deterministic on synthetic records.
        gold_sample = [{"id": "g1", "expected_primary_code": "exact_word_trap"}]
        record = {
            "diagnosis": {
                "primary": {"code": "exact_word_trap", "reason": "有依据的理由"},
                "provider": "llm",
                "diagnosisMeta": {
                    "schemaValid": True,
                    "grounded": True,
                    "verified": True,
                    "fallback": False,
                    "fallbackReason": None,
                    "latencyMs": 120.0,
                    "usage": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120},
                },
            }
        }
        scored = score_records(gold_sample, [record])
        assert scored["validityRate"] == 1.0 and scored["groundedRate"] == 1.0
        assert scored["top1ConsistencyRate"] == 1.0 and scored["fallbackRate"] == 0.0
        report = {
            "variants": {
                "rules": {"validityRate": 1.0, "groundedRate": None, "top1ConsistencyRate": 0.6, "fallbackRate": 0.0},
                "fewshot": scored,
            }
        }
        passed, failures = gate_report(report, "fewshot")
        assert passed is True and failures == []
    finally:
        if previous_gate is not None:
            os.environ["TINGDIAN_ALLOW_EXTERNAL_AI"] = previous_gate
        if previous_provider is not None:
            os.environ["TINGDIAN_DIAGNOSIS_PROVIDER"] = previous_provider
        shutil.rmtree(temp, ignore_errors=True)

    print("Diagnosis AI tests passed: 9 codes, grounded verify, rollback, cache, LearningService integration, gold labels and gate math.")


if __name__ == "__main__":
    main()

