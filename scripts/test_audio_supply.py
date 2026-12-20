from __future__ import annotations

import re
import shutil
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.ai_pipeline import PipelineService
from backend.materials import MaterialStore
from backend.question_generator import QuestionGenerator


SENTENCE_TEXTS = [
    "Good morning, everyone.",
    "Today we will discuss how campus gardens save energy.",
    "Students can sign up online before Friday.",
    "The workshop starts at nine in the science building.",
]


def fake_transcription() -> dict:
    cursor = 0.05
    all_words = []
    segments = []
    for text in SENTENCE_TEXTS:
        tokens = re.findall(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?", text)
        segment_words = []
        start = cursor
        for token in tokens:
            end = round(cursor + 0.24, 3)
            item = {"word": token, "start": round(cursor, 3), "end": end, "probability": 0.95}
            all_words.append(item)
            segment_words.append(item)
            cursor = end + 0.04
        segments.append({"start": round(start, 3), "end": round(cursor, 3), "text": text, "words": segment_words})
        cursor += 0.25
    return {
        "provider": "fake-transcriber",
        "model": "fake-asr",
        "language": "en",
        "duration": round(cursor + 0.2, 3),
        "text": " ".join(SENTENCE_TEXTS),
        "segments": segments,
        "words": all_words,
    }


def wait_for_pipeline(store: MaterialStore, material_id: str, timeout: float = 8.0) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        material = store.get_material(material_id)
        if material.get("processing", {}).get("status") in {"ready", "failed"}:
            return store.get_material(material_id)
        time.sleep(0.05)
    raise AssertionError(f"pipeline timeout for {material_id}")


def main() -> None:
    temp = ROOT / ".test-audio-supply-tmp"
    if temp.exists():
        shutil.rmtree(temp)
    (temp / "data").mkdir(parents=True)
    try:
        store = MaterialStore(temp, data_dir=temp / "data")

        # Audio-only upload: no transcript/question required; pipeline fills every stage.
        upload = store.save_upload(
            audio_bytes=b"RIFF-fake-audio",
            filename="audio-only.wav",
            transcript="",
            questions_text="",
            duration_value=60,
            title_value="Audio Only Supply",
            owner_id="supply-user",
        )
        assert upload["upload_mode"] == "audio_only"
        assert upload["processing"]["status"] == "queued"
        assert upload["sentences"][0].get("placeholder") is True
        assert upload["questions"] == []

        pipeline = PipelineService(store, max_workers=1)
        pipeline.alignment.transcribe_audio = lambda material_id, audio_path=None: fake_transcription()
        assert pipeline.enqueue(upload["id"]) is True
        ready = wait_for_pipeline(store, upload["id"])
        assert ready["processing"]["status"] == "ready", ready["processing"]
        stages = ready["processing"]["stages"]
        assert stages["transcription"]["status"] == "ready"
        assert stages["transcription"]["provider"] == "fake-transcriber"
        assert stages["transcription"]["sentence_count"] == 4
        assert stages["alignment"]["provider"] == "faster-whisper-word"
        assert stages["alignment"]["anchored_count"] >= 1
        assert stages["question_generation"]["count"] >= 3
        assert stages["quality_check"]["status"] == "passed"
        assert stages["quality_check"]["valid_count"] >= 3
        assert stages["quality_check"]["rejected_count"] == 0
        assert len(ready["sentences"]) == 4
        assert [sentence["text"] for sentence in ready["sentences"]] == SENTENCE_TEXTS
        assert all(not sentence.get("placeholder") for sentence in ready["sentences"])
        assert ready["transcript"].startswith("Good morning, everyone.")
        assert ready["duration"] == fake_transcription()["duration"]
        assert ready["subtitle"].startswith("我的上传 · Good morning")
        assert len(ready["questions"]) >= 3
        for question in ready["questions"]:
            assert len(question["options"]) == 4 and len(set(question["options"])) == 4
            assert 0 <= question["answer"] <= 3
            assert 0 <= question["evidence"] < len(ready["sentences"])
            assert question["stem"] and question["explanation"]
            assert question["generation_provider"] == "rules"
        assert ready["processing"]["stages"]["phonetics"]["total_words"] > 0

        # Manual transcript/question upload remains supported and records transcription as user-provided.
        manual = store.save_upload(
            audio_bytes=b"RIFF-manual",
            filename="manual.wav",
            transcript="Good morning. This is a short manual test.",
            questions_text="What is this?|A manual test|A movie|A book|A game|A|1",
            duration_value=4.0,
            title_value="Manual Upload",
            owner_id="manual-user",
        )
        pipeline.enqueue(manual["id"])
        manual_ready = wait_for_pipeline(store, manual["id"])
        assert manual_ready["processing"]["status"] == "ready", manual_ready["processing"]
        assert manual_ready["processing"]["stages"]["transcription"]["status"] == "skipped"
        assert manual_ready["processing"]["stages"]["transcription"]["provider"] == "user"
        assert manual_ready["processing"]["stages"]["quality_check"]["source"] == "manual"
        assert len(manual_ready["questions"]) == 1

        # No usable speech fails with an actionable message instead of publishing an empty material.
        silent = store.save_upload(
            audio_bytes=b"RIFF-silent",
            filename="silent.wav",
            transcript="",
            questions_text="",
            duration_value=3.0,
            title_value="Silent Audio",
            owner_id="supply-user",
        )
        pipeline.alignment.transcribe_audio = lambda material_id, audio_path=None: {
            "provider": "fake-transcriber",
            "model": "fake-asr",
            "language": "en",
            "duration": 3.0,
            "text": "",
            "segments": [],
            "words": [],
        }
        pipeline.enqueue(silent["id"])
        failed = wait_for_pipeline(store, silent["id"])
        assert failed["processing"]["status"] == "failed"
        assert "未识别到可用英文语音" in failed["processing"]["error"]

        # Auto-question QA rejects an unusable generation and keeps the failure visible.
        pipeline.alignment.transcribe_audio = lambda material_id, audio_path=None: fake_transcription()
        original_enrichment = pipeline.enrichment.run
        pipeline.enrichment.run = lambda material: {
            "questions": [{"stem": "bad", "options": ["A"], "answer": 9, "evidence": 99, "explanation": ""}],
            "stage": {"status": "ready", "provider": "rules", "question_count": 1},
            "generation": {"status": "ready", "provider": "rules", "count": 1, "requested": 4},
            "warnings": [],
        }
        broken = store.save_upload(
            audio_bytes=b"RIFF-broken-qa",
            filename="broken-qa.wav",
            transcript="",
            questions_text="",
            duration_value=5.0,
            title_value="Broken QA",
            owner_id="supply-user",
        )
        pipeline.enqueue(broken["id"])
        qa_failed = wait_for_pipeline(store, broken["id"])
        assert qa_failed["processing"]["status"] == "failed"
        assert "自动出题质检未通过" in qa_failed["processing"]["error"]
        assert qa_failed["processing"]["stages"]["quality_check"]["rejected_count"] == 1
        assert qa_failed["processing"]["stages"]["quality_check"]["passed"] is False
        pipeline.enrichment.run = original_enrichment

        # Direct QA API: invalid and duplicate questions are rejected while valid items survive.
        valid_sample = ready["questions"][0]
        valid_questions, report = QuestionGenerator().quality_check(
            [valid_sample, {**valid_sample}, {"stem": "x", "options": ["A"], "answer": 0, "evidence": 0, "explanation": ""}],
            ready["sentences"],
            min_count=1,
        )
        assert len(valid_questions) == 1 and report["rejected_count"] == 2
        assert report["passed"] is True
    finally:
        shutil.rmtree(temp, ignore_errors=True)

    print("Audio supply tests passed: audio-only transcription, alignment reuse, auto questions, QA gate, manual path and failure states.")


if __name__ == "__main__":
    main()

