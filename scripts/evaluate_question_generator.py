from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.ai_pipeline import allow_external_ai
from backend.question_generator import QuestionGenerator


DEFAULT_CASES = [
    "cet6-2022-12-set1-conv-1",
    "campus-sustainability",
    "remote-work-wellbeing",
    "museum-night-tour",
    "deep-sea-microplastics",
]


def load_case(material_id: str) -> list[dict]:
    manifest = json.loads((ROOT / "library_sources" / f"{material_id}.json").read_text(encoding="utf-8"))
    return [
        {"index": index, "text": text}
        for index, text in enumerate(manifest.get("transcript", []))
        if text
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate LLM question generation acceptance and rejection rates.")
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--count", type=int, default=4)
    parser.add_argument("--output", type=Path, default=ROOT / "data" / "evaluations" / "question_generator_latest.json")
    args = parser.parse_args()

    results = []
    for material_id in DEFAULT_CASES[: max(1, args.limit)]:
        sentences = load_case(material_id)
        generator = QuestionGenerator()
        questions = generator.generate(sentences, count=args.count)
        results.append(
            {
                "case": material_id,
                "sentences": len(sentences),
                "questions": questions,
                "metrics": generator.last_metrics,
            }
        )

    requested = sum(item["metrics"].get("requested", args.count) for item in results)
    raw_count = sum(item["metrics"].get("raw_count", 0) for item in results)
    validated_count = sum(item["metrics"].get("validated_count", 0) for item in results)
    rejected_count = sum(item["metrics"].get("rejected_count", 0) for item in results)
    final_count = sum(item["metrics"].get("final_count", 0) for item in results)
    modes = sorted({item["metrics"].get("mode", "unknown") for item in results})
    provider = results[0]["metrics"].get("provider", "rules") if results else "rules"
    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "externalAiEnabled": allow_external_ai(),
        "modes": modes,
        "provider": provider,
        "cases": len(results),
        "requestedPerCase": args.count,
        "requestedTotal": requested,
        "rawReturned": raw_count,
        "validatedCount": validated_count,
        "rejectedCount": rejected_count,
        "finalCount": final_count,
        "acceptanceRate": round(validated_count / raw_count * 100, 1) if raw_count else None,
        "rejectionRate": round(rejected_count / raw_count * 100, 1) if raw_count else None,
        "avgValidPerCase": round(validated_count / len(results), 2) if results else 0,
        "details": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "externalAiEnabled", "modes", "provider", "cases", "requestedTotal", "rawReturned",
        "validatedCount", "rejectedCount", "finalCount", "acceptanceRate", "rejectionRate", "avgValidPerCase",
    )}, ensure_ascii=False, indent=2))
    print(f"Report: {args.output}")


if __name__ == "__main__":
    main()
