from __future__ import annotations

import argparse
import json
import sys
import wave
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.ai_pipeline import AlignmentService, EnrichmentService, PhoneticEngine, utc_now
from backend.materials import MaterialStore
from backend.upload_builder import build_sentences


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as source:
        return source.getnframes() / source.getframerate()


def load_manifest(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    required = ["id", "title", "audio_file", "transcript", "questions"]
    missing = [key for key in required if not payload.get(key)]
    if missing:
        raise ValueError(f"{path.name} 缺少字段：{', '.join(missing)}")
    transcript = payload["transcript"]
    if isinstance(transcript, str):
        transcript = [line.strip() for line in transcript.splitlines() if line.strip()]
    if not isinstance(transcript, list):
        raise ValueError(f"{path.name} 的 transcript 必须是字符串或数组")
    payload["transcript"] = transcript
    return payload


def normalize_question(raw: dict, material_id: str, index: int, preserve_enrichment: bool = False) -> dict:
    stem = str(raw.get("stem") or "").strip()
    options = raw.get("options")
    if not stem or not isinstance(options, list) or len(options) != 4:
        raise ValueError(f"{material_id} 第 {index + 1} 题必须包含题干和 4 个选项")
    try:
        answer = int(raw.get("answer"))
        evidence = int(raw.get("evidence", 0))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{material_id} 第 {index + 1} 题 answer/evidence 必须是整数") from exc
    if answer < 0 or answer > 3:
        raise ValueError(f"{material_id} 第 {index + 1} 题 answer 必须在 0-3 之间")
    question = {
        "id": str(raw.get("id") or f"{material_id}-q{index + 1}"),
        "number": int(raw.get("number") or index + 1),
        "type": str(raw.get("type") or "细节理解"),
        "question_type": str(raw.get("type") or "细节理解"),
        "stem": stem,
        "options": [str(option).strip() for option in options],
        "answer": answer,
        "evidence": evidence,
        "points": float(raw.get("points") or 7.1),
        "explanation": "",
        "replacements": [],
        "signals": [],
        "traps": [],
        "option_analysis": [],
    }
    if preserve_enrichment and raw.get("explanation"):
        question["explanation"] = str(raw.get("explanation") or "")
        question["replacements"] = raw.get("replacements") if isinstance(raw.get("replacements"), list) else []
        question["signals"] = raw.get("signals") if isinstance(raw.get("signals"), list) else []
        question["traps"] = raw.get("traps") if isinstance(raw.get("traps"), list) else []
        question["option_analysis"] = raw.get("option_analysis") if isinstance(raw.get("option_analysis"), list) else []
        question["enrichment_provider"] = str(raw.get("enrichment_provider") or "curated")
    return question


def build_material(manifest: dict, alignment: AlignmentService, phonetics: PhoneticEngine, enrichment: EnrichmentService) -> dict:
    material_id = str(manifest["id"])
    audio_path = (ROOT / manifest["audio_file"]).resolve()
    if not audio_path.is_file():
        raise FileNotFoundError(f"音频不存在：{audio_path}")
    duration = float(manifest.get("duration") or wav_duration(audio_path))
    sentences = build_sentences(manifest["transcript"], duration)
    timings = manifest.get("sentence_timings")
    if isinstance(timings, list) and len(timings) == len(sentences):
        for sentence, timing in zip(sentences, timings):
            sentence["start"] = round(float(timing["start"]), 3)
            sentence["end"] = round(float(timing["end"]), 3)
    for index, sentence in enumerate(sentences):
        sentence["annotations"] = [
            {**annotation, "uid": f"{material_id}:{index}:{item}", "id": f"{material_id}-a{item}"}
            for item, annotation in enumerate(sentence.get("annotations", []))
        ]

    preserve_enrichment = bool(manifest.get("preserve_enrichment"))
    questions = [
        normalize_question(raw, material_id, index, preserve_enrichment=preserve_enrichment)
        for index, raw in enumerate(manifest["questions"])
    ]
    wordbook = []
    for index, raw in enumerate(manifest.get("wordbook", [])):
        wordbook.append(
            {
                "id": str(raw.get("id") or raw.get("word", "")).lower(),
                "word": str(raw.get("word", "")).strip(),
                "ipa": str(raw.get("ipa", "")),
                "meaning": str(raw.get("meaning", "")),
                "sentenceIndex": int(raw.get("sentenceIndex", index)),
                "reason": str(raw.get("reason") or "系统原创材料 · 自动收录"),
            }
        )
    for sentence in sentences:
        sentence["vocab"] = [
            {"word": item["word"], "ipa": item["ipa"], "meaning": item["meaning"]}
            for item in wordbook
            if item["sentenceIndex"] == sentence["index"]
        ]

    material = {
        "id": material_id,
        "source": "library",
        "content_origin": manifest.get("content_origin", "original"),
        "source_type": manifest.get("source_type", "mock"),
        "title": manifest["title"],
        "subtitle": manifest.get("subtitle", ""),
        "tag": manifest.get("tag", "系统原创"),
        "level": manifest.get("level", "CET-4"),
        "exam": manifest.get("exam", "CET4"),
        "exam_label": manifest.get("exam_label", "大学英语四级"),
        "section": manifest.get("section", "专项"),
        "section_label": manifest.get("section_label", "专项训练"),
        "category": manifest.get("category", "长对话"),
        "group_type": manifest.get("group_type", manifest.get("category", "长对话")),
        "topic": manifest.get("topic", ""),
        "scene": manifest.get("scene", ""),
        "accent": manifest.get("accent", "美音 · 合成演示"),
        "difficulty": manifest.get("difficulty", "基础"),
        "duration": round(duration, 3),
        "audio_url": manifest.get("audio_url") or f"/{manifest['audio_file'].lstrip('/')}",
        "sentences": sentences,
        "questions": questions,
        "wordbook": wordbook,
    }
    for optional_key in ("paper_id", "year", "month", "set", "created_at"):
        if optional_key in manifest and manifest[optional_key] is not None:
            material[optional_key] = manifest[optional_key]

    aligned = alignment.run(material_id, material, audio_path=audio_path)
    material["sentences"] = aligned["sentences"]
    material["words"] = aligned["words"]

    known_total = 0
    word_total = 0
    for sentence in material["sentences"]:
        analyzed, known, total = phonetics.analyze_sentence(sentence)
        material["sentences"][sentence["index"]] = analyzed
        known_total += known
        word_total += total
    coverage = round(known_total / word_total * 100) if word_total else 0

    enriched = enrichment.run(material)
    material["questions"] = enriched["questions"]
    material["processing"] = {
        "status": "ready",
        "version": 2,
        "stages": {
            "alignment": aligned["stage"],
            "phonetics": {
                "status": "ready",
                "provider": "cmudict+rule",
                "coverage_percent": coverage,
                "known_words": known_total,
                "total_words": word_total,
                "updated_at": utc_now(),
            },
            "enrichment": enriched["stage"],
        },
        "warnings": [warning for warning in [aligned.get("warning"), *enriched.get("warnings", [])] if warning],
        "completed_at": utc_now(),
        "builder": "scripts/build_library.py",
    }
    return material


def main() -> None:
    parser = argparse.ArgumentParser(description="Build structured library materials from audio, transcript, and questions.")
    parser.add_argument("--source-dir", type=Path, default=ROOT / "library_sources", help="Directory containing source manifests")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "library", help="Output directory for library JSON")
    parser.add_argument("--only", action="append", default=[], help="Only build the specified material id")
    args = parser.parse_args()

    source_files = sorted(args.source_dir.glob("*.json"))
    if args.only:
        source_files = [path for path in source_files if path.stem in set(args.only)]
    if not source_files:
        raise SystemExit("没有找到 source manifest")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    store = MaterialStore(ROOT)
    alignment = AlignmentService(store)
    phonetics = PhoneticEngine()
    enrichment = EnrichmentService()
    built = []

    for source_path in source_files:
        manifest = load_manifest(source_path)
        material_id = str(manifest["id"])
        material = build_material(manifest, alignment, phonetics, enrichment)
        output_path = args.output_dir / f"{material_id}.json"
        output_path.write_text(json.dumps(material, ensure_ascii=False, indent=2), encoding="utf-8")
        stages = material["processing"]["stages"]
        built.append(material_id)
        print(
            f"built {material_id}: {len(material['sentences'])} sentences, "
            f"{len(material['questions'])} questions, "
            f"alignment={stages['alignment']['provider']}, "
            f"ipa_coverage={stages['phonetics']['coverage_percent']}%, "
            f"enrichment={stages['enrichment']['provider']}"
        )
    print(f"Completed: {len(built)} materials -> {args.output_dir}")


if __name__ == "__main__":
    main()
