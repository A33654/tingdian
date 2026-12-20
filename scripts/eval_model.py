from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.ai_pipeline import EnrichmentService
from backend.learning_agent import LearningService, DIMENSIONS
from backend.question_generator import QuestionGenerator
from backend.trap_taxonomy import CANONICAL_TRAPS, normalize_traps


GOLD_PATH = ROOT / "data" / "eval" / "gold_questions.json"
OUTPUT_PATH = ROOT / "data" / "eval" / "eval_results.json"


def load_gold() -> list[dict]:
    return json.loads(GOLD_PATH.read_text(encoding="utf-8"))


def load_few_shot_examples(limit: int = 3) -> list[dict]:
    material = json.loads((ROOT / "data" / "library" / "cet4-conv-1.json").read_text(encoding="utf-8"))
    sentences = material["sentences"]
    examples = []
    for question in material["questions"][:limit]:
        evidence = int(question["evidence"])
        window = [
            {"index": sentences[position]["index"], "text": sentences[position]["text"]}
            for position in range(max(0, evidence - 1), min(len(sentences), evidence + 2))
        ]
        examples.append(
            {
                "input": {"sentences": window, "question": {"stem": question["stem"], "options": question["options"]}},
                "output": {
                    "gold_id": "example",
                    "stem": question["stem"],
                    "options": question["options"],
                    "answer": question["answer"],
                    "evidence": evidence,
                    "type": question.get("type") or question.get("question_type") or "细节理解",
                    "explanation": question.get("explanation", ""),
                    "replacements": question.get("replacements", []),
                    "signals": question.get("signals", []),
                    "traps": normalize_traps(question.get("traps", [])),
                },
            }
        )
    return examples


def build_batch_prompt(items: list[dict], variant: str) -> tuple[str, str]:
    all_indices = sorted({int(sentence["index"]) for item in items for sentence in item["sentences"]})
    item_ids = [item["id"] for item in items]
    schema = {
        "type": "object",
        "required": ["items"],
        "properties": {
            "items": {
                "type": "array",
                "minItems": len(items),
                "maxItems": len(items),
                "items": {
                    "type": "object",
                    "required": ["gold_id", "stem", "options", "answer", "evidence", "type", "explanation", "replacements", "signals", "traps"],
                    "properties": {
                        "gold_id": {"type": "string", "enum": item_ids},
                        "stem": {"type": "string"},
                        "options": {"type": "array", "minItems": 4, "maxItems": 4},
                        "answer": {"type": "integer", "minimum": 0, "maximum": 3},
                        "evidence": {"type": "integer", "enum": all_indices},
                        "type": {"type": "string"},
                        "explanation": {"type": "string"},
                        "replacements": {"type": "array"},
                        "signals": {"type": "array"},
                        "traps": {"type": "array", "items": {"type": "string", "enum": CANONICAL_TRAPS}},
                    },
                },
            }
        },
    }
    system = (
        "你是大学英语四六级听力评测助手。根据每组句子回答给定单选题，并完成证据定位、错误原因维度和干扰项分析。"
        "stem 与 options 必须原样复制输入题目；answer 为 0-3；evidence 必须来自对应句子的 index；"
        "explanation、replacements、signals 中的英文必须来自 evidence 句。"
        f"traps 只能从这 6 种标签里选择：{'、'.join(CANONICAL_TRAPS)}。"
        "type 使用主旨目的/细节理解/原因细节/推断判断/数字信息/场景词汇等标签。"
        f"严格输出符合以下 JSON Schema 的对象：{json.dumps(schema, ensure_ascii=False)}"
    )
    if variant == "fewshot":
        examples = load_few_shot_examples(3)
        system += "\n下面是 3 个高质量示例，请保持同样的证据约束和输出风格：" + json.dumps({"examples": examples}, ensure_ascii=False)
    user = json.dumps(
        {
            "items": [
                {
                    "gold_id": item["id"],
                    "sentences": item["sentences"],
                    "question": item["question"],
                }
                for item in items
            ]
        },
        ensure_ascii=False,
    )
    return system, user


def call_llm(system: str, user: str) -> tuple[dict, dict, float]:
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
        raise RuntimeError("未配置 LLM provider；设置 DEEPSEEK_API_KEY 或 OPENAI_API_KEY")
    payload = {
        "model": model,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "response_format": {"type": "json_object"},
        "temperature": 0.05,
        "max_tokens": 3600,
    }
    request = urllib.request.Request(
        f"{base_url.rstrip('/')}/chat/completions",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    started = time.perf_counter()
    with urllib.request.urlopen(request, timeout=120) as response:
        raw_response = json.loads(response.read().decode("utf-8"))
    latency_ms = (time.perf_counter() - started) * 1000
    content = raw_response.get("choices", [{}])[0].get("message", {}).get("content", "{}")
    parsed = json.loads(content)
    return parsed, raw_response.get("usage", {}), latency_ms


def normalize_type_to_dimension(raw: dict, gold: dict) -> str:
    return LearningService.classify_dimension(
        {
            "questionType": raw.get("type") or "",
            "stem": raw.get("stem") or gold["question"]["stem"],
            "options": raw.get("options") or gold["question"]["options"],
        }
    )


def score_batch(items: list[dict], raw_items: list[dict]) -> dict:
    by_id = {str(item.get("gold_id")): item for item in raw_items if isinstance(item, dict)}
    validator = QuestionGenerator()
    valid = 0
    answer_matches = 0
    dimension_matches = 0
    trap_scores = []
    for gold in items:
        raw = by_id.get(gold["id"])
        if not raw:
            continue
        sentence_indices = [int(sentence["index"]) for sentence in gold["sentences"]]
        candidate = validator._validate_question(
            raw,
            gold["sentences"],
            0,
            allowed_evidence=sentence_indices,
        )
        if candidate:
            valid += 1
        if isinstance(raw.get("answer"), int) and raw.get("answer") == gold["expected_answer"]:
            answer_matches += 1
        predicted_dimension = normalize_type_to_dimension(raw, gold)
        if predicted_dimension == gold["expected_dimension"]:
            dimension_matches += 1
        predicted_traps = set(normalize_traps(raw.get("traps", [])))
        expected_traps = set(normalize_traps(gold.get("expected_traps", [])))
        if predicted_traps or expected_traps:
            overlap = len(predicted_traps & expected_traps)
            trap_scores.append(2 * overlap / (len(predicted_traps) + len(expected_traps)))
    return {
        "items": len(items),
        "valid_count": valid,
        "answer_match_count": answer_matches,
        "dimension_match_count": dimension_matches,
        "trap_f1_values": trap_scores,
    }


def evaluate_variant(gold: list[dict], variant: str, limit: int, batch_size: int) -> dict:
    sample = gold[: max(1, min(limit, len(gold)))]
    aggregate = {
        "items": len(sample), "valid_count": 0, "answer_match_count": 0,
        "dimension_match_count": 0, "trap_f1_values": [], "latency_ms": [],
        "prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0, "errors": [],
    }
    for start in range(0, len(sample), batch_size):
        batch = sample[start:start + batch_size]
        system, user = build_batch_prompt(batch, variant)
        try:
            parsed, usage, latency_ms = call_llm(system, user)
            raw_items = parsed.get("items") if isinstance(parsed.get("items"), list) else []
            score = score_batch(batch, raw_items)
            for key in ("valid_count", "answer_match_count", "dimension_match_count"):
                aggregate[key] += score[key]
            aggregate["trap_f1_values"].extend(score["trap_f1_values"])
            aggregate["latency_ms"].append(latency_ms)
            aggregate["prompt_tokens"] += int(usage.get("prompt_tokens") or 0)
            aggregate["completion_tokens"] += int(usage.get("completion_tokens") or 0)
            aggregate["total_tokens"] += int(usage.get("total_tokens") or 0)
        except Exception as exc:
            aggregate["errors"].append(f"batch {start // batch_size + 1}: {type(exc).__name__}: {exc}")
    items = max(1, aggregate["items"])
    trap_values = aggregate.pop("trap_f1_values")
    latencies = aggregate.pop("latency_ms")
    return {
        "variant": variant,
        "items": aggregate["items"],
        "valid_count": aggregate["valid_count"],
        "answer_match_count": aggregate["answer_match_count"],
        "dimension_match_count": aggregate["dimension_match_count"],
        "validity_rate": round(aggregate["valid_count"] / items, 4),
        "answer_consistency_rate": round(aggregate["answer_match_count"] / items, 4),
        "dimension_consistency_rate": round(aggregate["dimension_match_count"] / items, 4),
        "trap_f1": round(sum(trap_values) / len(trap_values), 4) if trap_values else None,
        "avg_latency_ms": round(sum(latencies) / len(latencies), 1) if latencies else None,
        "prompt_tokens": aggregate["prompt_tokens"],
        "completion_tokens": aggregate["completion_tokens"],
        "total_tokens": aggregate["total_tokens"],
        "tokens_per_item": round(aggregate["total_tokens"] / items, 1),
        "errors": aggregate["errors"],
    }


def run_evaluation(variants: list[str], limit: int, batch_size: int, output: Path) -> dict:
    gold = load_gold()
    results = {variant: evaluate_variant(gold, variant, limit, batch_size) for variant in variants}
    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "goldFile": str(GOLD_PATH.relative_to(ROOT)),
        "goldTotal": len(gold),
        "pendingAnnotations": sum(1 for item in gold if item.get("annotation_status") != "approved"),
        "sampleLimit": limit,
        "variants": results,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def print_table(report: dict) -> None:
    print("| Variant | Items | Validity | Answer | Dimension | Trap F1 | Avg latency | Tokens/item |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for variant, result in report["variants"].items():
        print(
            f"| {variant} | {result['items']} | {result['validity_rate']*100:.1f}% | "
            f"{result['answer_consistency_rate']*100:.1f}% | {result['dimension_consistency_rate']*100:.1f}% | "
            f"{(result['trap_f1']*100 if result['trap_f1'] is not None else 0):.1f}% | "
            f"{result['avg_latency_ms'] or 0:.0f} ms | {result['tokens_per_item']:.1f} |"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate bare vs few-shot prompts against gold questions.")
    parser.add_argument("--variants", default="bare,fewshot")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=5)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    args = parser.parse_args()
    variants = [item.strip() for item in args.variants.split(",") if item.strip()]
    report = run_evaluation(variants, args.limit, args.batch_size, args.output)
    print_table(report)
    print(f"Gold pending manual annotation: {report['pendingAnnotations']} / {report['goldTotal']}")
    print(f"Report: {args.output}")


if __name__ == "__main__":
    main()
