from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "http://127.0.0.1:4173"
CANONICAL_TRAPS = {"原词陷阱", "无中生有", "因果倒置", "范围扩大", "数字偷换", "行动错位"}
NEW_IDS = [
    "campus-sustainability",
    "remote-work-wellbeing",
    "museum-night-tour",
    "deep-sea-microplastics",
    "language-and-memory",
    "ielts-library-membership",
]
PAPER_GROUP_IDS = [
    "cet4-news-1", "cet4-news-2", "cet4-news-3",
    "cet4-conv-1", "cet4-conv-2",
    "cet4-passage-1", "cet4-passage-2", "cet4-passage-3",
]
REAL_GROUP_IDS = [
    "cet6-2022-12-set1-conv-1", "cet6-2022-12-set1-conv-2",
    "cet6-2022-12-set1-passage-1", "cet6-2022-12-set1-passage-2",
    "cet6-2022-12-set1-recording-1", "cet6-2022-12-set1-recording-2", "cet6-2022-12-set1-recording-3",
]
ALL_BUILT_IDS = NEW_IDS + PAPER_GROUP_IDS + REAL_GROUP_IDS


def get_json(path: str) -> dict:
    with urllib.request.urlopen(f"{BASE_URL}{path}", timeout=5) as response:
        assert response.status == 200
        return json.loads(response.read().decode("utf-8"))


def main() -> None:
    catalog = get_json("/api/materials")["materials"]
    ids = [item["id"] for item in catalog]
    for material_id in ALL_BUILT_IDS:
        assert material_id in ids, f"{material_id} missing from material catalog"
    positions = [ids.index(material_id) for material_id in ALL_BUILT_IDS]
    assert positions == sorted(positions), "LIBRARY_ORDER must keep the new materials in stable order"

    for material_id in ALL_BUILT_IDS:
        path = ROOT / "data" / "library" / f"{material_id}.json"
        local = json.loads(path.read_text(encoding="utf-8"))
        required = {
            "id", "title", "level", "category", "exam", "section", "group_type",
            "topic", "scene", "duration", "audio_url", "sentences", "questions", "wordbook",
        }
        assert required.issubset(local), f"{material_id} missing top-level fields: {required - set(local)}"
        assert local.get("source") == "library"
        if material_id in REAL_GROUP_IDS:
            assert local.get("source_type") == "real"
            assert local.get("tag") == "真题收录"
            assert local.get("content_origin") == "real_exam"
        else:
            assert local.get("source_type") == "mock"
            assert local.get("tag") == "系统原创"
            assert local.get("content_origin") == "original"
        if material_id in NEW_IDS:
            assert len(local["sentences"]) >= 4 and len(local["questions"]) >= 3
        else:
            assert len(local["sentences"]) >= 2 and len(local["questions"]) >= 2
        assert local.get("words"), f"{material_id} has no word timestamps"
        for sentence in local["sentences"]:
            assert sentence.get("ipa") and "将在离线" not in sentence["ipa"]
            assert sentence.get("words"), f"{material_id} sentence has no word timestamps"
            assert sentence.get("syllables") and sentence.get("soundPoints")
            assert sentence.get("contrast", {}).get("actual")
        for question in local["questions"]:
            assert question.get("stem") and len(question.get("options", [])) == 4
            assert question.get("explanation") and "正式版" not in question["explanation"]
            assert question.get("traps") and question.get("option_analysis")
            assert set(question["traps"]) <= CANONICAL_TRAPS, f"{material_id} has non-canonical traps: {question['traps']}"

        detail = get_json(f"/api/materials/{material_id}")
        assert detail["id"] == material_id and detail["sentences"][0]["ipa"]
        audio_path = ROOT / detail["audio_url"].lstrip("/")
        assert audio_path.is_file(), f"audio missing: {audio_path}"
        request = urllib.request.Request(f"{BASE_URL}{detail['audio_url']}", headers={"Range": "bytes=0-199"})
        with urllib.request.urlopen(request, timeout=5) as response:
            assert response.status == 206
            assert response.headers.get("Content-Range", "").startswith("bytes 0-199/")
            assert len(response.read()) == 200

    for path in (ROOT / "data" / "library").glob("*.json"):
        payload = json.loads(path.read_text(encoding="utf-8"))
        assert "将在离线强制对齐" not in json.dumps(payload, ensure_ascii=False), f"{path.name} still contains placeholder IPA"
        assert payload.get("source") == "library", f"{path.name} source field mismatch"
        if payload.get("source_type") == "real":
            assert payload.get("tag") == "真题收录" and payload.get("content_origin") == "real_exam"
        else:
            assert payload.get("source_type") == "mock"
            assert payload.get("tag") == "系统原创" and payload.get("content_origin") == "original"

    for paper_id, expected_source in (("cet4-2025-12-set1", "mock"), ("cet6-2022-12-set1", "real")):
        paper = get_json(f"/api/papers/{paper_id}")
        assert paper["question_count"] == 25
        assert paper["source_type"] == expected_source
        assert len(paper["groups"]) == (8 if expected_source == "mock" else 7)
        request = urllib.request.Request(f"{BASE_URL}{paper['groups'][0]['audio_url']}", headers={"Range": "bytes=0-199"})
        with urllib.request.urlopen(request, timeout=5) as response:
            assert response.status == 206

    print(f"Built library acceptance passed: {len(ALL_BUILT_IDS)} structured materials including one real CET-6 paper, unified IPA/timeline, and range audio.")


if __name__ == "__main__":
    main()
