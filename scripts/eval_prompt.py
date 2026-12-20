from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from eval_model import print_table, run_evaluation


def compare_metrics(report: dict) -> dict:
    bare = report["variants"]["bare"]
    fewshot = report["variants"]["fewshot"]
    return {
        key: round(fewshot[key] - bare[key], 4)
        for key in ("validity_rate", "answer_consistency_rate", "dimension_consistency_rate")
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare bare and few-shot prompts with optional CI gate.")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=5)
    parser.add_argument("--output", type=Path, default=ROOT / "data" / "eval" / "prompt_comparison.json")
    parser.add_argument("--baseline", type=Path, default=ROOT / "data" / "eval" / "baseline.json")
    parser.add_argument("--save-baseline", action="store_true")
    parser.add_argument("--gate", action="store_true")
    args = parser.parse_args()

    report = run_evaluation(["bare", "fewshot"], args.limit, args.batch_size, args.output)
    report["comparison"] = compare_metrics(report)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print_table(report)
    delta = report["comparison"]
    print(
        "Few-shot vs bare: "
        f"validity {delta['validity_rate']*100:+.1f} pp, "
        f"answer {delta['answer_consistency_rate']*100:+.1f} pp, "
        f"dimension {delta['dimension_consistency_rate']*100:+.1f} pp"
    )
    print(f"Gold pending manual annotation: {report['pendingAnnotations']} / {report['goldTotal']}")

    if args.save_baseline:
        args.baseline.parent.mkdir(parents=True, exist_ok=True)
        args.baseline.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Baseline saved: {args.baseline}")

    if args.gate:
        failures = []
        current = report["variants"]["fewshot"]
        if current["validity_rate"] < 0.8:
            failures.append(f"validity_rate {current['validity_rate']:.2%} < 80%")
        if current["answer_consistency_rate"] < 0.6:
            failures.append(f"answer_consistency_rate {current['answer_consistency_rate']:.2%} < 60%")
        if current["dimension_consistency_rate"] < 0.5:
            failures.append(f"dimension_consistency_rate {current['dimension_consistency_rate']:.2%} < 50%")
        if args.baseline.exists():
            baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
            base = baseline.get("variants", {}).get("fewshot")
            if base:
                for key, allowed_drop in (("validity_rate", 0.05), ("answer_consistency_rate", 0.05), ("dimension_consistency_rate", 0.05)):
                    if current[key] < float(base[key]) - allowed_drop:
                        failures.append(f"{key} dropped {float(base[key])-current[key]:+.2%} vs baseline")
        if failures:
            print("PROMPT GATE FAILED")
            for failure in failures:
                print(f"- {failure}")
            raise SystemExit(1)
        print("PROMPT GATE PASSED")


if __name__ == "__main__":
    main()
