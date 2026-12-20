from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.acoustic_evidence import append_acoustic_evidence, analyze_sentence_acoustic, build_acoustic_evidence
from backend.learning_agent import LearningService
from backend.materials import MaterialStore


def main() -> None:
    sentence = {
        "index": 0,
        "start": 0.0,
        "end": 1.2,
        "text": "I think and you can go.",
        "annotations": [{"type": "功能词弱读", "title": "and", "after": "and", "afterIndex": 2}],
        "words": [
            {"word": "I", "normalized": "i", "start": 0.0, "end": 0.12, "source": "asr-aligned", "alignment_provider": "faster-whisper-word"},
            {"word": "think", "normalized": "think", "start": 0.12, "end": 0.35, "source": "asr-aligned", "alignment_provider": "faster-whisper-word"},
            {"word": "and", "normalized": "and", "start": 0.35, "end": 0.41, "source": "asr-aligned", "alignment_provider": "faster-whisper-word"},
            {"word": "you", "normalized": "you", "start": 0.62, "end": 0.72, "source": "asr-aligned", "alignment_provider": "faster-whisper-word"},
            {"word": "can", "normalized": "can", "start": 0.72, "end": 0.79, "source": "asr-aligned", "alignment_provider": "faster-whisper-word"},
            {"word": "go", "normalized": "go", "start": 0.92, "end": 1.15, "source": "asr-aligned", "alignment_provider": "faster-whisper-word"},
        ],
    }
    acoustic = analyze_sentence_acoustic(sentence, learner_signals={"stuckCount": 1})
    assert acoustic["available"] is True and acoustic["aligned"] is True
    assert acoustic["provider"] == "faster-whisper-word"
    assert acoustic["focusWeakWord"]["word"] == "and"
    assert acoustic["focusWeakWord"]["weakForm"] == "/ən/"
    assert abs(acoustic["focusWeakWord"]["durationMs"] - 60.0) < 0.01
    assert acoustic["focusWeakWord"]["gapAfterMs"] == 210.0
    assert "and" in acoustic["evidenceLine"] and "/ən/" in acoustic["evidenceLine"]
    assert "60ms" in acoustic["evidenceLine"] and "210ms" in acoustic["evidenceLine"]
    assert "你没听出来" in acoustic["evidenceLine"]
    assert acoustic["maxGapMs"] == 210.0
    assert "%" not in acoustic["evidenceLine"]

    # A pure content-word sentence with a long pause cites the gap instead of inventing a weak word.
    gap_only = {
        "index": 1,
        "start": 0.0,
        "end": 1.6,
        "text": "Start. Continue.",
        "annotations": [],
        "words": [
            {"word": "Start", "normalized": "start", "start": 0.0, "end": 0.4, "source": "asr-aligned", "alignment_provider": "faster-whisper-word"},
            {"word": "Continue", "normalized": "continue", "start": 0.9, "end": 1.4, "source": "asr-aligned", "alignment_provider": "faster-whisper-word"},
        ],
    }
    gap_acoustic = analyze_sentence_acoustic(gap_only)
    assert gap_acoustic["focusWeakWord"] is None and gap_acoustic["maxGapMs"] == 500.0
    assert "500ms" in gap_acoustic["evidenceLine"] and "停顿" in gap_acoustic["evidenceLine"]

    # Estimated fallback is marked as unaligned and never receives an acoustic claim.
    estimated = {
        **gap_only,
        "words": [{**item, "source": "estimated", "alignment_provider": "local-estimated"} for item in gap_only["words"]],
    }
    estimated_acoustic = analyze_sentence_acoustic(estimated)
    assert estimated_acoustic["aligned"] is False and estimated_acoustic["provider"] == "local-estimated"
    appended = append_acoustic_evidence("原始理由。", acoustic)
    assert appended.count("声学证据：") == 1 and "/ən/" in appended
    assert append_acoustic_evidence(appended, acoustic) == appended

    # LearningService injects acoustic evidence into both question and stuck-sentence diagnosis.
    temp = ROOT / ".test-acoustic-tmp"
    if temp.exists():
        shutil.rmtree(temp)
    (temp / "data").mkdir(parents=True)
    try:
        store = MaterialStore(temp, data_dir=temp / "data")
        material = {
            "id": "acoustic-demo",
            "title": "Acoustic Demo",
            "category": "短对话",
            "group_type": "短对话",
            "section_label": "短对话",
            "duration": 1.2,
            "sentences": [
                {
                    "id": "S01",
                    "index": 0,
                    "text": "I think and you can go.",
                    "start": 0.0,
                    "end": 1.15,
                    "annotations": sentence["annotations"],
                    "words": sentence["words"],
                }
            ],
            "questions": [
                {
                    "id": "q1",
                    "stem": "What can the speaker do?",
                    "options": ["Go", "Stay", "Sleep", "Run"],
                    "answer": 0,
                    "evidence": 0,
                    "type": "细节理解",
                    "traps": [],
                    "replacements": [],
                    "signals": [],
                }
            ],
            "words": [{**item, "sentence_index": 0} for item in sentence["words"]],
            "wordbook": [],
        }
        (store.library_dir / "acoustic-demo.json").write_text(json.dumps(material, ensure_ascii=False), encoding="utf-8")
        service = LearningService(store)
        diagnosis = service.diagnose({"groupId": "acoustic-demo", "questionId": "q1", "selected": 1}, user_id="tester", use_llm=False)
        assert diagnosis["acousticEvidence"]["available"] is True
        assert "声学证据：" in diagnosis["primary"]["reason"]
        assert "/ən/" in diagnosis["primary"]["reason"]
        assert diagnosis["acousticEvidence"]["provider"] == "faster-whisper-word"
        stuck = service.diagnose_sentence({"groupId": "acoustic-demo", "sentenceIndex": 0}, user_id="tester")
        assert stuck["acousticEvidence"]["available"] is True
        assert "/ən/" in stuck["primary"]["reason"]

        # build_acoustic_evidence can recover sentence words from the flattened top-level list.
        recovered = build_acoustic_evidence({**material, "sentences": [{"index": 0, "text": material["sentences"][0]["text"], "annotations": sentence["annotations"], "words": []}]}, 0)
        assert recovered["available"] is True and recovered["focusWeakWord"]["word"] == "and"
    finally:
        shutil.rmtree(temp, ignore_errors=True)

    print("Acoustic evidence tests passed: weak-word timing, gap detection, acoustic wording and LearningService integration.")


if __name__ == "__main__":
    main()

