from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


GOLD_PATH = ROOT / "data" / "eval" / "alignment_manual.json"
OUTPUT_PATH = ROOT / "data" / "eval" / "alignment_results.json"
RUN_REPORT_PATH = ROOT / "data" / "eval" / "alignment_run.json"


def normalize_word(value: object) -> str:
    return re.sub(r"^[^a-z0-9']+|[^a-z0-9']+$", "", str(value or "").lower())


def decode_audio(path: Path, target_rate: int = 16000) -> tuple[object, float]:
    try:
        import av
        import numpy as np
    except ImportError as exc:
        raise RuntimeError("缺少 PyAV/numpy，请先执行 python -m pip install -r requirements.txt") from exc
    from av.audio.resampler import AudioResampler

    chunks = []
    with av.open(str(path), mode="r") as container:
        stream = next((item for item in container.streams if item.type == "audio"), None)
        if stream is None:
            raise RuntimeError(f"音频没有音轨：{path.name}")
        resampler = AudioResampler(format="s16", layout="mono", rate=target_rate)
        for frame in container.decode(stream):
            for output in resampler.resample(frame):
                chunks.append(output.to_ndarray().reshape(-1))
        for output in resampler.resample(None):
            chunks.append(output.to_ndarray().reshape(-1))
    if not chunks:
        raise RuntimeError(f"音频解码为空：{path.name}")
    samples = np.concatenate(chunks).astype(np.float32) / 32768.0
    return samples, len(samples) / float(target_rate)


def rms(samples: object, start: float, end: float, rate: int = 16000) -> float:
    import numpy as np

    left = max(0, int(start * rate))
    right = min(len(samples), int(end * rate))
    if right <= left:
        return 0.0
    window = samples[left:right]
    return float(np.sqrt(np.mean(np.square(window))))


def evaluate_set(annotation_set: dict) -> dict:
    material_path = ROOT / "data" / "library" / f"{annotation_set['materialId']}.json"
    material = json.loads(material_path.read_text(encoding="utf-8"))
    audio_url = annotation_set.get("audioUrl") or material.get("audio_url") or ""
    audio_path = ROOT / str(audio_url).lstrip("/")
    if not audio_path.is_file():
        raise RuntimeError(f"找不到音频：{audio_path}")
    samples, audio_duration = decode_audio(audio_path)
    sentences = {int(item.get("index", position)): item for position, item in enumerate(material.get("sentences", []))}
    word_rows = []
    start_errors = []
    end_errors = []
    midpoint_errors = []
    for annotation in annotation_set["words"]:
        sentence_index = int(annotation["sentenceIndex"])
        word_index = int(annotation["wordIndex"])
        sentence = sentences.get(sentence_index)
        if not sentence:
            raise RuntimeError(f"{annotation_set['id']} 找不到句子 S{sentence_index}")
        sentence_words = sentence.get("words") or []
        if word_index < 0 or word_index >= len(sentence_words):
            raise RuntimeError(f"{annotation_set['id']} 找不到词 {sentence_index}:{word_index}")
        actual = sentence_words[word_index]
        if normalize_word(actual.get("word")) != normalize_word(annotation["word"]):
            raise RuntimeError(
                f"词序不匹配 {annotation_set['id']} {sentence_index}:{word_index} "
                f"gold={annotation['word']} actual={actual.get('word')}"
            )
        start_error = abs(float(actual.get("start", 0.0)) - float(annotation["start"])) * 1000
        end_error = abs(float(actual.get("end", 0.0)) - float(annotation["end"])) * 1000
        midpoint_error = abs(
            (float(actual.get("start", 0.0)) + float(actual.get("end", 0.0))) / 2
            - (float(annotation["start"]) + float(annotation["end"])) / 2
        ) * 1000
        start_errors.append(start_error)
        end_errors.append(end_error)
        midpoint_errors.append(midpoint_error)
        word_rows.append(
            {
                "sentenceIndex": sentence_index,
                "wordIndex": word_index,
                "word": annotation["word"],
                "referenceStart": annotation["start"],
                "referenceEnd": annotation["end"],
                "alignedStart": actual.get("start"),
                "alignedEnd": actual.get("end"),
                "startErrorMs": round(start_error, 1),
                "endErrorMs": round(end_error, 1),
                "source": actual.get("source"),
                "alignmentProvider": actual.get("alignment_provider"),
            }
        )

    evidence_question_id = annotation_set.get("evidenceQuestionId")
    question = next((item for item in material.get("questions", []) if item.get("id") == evidence_question_id), None)
    evidence_problems = []
    evidence_sentence_index = int(annotation_set.get("evidenceSentenceIndex", -1))
    if not question:
        evidence_problems.append(f"找不到证据题 {evidence_question_id}")
    elif int(question.get("evidence", -1)) != evidence_sentence_index:
        evidence_problems.append(
            f"题目 evidence={question.get('evidence')} 与标注 S{evidence_sentence_index} 不一致"
        )
    evidence_sentence = sentences.get(evidence_sentence_index)
    evidence_metrics = {"sentenceIndex": evidence_sentence_index, "passed": False, "problems": evidence_problems}
    if evidence_sentence:
        evidence_words = evidence_sentence.get("words") or []
        sentence_start = float(evidence_sentence.get("start", 0.0))
        sentence_end = float(evidence_sentence.get("end", 0.0))
        annotated_in_sentence = {
            int(item["wordIndex"])
            for item in annotation_set["words"]
            if int(item["sentenceIndex"]) == evidence_sentence_index
        }
        if not evidence_words:
            evidence_problems.append("证据句没有词级时间戳")
        else:
            first_word, last_word = evidence_words[0], evidence_words[-1]
            if sentence_start < -0.01 or sentence_end > audio_duration + 0.15:
                evidence_problems.append("证据句时间超出真实音频范围")
            if sentence_start > float(first_word.get("start", 0.0)) + 0.05:
                evidence_problems.append("证据句起点晚于首词")
            if sentence_end < float(last_word.get("end", 0.0)) - 0.05:
                evidence_problems.append("证据句终点早于末词")
            if any(word.get("source") == "estimated" for word in evidence_words):
                evidence_problems.append("证据句仍包含 estimated 词时间戳")
            if any(not word.get("alignment_provider") for word in evidence_words):
                evidence_problems.append("证据句缺少 alignment_provider")
            for index, word in enumerate(evidence_words):
                start = float(word.get("start", 0.0))
                end = float(word.get("end", 0.0))
                if start < -0.01 or end > audio_duration + 0.15 or end < start:
                    evidence_problems.append(f"词时间戳越界：{word.get('word')} ({start}, {end})")
                if index and start < float(evidence_words[index - 1].get("start", 0.0)) - 0.05:
                    evidence_problems.append(f"词序时间倒退：{word.get('word')}")
            overall_rms = rms(samples, 0.0, audio_duration)
            sentence_rms = rms(samples, sentence_start, sentence_end)
            if sentence_rms <= 0.008 or sentence_rms < overall_rms * 0.25:
                evidence_problems.append("证据句区间能量过低，未对上真实语音")
            if annotated_in_sentence != set(range(len(evidence_words))):
                evidence_problems.append("人工标注未完整覆盖证据句所有词")
            evidence_metrics.update(
                {
                    "sentenceStart": round(sentence_start, 3),
                    "sentenceEnd": round(sentence_end, 3),
                    "audioDuration": round(audio_duration, 3),
                    "wordCount": len(evidence_words),
                    "annotatedWordCount": len(annotated_in_sentence),
                    "coverage": round(len(annotated_in_sentence) / max(1, len(evidence_words)), 4),
                    "sentenceRms": round(sentence_rms, 4),
                    "audioRms": round(overall_rms, 4),
                    "provider": first_word.get("alignment_provider"),
                }
            )
        evidence_metrics["passed"] = not evidence_problems
        evidence_metrics["problems"] = evidence_problems
    else:
        evidence_problems.append("找不到证据句")
        evidence_metrics["problems"] = evidence_problems

    boundary_errors = start_errors + end_errors
    return {
        "id": annotation_set["id"],
        "materialId": annotation_set["materialId"],
        "audioUrl": audio_url,
        "audioDuration": round(audio_duration, 3),
        "words": len(word_rows),
        "startMaeMs": round(sum(start_errors) / len(start_errors), 1),
        "endMaeMs": round(sum(end_errors) / len(end_errors), 1),
        "maeMs": round(sum(boundary_errors) / len(boundary_errors), 1),
        "midpointMaeMs": round(sum(midpoint_errors) / len(midpoint_errors), 1),
        "medianBoundaryErrorMs": round(statistics.median(boundary_errors), 1),
        "within100MsRate": round(sum(1 for value in boundary_errors if value <= 100) / len(boundary_errors), 4),
        "maxBoundaryErrorMs": round(max(boundary_errors), 1),
        "allAligned": all(row["source"] != "estimated" for row in word_rows),
        "providers": sorted({str(row["alignmentProvider"]) for row in word_rows if row["alignmentProvider"]}),
        "evidenceCheck": evidence_metrics,
        "details": word_rows,
    }


def library_alignment_summary() -> dict:
    total = 0
    sources: dict[str, int] = {}
    materials = 0
    for path in sorted((ROOT / "data" / "library").glob("*.json")):
        material = json.loads(path.read_text(encoding="utf-8"))
        words = [
            word
            for sentence in material.get("sentences", [])
            for word in (sentence.get("words") or [])
        ]
        if not words:
            words = material.get("words") or []
        if words:
            materials += 1
        total += len(words)
        for word in words:
            source = str(word.get("source") or "missing")
            sources[source] = sources.get(source, 0) + 1
    run_report = {}
    if RUN_REPORT_PATH.is_file():
        try:
            run_report = json.loads(RUN_REPORT_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            run_report = {}
    return {
        "materialsWithWords": materials,
        "totalWords": total,
        "sources": sources,
        "estimatedCount": sources.get("estimated", 0),
        "replacedEstimatedWords": int(run_report.get("replacedEstimatedWords") or 0),
        "provider": (run_report.get("model") and "faster-whisper-word") or None,
    }


def run_evaluation() -> dict:
    source = json.loads(GOLD_PATH.read_text(encoding="utf-8"))
    sets = source.get("sets") or []
    results = [evaluate_set(item) for item in sets]
    boundary_errors = []
    for result in results:
        for row in result["details"]:
            boundary_errors.extend([row["startErrorMs"], row["endErrorMs"]])
    library = library_alignment_summary()
    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "goldFile": str(GOLD_PATH.relative_to(ROOT)).replace("\\", "/"),
        "annotationPolicy": source.get("annotationPolicy"),
        "overall": {
            "sets": len(results),
            "words": sum(item["words"] for item in results),
            "maeMs": round(sum(boundary_errors) / max(1, len(boundary_errors)), 1),
            "medianBoundaryErrorMs": round(statistics.median(boundary_errors), 1),
            "within100MsRate": round(
                sum(1 for value in boundary_errors if value <= 100) / max(1, len(boundary_errors)), 4
            ),
            "maxBoundaryErrorMs": round(max(boundary_errors), 1),
        },
        "evidenceChecksPassed": sum(1 for item in results if item["evidenceCheck"]["passed"]),
        "library": library,
        "sets": results,
    }
    OUTPUT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def gate_report(report: dict, max_mae_ms: float) -> tuple[bool, list[str]]:
    failures = []
    if report["overall"]["sets"] < 3:
        failures.append(f"样本套数 {report['overall']['sets']} < 3")
    if report["overall"]["words"] < 60:
        failures.append(f"标注词数 {report['overall']['words']} < 60")
    if report["evidenceChecksPassed"] != report["overall"]["sets"]:
        failures.append("存在未通过的真实音频证据句检查")
    if report["library"]["estimatedCount"] != 0:
        failures.append(f"材料库仍有 {report['library']['estimatedCount']} 个 estimated 词")
    if any(not item["allAligned"] for item in report["sets"]):
        failures.append("评测样本仍含 estimated 词")
    if report["overall"]["maeMs"] > max_mae_ms:
        failures.append(f"整体 MAE {report['overall']['maeMs']:.1f}ms > {max_mae_ms:.1f}ms")
    return not failures, failures


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate faster-whisper word timestamps against 3x20 manually reviewed references.")
    parser.add_argument("--gate", action="store_true")
    parser.add_argument("--max-mae-ms", type=float, default=250.0)
    args = parser.parse_args()
    report = run_evaluation()
    print("| Set | Material | Words | Start MAE | End MAE | Boundary MAE | Within 100ms | Evidence |")
    print("|---|---|---:|---:|---:|---:|---:|---|")
    for item in report["sets"]:
        evidence = "PASS" if item["evidenceCheck"]["passed"] else "FAIL"
        print(
            f"| {item['id']} | {item['materialId']} | {item['words']} | {item['startMaeMs']:.1f} ms | "
            f"{item['endMaeMs']:.1f} ms | {item['maeMs']:.1f} ms | {item['within100MsRate'] * 100:.1f}% | {evidence} |"
        )
    overall = report["overall"]
    print(
        f"Overall: {overall['sets']} sets / {overall['words']} words, MAE={overall['maeMs']:.1f} ms, "
        f"within100ms={overall['within100MsRate'] * 100:.1f}%, evidence={report['evidenceChecksPassed']}/{overall['sets']}"
    )
    library = report["library"]
    print(
        f"Library: {library['materialsWithWords']} materials / {library['totalWords']} words, "
        f"sources={library['sources']}, replacedEstimated={library['replacedEstimatedWords']}"
    )
    print(f"Report: {OUTPUT_PATH}")
    if args.gate:
        passed, failures = gate_report(report, args.max_mae_ms)
        if not passed:
            print("Gate failed: " + "；".join(failures), file=sys.stderr)
            raise SystemExit(1)
        print(f"Gate passed: 3x20 词 MAE={overall['maeMs']:.1f}ms，3 套证据句均对齐真实音频，estimated=0")


if __name__ == "__main__":
    main()

