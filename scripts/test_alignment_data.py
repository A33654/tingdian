from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from eval_alignment import gate_report, run_evaluation


def main() -> None:
    library_dir = ROOT / "data" / "library"
    total_words = 0
    aligned_words = 0
    interpolated_words = 0
    for path in sorted(library_dir.glob("*.json")):
        material = json.loads(path.read_text(encoding="utf-8"))
        words = [
            word
            for sentence in material.get("sentences", [])
            for word in (sentence.get("words") or [])
        ]
        assert words, f"{path.stem} has no word timestamps"
        for sentence in material["sentences"]:
            sentence_words = sentence.get("words") or []
            assert sentence_words, f"{path.stem} S{sentence.get('index')} has no words"
            previous = -1.0
            for word in sentence_words:
                assert word.get("source") in {"asr-aligned", "asr-interpolated"}, (path.stem, word)
                assert word.get("alignment_provider") == "faster-whisper-word", (path.stem, word)
                assert float(word["start"]) >= max(0.0, previous - 0.01)
                assert float(word["end"]) >= float(word["start"])
                assert float(word["end"]) <= float(material["duration"]) + 0.2
                previous = float(word["start"])
                total_words += 1
                if word["source"] == "asr-aligned":
                    aligned_words += 1
                else:
                    interpolated_words += 1
        audio_url = str(material.get("audio_url") or "")
        assert audio_url and (ROOT / audio_url.lstrip("/")).is_file(), f"{path.stem} audio missing"
    assert total_words >= 3415
    assert aligned_words / total_words >= 0.95, (aligned_words, total_words)
    assert interpolated_words / total_words <= 0.05
    manual = json.loads((ROOT / "data" / "eval" / "alignment_manual.json").read_text(encoding="utf-8"))
    assert len(manual["sets"]) == 3
    assert all(len(item["words"]) == 20 for item in manual["sets"])
    report = run_evaluation()
    assert report["overall"]["words"] == 60
    assert report["evidenceChecksPassed"] == 3
    assert report["library"]["estimatedCount"] == 0
    passed, failures = gate_report(report, 250.0)
    assert passed, failures
    print(
        f"Alignment data tests passed: {total_words} words aligned, estimated=0, "
        f"60-word MAE={report['overall']['maeMs']:.1f}ms, evidence checks=3/3."
    )


if __name__ == "__main__":
    main()

