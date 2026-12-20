from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.trap_taxonomy import CANONICAL_TRAPS, normalize_trap_label, normalize_traps, unknown_traps


def main() -> None:
    parser = argparse.ArgumentParser(description="Preview or apply canonical 6-label trap normalization.")
    parser.add_argument("--file", action="append", type=Path, default=[], help="JSON file to normalize; default gold_questions.json")
    parser.add_argument("--apply", action="store_true", help="Write normalized labels back to files")
    args = parser.parse_args()
    files = args.file or [ROOT / "data" / "eval" / "gold_questions.json"]
    print(f"Canonical labels ({len(CANONICAL_TRAPS)}): {', '.join(CANONICAL_TRAPS)}")
    all_unknown = set()
    change_count = 0
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        questions = data if isinstance(data, list) else data.get("questions", [])
        for index, question in enumerate(questions):
            for field in ("traps", "expected_traps"):
                if field not in question:
                    continue
                old = question.get(field, []) or []
                normalized = normalize_traps(old)
                unknown = unknown_traps(old)
                all_unknown.update(unknown)
                if old != normalized:
                    change_count += 1
                    identifier = question.get("id") or f"#{index + 1}"
                    print(f"{path.name} {identifier} {field}: {old} -> {normalized}" + (f" [UNKNOWN: {unknown}]" if unknown else ""))
                if args.apply:
                    question[field] = normalized
        if args.apply:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Changes: {change_count}; unknown labels: {sorted(all_unknown)}")
    if args.apply:
        print(f"Applied to {len(files)} file(s).")
    else:
        print("Preview only. Re-run with --apply to write changes.")


if __name__ == "__main__":
    main()
