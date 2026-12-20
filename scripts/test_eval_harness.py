from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from eval_model import build_batch_prompt, load_gold, score_batch
from backend.diagnosis_ai import DIAGNOSIS_CODES
from backend.trap_taxonomy import CANONICAL_TRAPS


def main() -> None:
    gold = load_gold()
    assert len(gold) == 30
    assert all(item["annotation_status"] in {"pending_review", "approved"} for item in gold)
    assert all(set(item.get("expected_traps", [])) <= set(CANONICAL_TRAPS) for item in gold)
    assert all(item.get("expected_primary_code") in DIAGNOSIS_CODES for item in gold)
    assert all(
        isinstance(item.get("expected_selected"), int)
        and item["expected_selected"] != item["expected_answer"]
        and 0 <= item["expected_selected"] < len(item["question"]["options"])
        for item in gold
    )
    assert all(item["materialId"] != "cet4-conv-1" for item in gold), "few-shot source must stay outside gold set"

    sample = [gold[0], next(item for item in gold[1:] if item["expected_traps"])]
    answers = []
    for item in sample:
        evidence_index = item["target_sentence_index"]
        evidence_text = next(
            sentence["text"] for sentence in item["sentences"] if sentence["index"] == evidence_index
        )
        answers.append(
            {
                "gold_id": item["id"],
                "stem": item["question"]["stem"],
                "options": item["question"]["options"],
                "answer": item["expected_answer"],
                "evidence": evidence_index,
                "type": item["expected_type"],
                "explanation": evidence_text,
                "replacements": [],
                "signals": [],
                "traps": item["expected_traps"],
            }
        )
    score = score_batch(sample, answers)
    assert score["valid_count"] == 2
    assert score["answer_match_count"] == 2
    assert score["dimension_match_count"] >= 1
    assert score["trap_f1_values"] and max(score["trap_f1_values"]) == 1.0

    answers[0]["answer"] = 4
    degraded = score_batch(sample, answers)
    assert degraded["valid_count"] == 1 and degraded["answer_match_count"] == 1

    bare_system, _ = build_batch_prompt(sample, "bare")
    fewshot_system, _ = build_batch_prompt(sample, "fewshot")
    assert len(fewshot_system) > len(bare_system)
    assert "examples" in fewshot_system and "examples" not in bare_system
    assert "原词陷阱" in bare_system and "行动错位" in bare_system
    print("Evaluation harness tests passed: 30 gold items, metric scoring, and bare/few-shot prompt split.")


if __name__ == "__main__":
    main()
