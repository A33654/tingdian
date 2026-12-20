from __future__ import annotations

import json
import os
import re
import secrets
import shutil
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

from .upload_builder import build_sentences, normalize_duration, parse_questions, split_transcript


MATERIAL_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_-]{1,79}$")
ALLOWED_AUDIO_SUFFIXES = {".mp3", ".m4a", ".wav", ".ogg", ".webm", ".aac"}
LIBRARY_ORDER = [
    "campus-service",
    "career-workshop",
    "volunteer-reading",
    "campus-sustainability",
    "remote-work-wellbeing",
    "museum-night-tour",
    "deep-sea-microplastics",
    "language-and-memory",
    "ielts-library-membership",
    "cet4-news-1",
    "cet4-news-2",
    "cet4-news-3",
    "cet4-conv-1",
    "cet4-conv-2",
    "cet4-passage-1",
    "cet4-passage-2",
    "cet4-passage-3",
    "cet6-2022-12-set1-conv-1",
    "cet6-2022-12-set1-conv-2",
    "cet6-2022-12-set1-passage-1",
    "cet6-2022-12-set1-passage-2",
    "cet6-2022-12-set1-recording-1",
    "cet6-2022-12-set1-recording-2",
    "cet6-2022-12-set1-recording-3",
]


class MaterialError(ValueError):
    pass


class MaterialStore:
    def __init__(self, project_root: Path, data_dir: str | Path | None = None):
        self.root = project_root.resolve()
        self.data_dir = (Path(data_dir).expanduser().resolve() if data_dir else self.root / "data")
        self.library_dir = self.data_dir / "library"
        self.papers_dir = self.data_dir / "papers"
        self.uploads_dir = self.data_dir / "uploads"
        self.recaps_path = self.data_dir / "recaps.json"
        self._lock = threading.RLock()

        self.library_dir.mkdir(parents=True, exist_ok=True)
        self.papers_dir.mkdir(parents=True, exist_ok=True)
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        if not self.recaps_path.exists():
            self._atomic_write(self.recaps_path, [])

    def _atomic_write(self, path: Path, value: Any) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(value, handle, ensure_ascii=False, indent=2)
            os.replace(temporary_name, path)
        except Exception:
            try:
                os.unlink(temporary_name)
            except OSError:
                pass
            raise

    @staticmethod
    def _read_json(path: Path) -> Any:
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise MaterialError(f"无法读取数据文件 {path.name}") from exc

    def _library_paths(self) -> list[Path]:
        paths = [path for path in self.library_dir.glob("*.json") if path.is_file()]
        order = {material_id: index for index, material_id in enumerate(LIBRARY_ORDER)}
        return sorted(paths, key=lambda path: (order.get(path.stem, 999), path.name))

    def _upload_paths(self) -> list[Path]:
        return sorted(
            (path for path in self.uploads_dir.glob("*/material.json") if path.is_file()),
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )

    @staticmethod
    def _summary(material: dict) -> dict:
        questions = material.get("questions", [])
        return {
            "id": material["id"],
            "title": material.get("title", "未命名材料"),
            "subtitle": material.get("subtitle", ""),
            "tag": material.get("tag", "系统推荐"),
            "content_origin": material.get("content_origin", "original"),
            "source_type": material.get("source_type", "mock"),
            "source": material.get("source", "library"),
            "level": material.get("level", "CET-4"),
            "category": material.get("category", "听力材料"),
            "exam": material.get("exam", ""),
            "exam_label": material.get("exam_label", ""),
            "section": material.get("section", ""),
            "section_label": material.get("section_label", ""),
            "group_type": material.get("group_type", material.get("category", "听力材料")),
            "topic": material.get("topic", ""),
            "scene": material.get("scene", ""),
            "accent": material.get("accent", ""),
            "difficulty": material.get("difficulty", ""),
            "paper_id": material.get("paper_id"),
            "duration": float(material.get("duration", 0)),
            "sentence_count": len(material.get("sentences", [])),
            "question_count": len(questions),
            "max_score": round(sum(float(question.get("points", 0)) for question in questions), 1),
            "question_types": sorted({question.get("type", "") for question in questions if question.get("type")}),
            "processing_status": (material.get("processing") or {}).get("status"),
            "owner_id": material.get("owner_id"),
            "created_at": material.get("created_at"),
        }

    def list_materials(
        self,
        exam: str | None = None,
        section: str | None = None,
        user_id: str | None = None,
    ) -> list[dict]:
        materials: list[dict] = []
        for path in self._library_paths():
            try:
                material = self._read_json(path)
            except MaterialError:
                continue
            material["source"] = "library"
            if exam and material.get("exam") != exam:
                continue
            if section and material.get("section") != section:
                continue
            materials.append(self._summary(material))
        for path in self._upload_paths():
            try:
                material = self._read_json(path)
            except MaterialError:
                continue
            material["source"] = "upload"
            if user_id is not None and material.get("owner_id", "local") != user_id:
                continue
            if exam and material.get("exam") != exam:
                continue
            if section and material.get("section") != section:
                continue
            materials.append(self._summary(material))
        return materials

    @staticmethod
    def _paper_summary(paper: dict) -> dict:
        sections = paper.get("sections", [])
        groups = [group for section in sections for group in section.get("groups", [])]
        return {
            "id": paper["id"],
            "title": paper.get("title", "未命名试卷"),
            "short_title": paper.get("short_title", paper.get("title", "未命名试卷")),
            "exam": paper.get("exam", ""),
            "exam_label": paper.get("exam_label", ""),
            "year": paper.get("year"),
            "month": paper.get("month"),
            "set": paper.get("set"),
            "description": paper.get("description", ""),
            "source_type": paper.get("source_type", "mock"),
            "content_origin": paper.get("content_origin", "original"),
            "time_limit_minutes": paper.get("time_limit_minutes", 25),
            "full_score": paper.get("full_score", 0),
            "audio_duration": paper.get("audio_duration", 0),
            "section_count": len(sections),
            "group_count": len(groups),
            "question_count": int(paper.get("question_count", 0) or sum(group.get("question_end", 0) - group.get("question_start", 0) + 1 for group in groups)),
            "tags": paper.get("tags", []),
        }

    def list_papers(self, exam: str | None = None) -> list[dict]:
        papers: list[dict] = []
        for path in sorted(self.papers_dir.glob("*.json")):
            try:
                paper = self._read_json(path)
            except MaterialError:
                continue
            if exam and paper.get("exam") != exam:
                continue
            papers.append(self._paper_summary(paper))
        return papers

    def get_paper(self, paper_id: str) -> dict:
        if not MATERIAL_ID_PATTERN.fullmatch(paper_id):
            raise MaterialError("找不到这套试卷")
        path = self.papers_dir / f"{paper_id}.json"
        if not path.is_file():
            raise MaterialError("找不到这套试卷")
        paper = self._read_json(path)
        resolved_sections: list[dict] = []
        flat_groups: list[dict] = []
        question_count = 0

        for section in paper.get("sections", []):
            resolved_groups: list[dict] = []
            for group_ref in section.get("groups", []):
                material = self.get_material(group_ref["material_id"])
                material["question_start"] = group_ref.get("question_start")
                material["question_end"] = group_ref.get("question_end")
                material["section_key"] = section.get("key")
                material["section_label"] = section.get("label")
                material["section_weight_percent"] = section.get("weight_percent", 0)
                resolved_groups.append(material)
                flat_groups.append(material)
                question_count += len(material.get("questions", []))
            resolved_sections.append({**section, "groups": resolved_groups})

        paper = dict(paper)
        paper["sections"] = resolved_sections
        paper["groups"] = flat_groups
        paper["question_count"] = question_count
        return paper

    def _locate(self, material_id: str) -> tuple[Path, str] | None:
        if not MATERIAL_ID_PATTERN.fullmatch(material_id):
            return None
        library_path = self.library_dir / f"{material_id}.json"
        if library_path.is_file():
            return library_path, "library"
        upload_path = self.uploads_dir / material_id / "material.json"
        if upload_path.is_file():
            return upload_path, "upload"
        return None

    def get_material(self, material_id: str, user_id: str | None = None) -> dict:
        located = self._locate(material_id)
        if not located:
            raise MaterialError("找不到这份听力材料")
        path, source = located
        material = self._read_json(path)
        material["source"] = source
        if source == "upload" and user_id is not None and material.get("owner_id", "local") != user_id:
            raise MaterialError("找不到这份听力材料")
        material.setdefault("tag", "系统推荐" if source == "library" else "我的上传")
        if source == "upload":
            material["audio_url"] = f"/api/materials/{material_id}/audio"
        return material

    def save_upload(
        self,
        *,
        audio_bytes: bytes,
        filename: str,
        transcript: str,
        questions_text: str,
        duration_value: str | float,
        title_value: str,
        owner_id: str = "local",
    ) -> dict:
        if not audio_bytes:
            raise MaterialError("上传的音频文件为空")
        if len(audio_bytes) > 160 * 1024 * 1024:
            raise MaterialError("音频文件不能超过 160MB")

        transcript = (transcript or "").strip()
        upload_mode = "text_guided" if transcript else "audio_only"
        texts = split_transcript(transcript) if transcript else []
        if transcript and not texts:
            raise MaterialError("无法从原文中解析出句子")

        suffix = Path(filename or "audio.wav").suffix.lower()
        if suffix not in ALLOWED_AUDIO_SUFFIXES:
            suffix = ".wav"

        material_id = f"upload-{int(time.time() * 1000)}-{secrets.token_hex(3)}"
        folder = self.uploads_dir / material_id
        folder.mkdir(parents=True, exist_ok=False)
        audio_name = f"audio{suffix}"
        (folder / audio_name).write_bytes(audio_bytes)

        duration = normalize_duration(duration_value)
        title = (title_value or "").strip() or Path(filename or "自定义听力").stem or "自定义听力"
        if texts:
            sentences = build_sentences(texts, duration)
            questions = parse_questions(questions_text, len(sentences))
            subtitle = f"我的上传 · {intro_snippet(sentences[0]['text'])}"
        else:
            sentences = [
                {
                    "id": "S01",
                    "index": 0,
                    "text": "正在自动转录音频…",
                    "start": 0.0,
                    "end": round(duration, 2),
                    "ipa": "等待自动转录与词级对齐…",
                    "syllables": [],
                    "stress": [],
                    "soundPoints": [],
                    "contrast": {"heard": "等待自动转录", "actual": "等待自动转录"},
                    "annotations": [],
                    "vocab": [],
                    "words": [],
                    "placeholder": True,
                }
            ]
            questions = []
            subtitle = "我的上传 · 音频自动转录与出题"

        material = {
            "id": material_id,
            "title": title[:80],
            "subtitle": subtitle,
            "tag": "我的上传",
            "source": "upload",
            "upload_mode": upload_mode,
            "transcript": transcript,
            "level": "自定义",
            "category": "上传材料",
            "duration": round(duration, 3),
            "audio_url": f"/api/materials/{material_id}/audio",
            "audio_file": audio_name,
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "sentences": sentences,
            "questions": questions,
            "wordbook": [],
            "owner_id": owner_id or "local",
            "processing": {
                "status": "queued",
                "version": 2,
                "stages": {},
                "warnings": [],
                "queued_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            },
        }
        with self._lock:
            self._atomic_write(folder / "material.json", material)
        material = dict(material)
        material.pop("audio_file", None)
        return material

    def update_upload_material(self, material_id: str, material: dict) -> dict:
        if not material_id.startswith("upload-") or not MATERIAL_ID_PATTERN.fullmatch(material_id):
            raise MaterialError("只能更新上传材料")
        folder = (self.uploads_dir / material_id).resolve()
        if self.uploads_dir.resolve() not in folder.parents or not (folder / "material.json").is_file():
            raise MaterialError("找不到上传材料")
        material = dict(material)
        material["id"] = material_id
        material["source"] = "upload"
        material["audio_url"] = f"/api/materials/{material_id}/audio"
        with self._lock:
            self._atomic_write(folder / "material.json", material)
        public = dict(material)
        public.pop("audio_file", None)
        return public

    def list_upload_ids(self) -> list[str]:
        return [
            path.parent.name
            for path in sorted(self.uploads_dir.glob("*/material.json"))
            if MATERIAL_ID_PATTERN.fullmatch(path.parent.name)
        ]

    def update_sentence_boundary(
        self,
        material_id: str,
        sentence_index: int,
        start: float,
        end: float,
        user_id: str | None = None,
    ) -> dict:
        material = self.get_material(material_id, user_id=user_id)
        if material.get("source") != "upload":
            raise MaterialError("系统内置材料的句界请通过数据文件维护")
        sentences = material.get("sentences", [])
        if not isinstance(sentence_index, int) or sentence_index < 0 or sentence_index >= len(sentences):
            raise MaterialError("句子序号不正确")
        try:
            start = float(start)
            end = float(end)
        except (TypeError, ValueError) as exc:
            raise MaterialError("句界时间必须是数字") from exc

        duration = float(material.get("duration", 0))
        minimum = float(sentences[sentence_index - 1]["end"]) if sentence_index > 0 else 0.0
        maximum = float(sentences[sentence_index + 1]["start"]) if sentence_index + 1 < len(sentences) else duration
        start = max(minimum, min(start, maximum - 0.05))
        end = max(start + 0.05, min(end, maximum))

        sentence = sentences[sentence_index]
        old_start = float(sentence.get("start", start))
        old_end = float(sentence.get("end", end))
        old_span = max(0.01, old_end - old_start)
        new_span = max(0.05, end - start)
        sentence["start"] = round(start, 3)
        sentence["end"] = round(end, 3)
        for word in sentence.get("words", []):
            word_start = float(word.get("start", old_start))
            word_end = float(word.get("end", word_start))
            word["start"] = round(start + (word_start - old_start) / old_span * new_span, 3)
            word["end"] = round(start + (word_end - old_start) / old_span * new_span, 3)

        flattened = []
        for item in sentences:
            for word in item.get("words", []):
                flattened.append({**word, "sentence_index": item.get("index", 0)})
        if flattened:
            material["words"] = flattened
        processing = material.setdefault("processing", {})
        processing["sentence_boundary_edited"] = True
        processing.setdefault("stages", {})["manual_boundary"] = {
            "status": "ready",
            "provider": "manual",
            "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        material["sentences"] = sentences
        return self.update_upload_material(material_id, material)

    def get_upload_audio_path(self, material_id: str, user_id: str | None = None) -> Path | None:
        if not MATERIAL_ID_PATTERN.fullmatch(material_id):
            return None
        folder = (self.uploads_dir / material_id).resolve()
        if self.uploads_dir.resolve() not in folder.parents:
            return None
        metadata_path = folder / "material.json"
        if not metadata_path.is_file():
            return None
        try:
            metadata = self._read_json(metadata_path)
        except MaterialError:
            return None
        if user_id is not None and metadata.get("owner_id", "local") != user_id:
            return None
        audio_name = metadata.get("audio_file")
        if not audio_name:
            return None
        audio_path = (folder / audio_name).resolve()
        if folder not in audio_path.parents or not audio_path.is_file():
            return None
        return audio_path

    def delete_material(self, material_id: str, user_id: str | None = None) -> bool:
        if not material_id.startswith("upload-") or not MATERIAL_ID_PATTERN.fullmatch(material_id):
            return False
        folder = (self.uploads_dir / material_id).resolve()
        if self.uploads_dir.resolve() not in folder.parents or not folder.is_dir():
            return False
        if user_id is not None:
            try:
                metadata = self._read_json(folder / "material.json")
            except MaterialError:
                return False
            if metadata.get("owner_id", "local") != user_id:
                return False
        with self._lock:
            shutil.rmtree(folder)
        return True

    def list_recaps(self, user_id: str | None = None) -> list[dict]:
        with self._lock:
            value = self._read_json(self.recaps_path)
        if not isinstance(value, list):
            return []
        if user_id is None:
            return value
        return [item for item in value if item.get("user_id", "local") == user_id]

    def add_recap(self, payload: dict, user_id: str = "local") -> dict:
        allowed = {
            "title",
            "elapsed",
            "stuck",
            "words",
            "correct",
            "total",
            "replacements",
            "hardest",
            "material_id",
        }
        recap = {key: payload.get(key) for key in allowed if key in payload}
        recap["id"] = f"recap-{int(time.time() * 1000)}-{secrets.token_hex(2)}"
        recap["createdAt"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        recap["title"] = str(recap.get("title") or "未命名训练")[:100]
        recap["user_id"] = user_id or "local"
        with self._lock:
            history = self.list_recaps()
            history.insert(0, recap)
            self._atomic_write(self.recaps_path, history[:30])
        return recap


def intro_snippet(text: str, limit: int = 34) -> str:
    compact = " ".join(text.split())
    return compact if len(compact) <= limit else f"{compact[:limit - 1]}…"
