from __future__ import annotations

import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.question_generator import QuestionGenerator
from backend.trap_taxonomy import CANONICAL_TRAPS


SENTENCES = [
    {"index": 0, "text": "The city library will open a new reading room next Monday."},
    {"index": 1, "text": "Students can borrow books for free and use the quiet study area until midnight."},
    {"index": 2, "text": "The library also offers a free bus service from the main campus every thirty minutes."},
    {"index": 3, "text": "Visitors are encouraged to register online because each tour is limited to sixty people."},
]


def main() -> None:
    previous = os.environ.pop("TINGDIAN_ALLOW_EXTERNAL_AI", None)
    try:
        generator = QuestionGenerator()
        questions = generator.generate(SENTENCES, count=4)
        assert generator.last_provider == "rules"
        assert generator.last_metrics["mode"] == "rules"
        assert 3 <= len(questions) <= 5
        for question in questions:
            assert isinstance(question["stem"], str) and len(question["stem"]) >= 8
            assert len(question["options"]) == 4 and all(question["options"])
            assert isinstance(question["answer"], int) and 0 <= question["answer"] <= 3
            assert isinstance(question["evidence"], int) and 0 <= question["evidence"] < len(SENTENCES)
            assert question["explanation"]
            assert isinstance(question["replacements"], list)
            assert isinstance(question["signals"], list)
            assert isinstance(question["traps"], list)
            assert question["generation_provider"] == "rules"
            assert "______" in question["stem"], "rule fallback must use a key-phrase blank"
            correct_option = question["options"][question["answer"]]
            assert correct_option.lower() in SENTENCES[question["evidence"]]["text"].lower(), "correct option must come from its evidence sentence"
            assert len({option.lower() for option in question["options"]}) == 4

        valid_raw = {
            "stem": "How long can students use the quiet study area?",
            "options": ["Until noon", "Until midnight", "For one hour", "For a week"],
            "answer": 1,
            "evidence": 1,
            "type": "时间细节",
            "explanation": "依据句明确说 quiet study area until midnight。",
            "replacements": [{"from": "use the quiet study area until midnight", "to": "use the quiet study area until midnight", "kind": "原句复述"}],
            "signals": ["until midnight"],
            "traps": ["时间偷换"],
        }
        invalid_raw = [
            {**valid_raw, "answer": 4},
            {**valid_raw, "options": ["A", "B", "C"]},
            {**valid_raw, "evidence": 99},
            {**valid_raw, "explanation": "The library has a swimming pool and a train station."},
            {**valid_raw, "replacements": [{"from": "free buses", "to": "airport shuttle", "kind": "替换"}]},
        ]
        validated = generator._validate_many([*invalid_raw, valid_raw], SENTENCES)
        assert len(validated) == 1, f"strict validation should keep only one grounded question, got {len(validated)}"
        assert validated[0]["evidence"] == 1 and validated[0]["answer"] == 1
        assert len(validated[0]["options"]) == 4
        assert validated[0]["replacements"] and validated[0]["signals"]
        assert validated[0]["traps"] == ["数字偷换"]
        assert generator._validate_question({**valid_raw, "traps": ["不存在的陷阱"]}, SENTENCES, 0) is None

        assert generator._select_targets(SENTENCES, 3) == [0, 2, 3]
        compact = generator._compact_context(SENTENCES, [1])
        assert [item["index"] for item in compact] == [0, 1, 2]
        assert [item["target"] for item in compact] == [False, True, False]
        schema = generator._build_json_schema(3, [0, 2, 3])
        question_schema = schema["properties"]["questions"]["items"]
        assert question_schema["properties"]["options"]["minItems"] == 4
        assert question_schema["properties"]["answer"]["minimum"] == 0
        assert question_schema["properties"]["evidence"]["enum"] == [0, 2, 3]
        examples = generator._load_few_shot_examples()
        assert 2 <= len(examples) <= 3
        assert all(len(example["output"]["questions"]) == 1 for example in examples)
        assert all(set(example["output"]["questions"][0]["traps"]) <= set(CANONICAL_TRAPS) for example in examples)
        assert generator._validate_many([valid_raw], SENTENCES, allowed_evidence=[0]) == []

        # Enabled external mode must fall back to rules when the LLM call fails.
        previous_provider = os.environ.get("TINGDIAN_LLM_PROVIDER")
        os.environ["TINGDIAN_ALLOW_EXTERNAL_AI"] = "1"
        os.environ["TINGDIAN_LLM_PROVIDER"] = "deepseek"
        failing_generator = QuestionGenerator()
        failing_generator._generate_with_llm = lambda *args: (_ for _ in ()).throw(RuntimeError("simulated provider failure"))
        fallback_questions = failing_generator.generate(SENTENCES, count=4)
        assert failing_generator.last_provider == "rules"
        assert fallback_questions and all(item["generation_provider"] == "rules" for item in fallback_questions)
        if previous_provider is None:
            os.environ.pop("TINGDIAN_LLM_PROVIDER", None)
        else:
            os.environ["TINGDIAN_LLM_PROVIDER"] = previous_provider
    finally:
        if previous is not None:
            os.environ["TINGDIAN_ALLOW_EXTERNAL_AI"] = previous

    print("Question generator tests passed: fallback questions and strict evidence validation.")


if __name__ == "__main__":
    main()
