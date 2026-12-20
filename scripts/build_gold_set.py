from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.learning_agent import LearningService


SOURCE_IDS = ["campus-service", "career-workshop", "volunteer-reading"]
CURATED_GROUP_IDS = [
    "cet4-news-1", "cet4-news-2", "cet4-news-3",
    "cet4-conv-2",
    "cet4-passage-1", "cet4-passage-2", "cet4-passage-3",
]


def main() -> None:
    items = []
    for material_id in SOURCE_IDS + CURATED_GROUP_IDS:
        material = json.loads((ROOT / "data" / "library" / f"{material_id}.json").read_text(encoding="utf-8"))
        sentences = [
            {"index": sentence["index"], "text": sentence["text"]}
            for sentence in material.get("sentences", [])
        ]
        for question in material.get("questions", []):
            if material_id not in SOURCE_IDS and question.get("enrichment_provider") != "curated":
                continue
            dimension = LearningService.classify_dimension(
                {
                    "questionType": question.get("type") or "",
                    "stem": question.get("stem") or "",
                    "options": question.get("options") or [],
                }
            )
            items.append(
                {
                    "id": f"gold-{len(items) + 1:03d}",
                    "materialId": material_id,
                    "source_type": "mock",
                    "sentences": sentences,
                    "target_sentence_index": int(question.get("evidence", 0)),
                    "question": {
                        "stem": question.get("stem", ""),
                        "options": question.get("options", []),
                    },
                    "expected_answer": int(question.get("answer", 0)),
                    "expected_answer_text": (question.get("options") or [""])[int(question.get("answer", 0))],
                    "expected_dimension": dimension,
                    "expected_dimension_label": {
                        "main_idea": "主旨理解", "detail": "细节捕捉", "inference": "推断判断",
                        "number": "数字信息", "scene_vocab": "场景词汇", "phonetic": "语音辨识",
                    }[dimension],
                    "expected_traps": question.get("traps", []),
                    "expected_type": question.get("type") or question.get("question_type") or "",
                    "expected_selected": None,
                    "expected_primary_code": "",
                    "annotation_status": "pending_review",
                    "annotation_fields": [
                        "expected_answer", "expected_dimension", "expected_traps",
                        "expected_selected", "expected_primary_code",
                    ],
                    "annotator_notes": "",
                }
            )
    output = ROOT / "data" / "eval" / "gold_questions.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        existing = {item["id"]: item for item in json.loads(output.read_text(encoding="utf-8"))}
        manual_fields = (
            "expected_answer",
            "expected_answer_text",
            "expected_dimension",
            "expected_dimension_label",
            "expected_traps",
            "expected_type",
            "expected_selected",
            "expected_primary_code",
            "annotation_status",
            "annotator_notes",
        )
        for item in items:
            previous = existing.get(item["id"])
            if previous:
                for field in manual_fields:
                    if field in previous:
                        item[field] = previous[field]
    output.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(items)} gold questions to {output}")


if __name__ == "__main__":
    main()
