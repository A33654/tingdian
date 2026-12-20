from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
GOLD = ROOT / "data" / "eval" / "gold_questions.json"


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect or approve manually reviewed gold questions.")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--approve", nargs="*", default=[])
    args = parser.parse_args()
    items = json.loads(GOLD.read_text(encoding="utf-8"))
    if args.approve:
        approved = set(args.approve)
        for item in items:
            if item["id"] in approved:
                item["annotation_status"] = "approved"
        GOLD.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Approved: {', '.join(sorted(approved))}")

    pending = [item for item in items if item.get("annotation_status") != "approved"]
    print(f"Gold status: {len(items) - len(pending)} approved, {len(pending)} pending review")
    for item in pending[: args.limit]:
        print(
            f"\n{item['id']} · {item['materialId']}\n"
            f"  stem: {item['question']['stem']}\n"
            f"  expected_answer: {item['expected_answer']} ({item['expected_answer_text']})\n"
            f"  expected_dimension: {item['expected_dimension']} ({item['expected_dimension_label']})\n"
            f"  expected_traps: {', '.join(item.get('expected_traps') or []) or '(none)'}"
        )


if __name__ == "__main__":
    main()
