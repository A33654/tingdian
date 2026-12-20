from __future__ import annotations

import argparse
import copy
import json
import os
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.ai_pipeline import AlignmentService
from backend.materials import MaterialStore


def resolve_audio_path(material: dict) -> Path | None:
    audio_url = str(material.get("audio_url") or "").strip()
    if audio_url.startswith("/"):
        candidate = ROOT / audio_url.lstrip("/")
        if candidate.is_file():
            return candidate
    manifest_path = ROOT / "library_sources" / f"{material.get('id')}.json"
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        audio_file = manifest.get("audio_file") or manifest.get("audio_url")
        if audio_file:
            candidate = ROOT / str(audio_file).lstrip("/")
            if candidate.is_file():
                return candidate
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Replace estimated word timestamps in data/library with faster-whisper alignment.")
    parser.add_argument("--only", default="", help="Comma-separated material ids")
    parser.add_argument("--model", default=os.environ.get("TINGDIAN_FASTER_WHISPER_MODEL", "base.en"))
    parser.add_argument("--apply", action="store_true", help="Write updated library JSON files")
    parser.add_argument("--allow-fallback", action="store_true", help="Allow writing local-estimated words when faster-whisper fails")
    args = parser.parse_args()

    os.environ["TINGDIAN_ASR_PROVIDER"] = "faster-whisper"
    os.environ["TINGDIAN_FASTER_WHISPER_MODEL"] = args.model
    only_ids = {item.strip() for item in args.only.split(",") if item.strip()}
    store = MaterialStore(ROOT)
    alignment = AlignmentService(store)
    paths = sorted((ROOT / "data" / "library").glob("*.json"))
    summaries = []
    total_sources: Counter[str] = Counter()

    for path in paths:
        material = json.loads(path.read_text(encoding="utf-8"))
        material_id = material.get("id") or path.stem
        if only_ids and material_id not in only_ids:
            continue
        audio_path = resolve_audio_path(material)
        if not audio_path:
            print(f"skip {material_id}: audio not found")
            continue
        working = copy.deepcopy(material)
        previous_estimated = sum(
            1
            for sentence in material.get("sentences", [])
            for word in (sentence.get("words") or [])
            if word.get("source") == "estimated"
        )
        if not previous_estimated:
            previous_estimated = sum(1 for word in (material.get("words") or []) if word.get("source") == "estimated")
        result = alignment.run(material_id, working, audio_path=audio_path)
        stage = result["stage"]
        if stage.get("provider") != "faster-whisper-word" and not args.allow_fallback:
            raise RuntimeError(f"{material_id} faster-whisper 对齐失败：{result.get('warning') or stage}")
        words = result["words"]
        if not words:
            raise RuntimeError(f"{material_id} 对齐结果为空")
        sources = Counter(word.get("source") for word in words)
        total_sources.update(sources)
        if args.apply:
            material["sentences"] = result["sentences"]
            material["words"] = words
            processing = material.setdefault("processing", {})
            processing.setdefault("stages", {})["alignment"] = stage
            path.write_text(json.dumps(material, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        summary = {
            "materialId": material_id,
            "provider": stage.get("provider"),
            "words": len(words),
            "anchored": sources.get("asr-aligned", 0),
            "interpolated": sources.get("asr-interpolated", 0),
            "estimated": sources.get("estimated", 0),
            "previousEstimated": previous_estimated,
            "warning": result.get("warning") or None,
        }
        summaries.append(summary)
        print(
            f"{material_id}: {summary['words']} words, anchored={summary['anchored']}, "
            f"interpolated={summary['interpolated']}, estimated={summary['estimated']}"
        )

    report = {
        "model": args.model,
        "applied": args.apply,
        "materials": len(summaries),
        "words": sum(item["words"] for item in summaries),
        "sources": dict(total_sources),
        "previousEstimatedWords": sum(item["previousEstimated"] for item in summaries),
        "replacedEstimatedWords": sum(
            item["previousEstimated"] for item in summaries if item["estimated"] == 0
        ),
        "details": summaries,
    }
    report_path = ROOT / "data" / "eval" / "alignment_run.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Total: {report['materials']} materials, {report['words']} words, sources={report['sources']}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()

