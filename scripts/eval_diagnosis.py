from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.ai_pipeline import allow_external_ai
from backend.diagnosis_ai import DIAGNOSIS_CODES, DiagnosisAI
from backend.learning_agent import LearningService
from backend.materials import MaterialStore


GOLD_PATH = ROOT / "data" / "eval" / "gold_questions.json"
OUTPUT_PATH = ROOT / "data" / "eval" / "diagnosis_results.json"
AI_VARIANTS = {"bare", "fewshot"}


def load_gold() -> list[dict]:
    return json.loads(GOLD_PATH.read_text(encoding="utf-8"))


def build_payload(service: LearningService, item: dict) -> dict:
    material = service.store.get_material(item["materialId"])
    question = next(
        (
            candidate for candidate in material.get("questions", [])
            if candidate.get("stem") == item["question"]["stem"]
            and candidate.get("options") == item["question"]["options"]
        ),
        None,
    )
    if not question:
        raise RuntimeError(f"找不到金标题对应的材料题目：{item['id']}")
    selected = item.get("expected_selected")
    if selected is None:
        selected = next(index for index in range(len(item["question"]["options"])) if index != item["expected_answer"])
    if selected == question.get("answer"):
        raise RuntimeError(f"{item['id']} 的 expected_selected 不能等于正确答案")
    return {
        "groupId": item["materialId"],
        "materialId": item["materialId"],
        "questionId": question.get("id"),
        "selected": selected,
    }


def _rate(count: int, total: int) -> float:
    return round(count / max(1, total), 4)


def score_records(gold: list[dict], records: list[dict], *, rule_baseline: bool = False) -> dict:
    total = len(records)
    top1 = 0
    schema_valid = 0
    grounded = 0
    verified = 0
    fallback = 0
    latencies = []
    prompt_tokens = 0
    completion_tokens = 0
    total_tokens = 0
    fallback_reasons: Counter[str] = Counter()
    details = []
    for item, record in zip(gold, records):
        diagnosis = record["diagnosis"]
        primary_code = (diagnosis.get("primary") or {}).get("code")
        expected_code = item["expected_primary_code"]
        expected_code_valid = expected_code in DIAGNOSIS_CODES
        predicted_valid = primary_code in DIAGNOSIS_CODES and bool((diagnosis.get("primary") or {}).get("reason"))
        if expected_code_valid and primary_code == expected_code:
            top1 += 1
        meta = diagnosis.get("diagnosisMeta") or {}
        if rule_baseline:
            schema_valid += 1 if predicted_valid else 0
        else:
            schema_valid += 1 if meta.get("schemaValid") is True else 0
            grounded += 1 if meta.get("grounded") is True else 0
            verified += 1 if meta.get("verified") is True else 0
            if meta.get("fallback") is True:
                fallback += 1
                fallback_reasons[str(meta.get("fallbackReason") or "unknown")] += 1
            if meta.get("latencyMs") is not None:
                latencies.append(float(meta["latencyMs"]))
            usage = meta.get("usage") or {}
            prompt_tokens += int(usage.get("prompt_tokens") or 0)
            completion_tokens += int(usage.get("completion_tokens") or 0)
            total_tokens += int(usage.get("total_tokens") or 0)
        details.append(
            {
                "goldId": item["id"],
                "expectedCode": expected_code,
                "predictedCode": primary_code,
                "providerUsed": diagnosis.get("provider"),
                "fallback": meta.get("fallback"),
                "fallbackReason": meta.get("fallbackReason"),
                "schemaValid": True if rule_baseline else meta.get("schemaValid"),
                "grounded": None if rule_baseline else meta.get("grounded"),
                "evidenceQuote": meta.get("evidenceQuote"),
                "verificationErrors": meta.get("verificationErrors") or [],
                "reason": (diagnosis.get("primary") or {}).get("reason"),
            }
        )
    return {
        "items": total,
        "validityRate": _rate(schema_valid, total),
        "groundedRate": None if rule_baseline else _rate(grounded, total),
        "verifiedRate": None if rule_baseline else _rate(verified, total),
        "top1ConsistencyRate": _rate(top1, total),
        "fallbackRate": 0.0 if rule_baseline else _rate(fallback, total),
        "fallbackReasons": dict(fallback_reasons),
        "avgLatencyMs": round(sum(latencies) / len(latencies), 1) if latencies else None,
        "promptTokens": prompt_tokens,
        "completionTokens": completion_tokens,
        "totalTokens": total_tokens,
        "tokensPerItem": round(total_tokens / max(1, total), 1) if not rule_baseline else 0.0,
        "details": details,
    }


def run_evaluation(variants: list[str], limit: int, output: Path) -> dict:
    gold = load_gold()
    sample = gold[: max(1, min(limit, len(gold)))]
    invalid_expected = [item["id"] for item in sample if item.get("expected_primary_code") not in DIAGNOSIS_CODES]
    if invalid_expected:
        raise RuntimeError(f"金标缺少或存在非法 expected_primary_code：{', '.join(invalid_expected[:5])}")
    if any(variant in AI_VARIANTS for variant in variants) and not allow_external_ai():
        raise RuntimeError("运行 bare/fewshot 前请设置 TINGDIAN_ALLOW_EXTERNAL_AI=1，并确认已配置模型密钥")
    if any(variant in AI_VARIANTS for variant in variants) and DiagnosisAI._provider_config() is None:
        raise RuntimeError("未检测到可用 LLM provider；请配置 DEEPSEEK_API_KEY 或 OPENAI_API_KEY")

    store = MaterialStore(ROOT)
    service = LearningService(store)
    prepared = []
    for item in sample:
        payload = build_payload(service, item)
        context, rule_result = service.diagnose_bundle(payload, user_id="diagnosis-gold-eval")
        prepared.append((item, context, rule_result))

    results: dict[str, dict] = {}
    for variant in variants:
        started = time.perf_counter()
        if variant == "rules":
            records = []
            for _, context, rule_result in prepared:
                rule_started = time.perf_counter()
                diagnosis = service.diagnosis_ai.diagnose(context, rule_result, use_llm=False)
                diagnosis.setdefault("diagnosisMeta", {})["latencyMs"] = round((time.perf_counter() - rule_started) * 1000, 2)
                records.append({"diagnosis": diagnosis})
            scored = score_records(sample, records, rule_baseline=True)
        else:
            ai = DiagnosisAI(cache_path=None, prompt_variant=variant)
            records = []
            for _, context, rule_result in prepared:
                records.append({"diagnosis": ai.diagnose(context, rule_result, use_llm=True)})
            scored = score_records(sample, records, rule_baseline=False)
        scored["variant"] = variant
        scored["elapsedSeconds"] = round(time.perf_counter() - started, 2)
        results[variant] = scored

    provider = DiagnosisAI._provider_config() if any(variant in AI_VARIANTS for variant in variants) else None
    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "goldFile": str(GOLD_PATH.relative_to(ROOT)).replace("\\", "/"),
        "goldTotal": len(gold),
        "sampleLimit": len(sample),
        "provider": provider.get("provider") if provider else None,
        "model": provider.get("model") if provider else None,
        "definitions": {
            "validityRate": "模型原始响应通过 JSON、9 码枚举和必要字段校验的比例",
            "groundedRate": "依据句摘录逐字可查，且理由中原样包含该摘录的比例",
            "top1ConsistencyRate": "最终输出的 primary.code 与 expected_primary_code 一致的比例",
            "fallbackRate": "模型调用失败、超时或 verify() 不通过后整单回退规则版的比例",
        },
        "variants": results,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def print_table(report: dict) -> None:
    print("| Variant | Items | Validity | Grounded | Top-1 | Fallback | Avg latency | Tokens/item |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for variant, result in report["variants"].items():
        grounded = "-" if result["groundedRate"] is None else f"{result['groundedRate'] * 100:.1f}%"
        print(
            f"| {variant} | {result['items']} | {result['validityRate'] * 100:.1f}% | "
            f"{grounded} | {result['top1ConsistencyRate'] * 100:.1f}% | "
            f"{result['fallbackRate'] * 100:.1f}% | {result['avgLatencyMs'] or 0:.0f} ms | "
            f"{result['tokensPerItem']:.1f} |"
        )


def gate_report(report: dict, gate_variant: str) -> tuple[bool, list[str]]:
    variants = report["variants"]
    target = variants.get(gate_variant)
    if not target:
        target_name = next((name for name in variants if name in AI_VARIANTS), None)
        target = variants.get(target_name) if target_name else None
    if not target:
        return False, ["没有可验收的 AI 变体"]
    rules = variants.get("rules")
    if rules is None:
        return False, ["缺少 rules 对照，无法检查 top-1 ≥ 规则版"]
    failures = []
    if target["validityRate"] < 0.95:
        failures.append(f"合法率 {target['validityRate'] * 100:.1f}% < 95%")
    if (target.get("groundedRate") or 0.0) < 0.95:
        failures.append(f"grounded {((target.get('groundedRate') or 0) * 100):.1f}% < 95%")
    if target["top1ConsistencyRate"] < rules["top1ConsistencyRate"]:
        failures.append(
            f"top-1 {target['top1ConsistencyRate'] * 100:.1f}% < 规则版 {rules['top1ConsistencyRate'] * 100:.1f}%"
        )
    if target["fallbackRate"] >= 0.10:
        failures.append(f"回退率 {target['fallbackRate'] * 100:.1f}% ≥ 10%")
    return not failures, failures


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate rule, bare and few-shot diagnosis against gold expected_primary_code.")
    parser.add_argument("--variants", default="rules,bare,fewshot")
    parser.add_argument("--limit", type=int, default=30)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    parser.add_argument("--gate", action="store_true", help="验收：合法率/grounded ≥95%，top-1 ≥规则版，回退率 <10%")
    parser.add_argument("--gate-variant", default="fewshot")
    args = parser.parse_args()
    variants = [item.strip() for item in args.variants.split(",") if item.strip()]
    unsupported = [item for item in variants if item not in {"rules", "bare", "fewshot"}]
    if unsupported:
        parser.error(f"不支持的变体：{', '.join(unsupported)}")
    try:
        report = run_evaluation(variants, args.limit, args.output)
    except RuntimeError as exc:
        print(f"评测失败：{exc}", file=sys.stderr)
        raise SystemExit(2) from exc
    print(f"Provider: {report['provider'] or '-'} / {report['model'] or '-'}")
    print_table(report)
    print(f"Report: {args.output}")
    if args.gate:
        passed, failures = gate_report(report, args.gate_variant)
        if not passed:
            print("Gate failed: " + "；".join(failures), file=sys.stderr)
            raise SystemExit(1)
        print(f"Gate passed: {args.gate_variant} 满足 4 项验收阈值")


if __name__ == "__main__":
    main()

