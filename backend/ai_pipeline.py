from __future__ import annotations

import json
import logging
import math
import os
import re
import secrets
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from .materials import MaterialStore, intro_snippet


LOGGER = logging.getLogger("tingdian.ai")
ROOT = Path(__file__).resolve().parent.parent
CMUDICT_PATH = ROOT / "vendor" / "cmudict-data" / "cmudict.dict"
_FASTER_WHISPER_MODELS: dict[tuple[str, str, str, int], Any] = {}
_FASTER_WHISPER_LOCK = threading.RLock()
_HF_CLIENT_LOCK = threading.Lock()
_HF_CLIENT_CONFIGURED = False


def _configure_huggingface_client() -> None:
    """Use the OS trust store explicitly; httpx2's default truststore path can reject TLS chains on Windows."""
    global _HF_CLIENT_CONFIGURED
    if _HF_CLIENT_CONFIGURED:
        return
    with _HF_CLIENT_LOCK:
        if _HF_CLIENT_CONFIGURED:
            return
        try:
            import ssl
            import httpx2
            import huggingface_hub

            os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
            verify_context = ssl.create_default_context()
            huggingface_hub.set_client_factory(
                lambda: httpx2.Client(verify=verify_context, follow_redirects=True, timeout=None)
            )
            huggingface_hub.set_async_client_factory(
                lambda: httpx2.AsyncClient(verify=ssl.create_default_context(), follow_redirects=True, timeout=None)
            )
            huggingface_hub.close_session()
            _HF_CLIENT_CONFIGURED = True
        except Exception as exc:
            LOGGER.debug("HuggingFace client TLS configuration skipped: %s", exc)

ARPABET_TO_IPA = {
    "AA": "ɑ",
    "AE": "æ",
    "AH": "ʌ",
    "AO": "ɔ",
    "AW": "aʊ",
    "AY": "aɪ",
    "EH": "ɛ",
    "ER": "ɝ",
    "EY": "eɪ",
    "IH": "ɪ",
    "IY": "i",
    "OW": "oʊ",
    "OY": "ɔɪ",
    "UH": "ʊ",
    "UW": "u",
    "B": "b",
    "CH": "tʃ",
    "D": "d",
    "DH": "ð",
    "F": "f",
    "G": "ɡ",
    "HH": "h",
    "JH": "dʒ",
    "K": "k",
    "L": "l",
    "M": "m",
    "N": "n",
    "NG": "ŋ",
    "P": "p",
    "R": "r",
    "S": "s",
    "SH": "ʃ",
    "T": "t",
    "TH": "θ",
    "V": "v",
    "W": "w",
    "Y": "j",
    "Z": "z",
    "ZH": "ʒ",
}
VOWEL_PHONES = {"AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY", "IH", "IY", "OW", "OY", "UH", "UW"}

CONTRACTION_IPA = {
    "i'm": "aɪm",
    "i've": "aɪv",
    "i'll": "aɪl",
    "i'd": "aɪd",
    "you're": "jʊr",
    "you've": "juv",
    "we're": "wɪr",
    "we've": "wiv",
    "they're": "ðer",
    "they've": "ðeɪv",
    "don't": "doʊnt",
    "doesn't": "dʌzənt",
    "didn't": "dɪdənt",
    "can't": "kænt",
    "couldn't": "kʊdənt",
    "won't": "woʊnt",
    "wouldn't": "wʊdənt",
    "shouldn't": "ʃʊdənt",
    "isn't": "ɪzənt",
    "aren't": "ɑrnt",
    "wasn't": "wʌzənt",
    "weren't": "wɜrnt",
    "haven't": "hævənt",
    "hasn't": "hæzənt",
    "it's": "ɪts",
    "that's": "ðæts",
    "there's": "ðerz",
    "let's": "lɛts",
}

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "can", "could", "did", "do", "does", "for", "from", "had", "has", "have", "he", "her", "him", "his", "i", "in", "into", "is", "it", "its", "me", "my", "of", "on", "or", "our", "she", "so", "that", "the", "their", "them", "there", "they", "this", "to", "was", "we", "were", "what", "when", "where", "which", "who", "why", "will", "with", "would", "you", "your",
}

SIGNAL_PATTERNS = [
    "however", "but", "actually", "because", "due to", "so", "therefore", "result in", "why don't we",
    "should", "must", "never", "hardly", "rarely", "instead", "which", "until", "although", "while",
    "research", "study", "found", "shows", "suggests", "according to", "also", "plan to", "agree to",
]


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def allow_external_ai() -> bool:
    return os.environ.get("TINGDIAN_ALLOW_EXTERNAL_AI", "").strip().lower() in {"1", "true", "yes", "on"}


def normalized_word(word: str) -> str:
    return re.sub(r"^[^a-z0-9']+|[^a-z0-9']+$", "", word.lower())


def tokenize_words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", text or "")


def stem_word(word: str) -> str:
    word = word.lower()
    for suffix, replacement in (("ies", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
        if word.endswith(suffix) and len(word) > len(suffix) + 2:
            return word[: -len(suffix)] + replacement
    return word


def content_stems(text: str) -> set[str]:
    return {
        stem_word(word)
        for word in (normalized_word(token) for token in tokenize_words(text))
        if word and word not in STOPWORDS
    }


class PhoneticEngine:
    def __init__(self, dictionary_path: Path = CMUDICT_PATH):
        self.dictionary_path = dictionary_path
        self._dictionary: dict[str, list[str]] | None = None
        self._cache: dict[str, dict[str, Any]] = {}
        self._lock = threading.Lock()

    def _load(self) -> dict[str, list[str]]:
        if self._dictionary is not None:
            return self._dictionary
        dictionary: dict[str, list[str]] = {}
        if self.dictionary_path.is_file():
            with self.dictionary_path.open("r", encoding="utf-8", errors="ignore") as handle:
                for line in handle:
                    line = line.strip()
                    if not line or line.startswith(";;"):
                        continue
                    parts = line.split()
                    if len(parts) < 2:
                        continue
                    word = re.sub(r"\(\d+\)$", "", parts[0]).lower()
                    if word not in dictionary:
                        dictionary[word] = parts[1:]
        self._dictionary = dictionary
        return dictionary

    @staticmethod
    def _phone_ipa(phone: str, stress: int) -> str:
        base = re.sub(r"\d$", "", phone.upper())
        if base == "AH" and stress == 0:
            return "ə"
        if base == "ER" and stress == 0:
            return "ɚ"
        return ARPABET_TO_IPA.get(base, base.lower())

    @classmethod
    def _syllabify(cls, phones: list[str]) -> tuple[list[str], bool, bool]:
        parsed = []
        vowel_indices = []
        has_primary = False
        has_secondary = False
        for index, phone in enumerate(phones):
            match = re.fullmatch(r"([A-Z]+)([012])", phone.upper())
            if match:
                stress = int(match.group(2))
                has_primary = has_primary or stress == 1
                has_secondary = has_secondary or stress == 2
                if match.group(1) in VOWEL_PHONES:
                    vowel_indices.append(index)
                parsed.append((cls._phone_ipa(phone, stress), stress))
            else:
                parsed.append((cls._phone_ipa(phone, 0), 0))

        if not vowel_indices:
            return ["".join(part for part, _ in parsed)], has_primary, has_secondary

        starts = [0]
        for previous, current in zip(vowel_indices, vowel_indices[1:]):
            gap = current - previous - 1
            starts.append(current if gap <= 1 else current - 1)
        starts = sorted(set(starts))
        ends = starts[1:] + [len(parsed)]
        syllables = []
        for start, end in zip(starts, ends):
            chunk = parsed[start:end]
            stress = max((item[1] for item in chunk), default=0)
            prefix = "ˈ" if stress == 1 else "ˌ" if stress == 2 else ""
            syllables.append(prefix + "".join(item[0] for item in chunk))
        return syllables, has_primary, has_secondary

    @staticmethod
    def _fallback_ipa(word: str) -> str:
        value = word.lower()
        replacements = [
            ("tion", "ʃən"), ("sion", "ʒən"), ("ough", "oʊ"), ("igh", "aɪ"), ("tch", "tʃ"),
            ("sh", "ʃ"), ("ch", "tʃ"), ("th", "θ"), ("ph", "f"), ("ng", "ŋ"),
            ("ee", "i"), ("ea", "i"), ("oo", "u"), ("ou", "aʊ"), ("ow", "oʊ"),
            ("ai", "eɪ"), ("ay", "eɪ"), ("oa", "oʊ"), ("oi", "ɔɪ"), ("oy", "ɔɪ"),
            ("ar", "ɑr"), ("er", "ər"), ("ir", "ɜr"), ("ur", "ɜr"), ("or", "ɔr"),
            ("qu", "kw"), ("ck", "k"), ("x", "ks"), ("c", "k"), ("q", "k"),
        ]
        for source, target in replacements:
            value = value.replace(source, target)
        vowel_map = {"a": "æ", "e": "ɛ", "i": "ɪ", "o": "ɑ", "u": "ʌ", "y": "i"}
        value = "".join(vowel_map.get(char, char) for char in value)
        value = re.sub(r"[^a-zæɛɪɑʌiəʃʒθðŋtʃdʒaʊeɪoʊɔɪɑrərɜɔkɡkwks]", "", value)
        return f"ˈ{value or 'ə'}"

    def lookup(self, word: str) -> dict[str, Any]:
        key = word.lower()
        if key in self._cache:
            return self._cache[key]
        with self._lock:
            if key in self._cache:
                return self._cache[key]
            dictionary = self._load()
            if key in CONTRACTION_IPA:
                result = {
                    "word": word,
                    "ipa": CONTRACTION_IPA[key],
                    "syllables": [CONTRACTION_IPA[key]],
                    "stress": [],
                    "found": True,
                }
            elif key in dictionary:
                syllables, has_primary, has_secondary = self._syllabify(dictionary[key])
                combined = "·".join(syllables)
                result = {
                    "word": word,
                    "ipa": combined,
                    "syllables": syllables,
                    "word_syllables": combined,
                    "stress": [combined] if has_primary or has_secondary else [],
                    "found": True,
                }
            else:
                fallback = self._fallback_ipa(key)
                result = {
                    "word": word,
                    "ipa": fallback,
                    "syllables": [fallback],
                    "word_syllables": fallback,
                    "stress": [fallback],
                    "found": False,
                }
            self._cache[key] = result
            return result

    def analyze_sentence(self, sentence: dict) -> tuple[dict, int, int]:
        words = tokenize_words(sentence.get("text", ""))
        lookups = [self.lookup(word) for word in words]
        known = sum(1 for item in lookups if item["found"])
        stripped_ipa = []
        syllables: list[str] = []
        stress: list[str] = []
        for item in lookups:
            stripped_ipa.append(item["ipa"].replace("ˈ", "").replace("ˌ", ""))
            label = item.get("word_syllables") or item["ipa"]
            syllables.append(label)
            if "ˈ" in label or "ˌ" in label:
                stress.append(label)

        heard = "/" + " ".join(stripped_ipa) + "/" if stripped_ipa else "/—/"
        annotation_after = {int(item.get("afterIndex", -1)): item for item in sentence.get("annotations", [])}
        actual_parts: list[str] = []
        for index, item in enumerate(lookups):
            actual_parts.append(item["ipa"].replace("ˈ", "").replace("ˌ", ""))
            if index in annotation_after and index + 1 < len(lookups):
                actual_parts.append("‿")
        actual_raw = " ".join(actual_parts).replace(" ‿ ", "‿")
        actual = f"/{actual_raw}/" if actual_raw else "/—/"

        sound_points: list[str] = []
        for annotation in sentence.get("annotations", []):
            sound_points.append(f"{annotation.get('title', '连读')}：{annotation.get('desc', '')} {annotation.get('sound', '')}".strip())
        if not sound_points and lookups:
            stressed = [item["word"] for item in lookups if "ˈ" in item["ipa"]][:3]
            if stressed:
                sound_points.append(f"重读落在 {', '.join(stressed)}；弱读词需要缩短并让出重拍。")
        if lookups and known / len(lookups) < 0.6:
            sound_points.append("少数词使用了规则音标回退，建议结合原音频确认音素边界。")

        sentence["ipa"] = "/" + " ".join(item["ipa"] for item in lookups) + "/" if lookups else "/—/"
        sentence["syllables"] = syllables
        sentence["stress"] = stress
        sentence["soundPoints"] = sound_points[:5]
        sentence["contrast"] = {"heard": heard, "actual": actual}
        return sentence, known, len(lookups)


class AlignmentService:
    def __init__(self, store: MaterialStore):
        self.store = store

    def run(
        self,
        material_id: str,
        material: dict,
        audio_path: Path | str | None = None,
        *,
        asr_words: list[dict] | None = None,
        provider_override: str | None = None,
    ) -> dict:
        sentences = material.get("sentences", [])
        duration = float(material.get("duration") or 0)
        provider = os.environ.get("TINGDIAN_ASR_PROVIDER", "auto").strip().lower()
        transcript_hint = " ".join(str(sentence.get("text") or "") for sentence in sentences)[:500]
        words: list[dict] = []
        used_provider = "local-estimated"
        warning = ""

        if asr_words:
            words = list(asr_words)
            used_provider = provider_override or "asr-aligned"
        elif provider in {"auto", "faster-whisper"}:
            try:
                words = self._faster_whisper_word_timestamps(
                    material_id,
                    audio_path=audio_path,
                    transcript_hint=transcript_hint,
                )
                used_provider = "faster-whisper-word"
            except Exception as exc:
                if provider == "faster-whisper":
                    warning = f"faster-whisper 不可用，已回退到句界估算：{type(exc).__name__}"
                LOGGER.info("faster-whisper unavailable for %s: %s", material_id, exc)

        if not words and not asr_words and provider in {"auto", "openai"} and allow_external_ai() and os.environ.get("OPENAI_API_KEY"):
            try:
                source_audio = Path(audio_path) if audio_path else self.store.get_upload_audio_path(material_id)
                if not source_audio:
                    raise RuntimeError("找不到上传音频")
                words = self._openai_word_timestamps(source_audio, material.get("title", ""))
                used_provider = "openai-whisper-word"
            except Exception as exc:
                warning = f"外部词级对齐失败，已回退到句界估算：{type(exc).__name__}"
                LOGGER.warning("ASR alignment failed for %s: %s", material_id, exc)

        if words:
            words = self._align_transcript_to_asr(sentences, words, duration)
        else:
            words = self._estimate_word_timestamps(sentences, duration)
        for word in words:
            word["alignment_provider"] = used_provider
            if used_provider == "local-estimated":
                word["source"] = "estimated"

        for sentence in sentences:
            sentence_words = [word for word in words if word["sentence_index"] == sentence.get("index", 0)]
            sentence["words"] = sentence_words
            if sentence_words and used_provider != "local-estimated":
                sentence["start"] = round(max(0.0, sentence_words[0]["start"]), 3)
                sentence["end"] = round(min(duration, sentence_words[-1]["end"]), 3)

        return {
            "sentences": sentences,
            "words": words,
            "stage": {
                "status": "ready",
                "provider": used_provider,
                "word_count": len(words),
                "anchored_count": sum(1 for word in words if word.get("source") == "asr-aligned"),
                "interpolated_count": sum(1 for word in words if word.get("source") == "asr-interpolated"),
                "updated_at": utc_now(),
            },
            "warning": warning,
        }

    @staticmethod
    def _estimate_word_timestamps(sentences: list[dict], duration: float) -> list[dict]:
        words: list[dict] = []
        for sentence in sentences:
            tokens = tokenize_words(sentence.get("text", ""))
            if not tokens:
                continue
            start = float(sentence.get("start", 0))
            end = float(sentence.get("end", duration))
            weights = [max(3, len(token)) for token in tokens]
            total = sum(weights)
            cursor = start
            for token, weight in zip(tokens, weights):
                span = (end - start) * weight / total
                words.append(
                    {
                        "word": token,
                        "normalized": normalized_word(token),
                        "start": round(cursor, 3),
                        "end": round(min(end, cursor + span), 3),
                        "sentence_index": sentence.get("index", 0),
                        "source": "estimated",
                    }
                )
                cursor += span
        return words

    @staticmethod
    def _align_transcript_to_asr(sentences: list[dict], asr_words: list[dict], duration: float) -> list[dict]:
        transcript_tokens: list[tuple[int, str]] = []
        for sentence in sentences:
            for token in tokenize_words(sentence.get("text", "")):
                transcript_tokens.append((sentence.get("index", 0), token))
        if not transcript_tokens:
            return []

        normalized_asr = [
            {
                "word": str(item.get("word", "")).strip(),
                "normalized": normalized_word(str(item.get("word", ""))),
                "start": float(item.get("start", 0)),
                "end": float(item.get("end", 0)),
            }
            for item in asr_words
            if normalized_word(str(item.get("word", "")))
        ]
        if not normalized_asr:
            return AlignmentService._estimate_word_timestamps(sentences, duration)

        n, m = len(transcript_tokens), len(normalized_asr)
        costs = [[0] * (m + 1) for _ in range(n + 1)]
        moves: list[list[str]] = [[""] * (m + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            costs[i][0] = i
            moves[i][0] = "delete"
        for j in range(1, m + 1):
            costs[0][j] = j
            moves[0][j] = "insert"
        for i in range(1, n + 1):
            transcript_word = normalized_word(transcript_tokens[i - 1][1])
            for j in range(1, m + 1):
                substitution = 0 if transcript_word == normalized_asr[j - 1]["normalized"] else 1
                candidates = [
                    (costs[i - 1][j - 1] + substitution, "pair"),
                    (costs[i - 1][j] + 1, "delete"),
                    (costs[i][j - 1] + 1, "insert"),
                ]
                best_cost, best_move = min(candidates, key=lambda item: item[0])
                costs[i][j] = best_cost
                moves[i][j] = best_move

        pairs: list[tuple[int, int]] = []
        i, j = n, m
        while i > 0 or j > 0:
            move = moves[i][j]
            if move == "pair":
                pairs.append((i - 1, j - 1))
                i -= 1
                j -= 1
            elif move == "delete":
                i -= 1
            else:
                j -= 1
        pairs.reverse()

        anchors: dict[int, tuple[float, float]] = {}
        exact_matches: set[int] = set()
        for token_index, asr_index in pairs:
            start = max(0.0, min(duration, normalized_asr[asr_index]["start"]))
            end = max(start + 0.02, min(duration, normalized_asr[asr_index]["end"]))
            anchors[token_index] = (start, end)
            if normalized_word(transcript_tokens[token_index][1]) == normalized_asr[asr_index]["normalized"]:
                exact_matches.add(token_index)

        if not anchors:
            return AlignmentService._estimate_word_timestamps(sentences, duration)

        times: list[tuple[float, float] | None] = [None] * n
        for index, value in anchors.items():
            times[index] = value
        anchor_indices = sorted(anchors)

        def interpolate_range(start_index: int, end_index: int, range_start: float, range_end: float) -> None:
            count = end_index - start_index + 1
            weights = [max(3, len(transcript_tokens[index][1])) for index in range(start_index, end_index + 1)]
            total = sum(weights)
            cursor = range_start
            usable = max(0.02 * count, range_end - range_start)
            for index, weight in zip(range(start_index, end_index + 1), weights):
                span = usable * weight / total
                times[index] = (cursor, cursor + span)
                cursor += span

        first_anchor = anchor_indices[0]
        if first_anchor > 0:
            first_start = max(0.0, anchors[first_anchor][0] - first_anchor * 0.22)
            interpolate_range(0, first_anchor - 1, first_start, anchors[first_anchor][0])
        last_anchor = anchor_indices[-1]
        if last_anchor < n - 1:
            remaining = max(0.0, duration - anchors[last_anchor][1])
            expected = (n - 1 - last_anchor) * 0.25
            interpolate_range(last_anchor + 1, n - 1, anchors[last_anchor][1], anchors[last_anchor][1] + min(remaining, expected))
        for left, right in zip(anchor_indices, anchor_indices[1:]):
            if right == left + 1:
                continue
            range_start = anchors[left][1]
            range_end = max(range_start + 0.02 * (right - left - 1), anchors[right][0])
            interpolate_range(left + 1, right - 1, range_start, range_end)

        output = []
        previous_start = 0.0
        for index, ((sentence_index, display_word), timing) in enumerate(zip(transcript_tokens, times)):
            start, end = timing or (0.0, 0.02)
            start = max(previous_start, max(0.0, min(duration, start)))
            if duration >= 0.02:
                start = min(start, duration - 0.02)
            end = min(duration, max(start + 0.02, end)) if duration > 0 else max(start + 0.02, end)
            previous_start = start
            anchored = index in anchors
            output.append(
                {
                    "word": display_word,
                    "normalized": normalized_word(display_word),
                    "start": round(start, 3),
                    "end": round(end, 3),
                    "sentence_index": sentence_index,
                    "source": "asr-aligned" if anchored else "asr-interpolated",
                    "matched": anchored,
                    "exact_match": index in exact_matches,
                }
            )
        return output

    @staticmethod
    def _openai_word_timestamps(audio_path: Path, transcript_hint: str) -> list[dict]:
        api_key = os.environ.get("OPENAI_API_KEY", "").strip()
        base_url = os.environ.get("TINGDIAN_OPENAI_BASE_URL") or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1"
        model = os.environ.get("TINGDIAN_ASR_MODEL") or "whisper-1"
        boundary = f"----tingdian{secrets.token_hex(8)}"
        chunks: list[bytes] = []

        def add_field(name: str, value: str) -> None:
            chunks.extend(
                [
                    f"--{boundary}\r\n".encode(),
                    f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode(),
                    value.encode("utf-8"),
                    b"\r\n",
                ]
            )

        add_field("model", model)
        add_field("response_format", "verbose_json")
        add_field("timestamp_granularities[]", "word")
        add_field("language", "en")
        if transcript_hint:
            add_field("prompt", transcript_hint[:180])
        content_type = "audio/wav" if audio_path.suffix.lower() == ".wav" else "application/octet-stream"
        chunks.extend(
            [
                f"--{boundary}\r\n".encode(),
                f'Content-Disposition: form-data; name="file"; filename="{audio_path.name}"\r\n'.encode(),
                f"Content-Type: {content_type}\r\n\r\n".encode(),
                audio_path.read_bytes(),
                b"\r\n",
                f"--{boundary}--\r\n".encode(),
            ]
        )
        request = urllib.request.Request(
            f"{base_url.rstrip('/')}/audio/transcriptions",
            data=b"".join(chunks),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": f"multipart/form-data; boundary={boundary}",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=120) as response:
            payload = json.loads(response.read().decode("utf-8"))
        words = payload.get("words")
        if isinstance(words, list) and words:
            return words
        segments = payload.get("segments")
        if isinstance(segments, list):
            fallback = []
            for segment in segments:
                fallback.append(
                    {
                        "word": segment.get("text", ""),
                        "start": segment.get("start", 0),
                        "end": segment.get("end", 0),
                    }
                )
            return fallback
        return []

    @staticmethod
    def _faster_whisper_runtime() -> tuple[Any, str, int]:
        try:
            from faster_whisper import WhisperModel  # type: ignore
        except ImportError as exc:
            raise RuntimeError("faster-whisper 未安装") from exc
        _configure_huggingface_client()
        model_name = os.environ.get("TINGDIAN_FASTER_WHISPER_MODEL", "base.en")
        device = os.environ.get("TINGDIAN_FASTER_WHISPER_DEVICE", "cpu").strip() or "cpu"
        compute_type = os.environ.get("TINGDIAN_FASTER_WHISPER_COMPUTE_TYPE") or ("int8" if device == "cpu" else "float16")
        try:
            cpu_threads = max(1, int(os.environ.get("TINGDIAN_FASTER_WHISPER_THREADS", str(min(8, os.cpu_count() or 4)))))
        except ValueError:
            cpu_threads = min(8, os.cpu_count() or 4)
        try:
            beam_size = max(1, int(os.environ.get("TINGDIAN_FASTER_WHISPER_BEAM_SIZE", "5")))
        except ValueError:
            beam_size = 5
        key = (model_name, device, compute_type, cpu_threads)
        with _FASTER_WHISPER_LOCK:
            model = _FASTER_WHISPER_MODELS.get(key)
            if model is None:
                download_root = os.environ.get("TINGDIAN_FASTER_WHISPER_DOWNLOAD_ROOT") or None
                model = WhisperModel(
                    model_name,
                    device=device,
                    compute_type=compute_type,
                    cpu_threads=cpu_threads,
                    download_root=download_root,
                )
                _FASTER_WHISPER_MODELS[key] = model
        return model, model_name, beam_size

    @classmethod
    def _run_faster_whisper(cls, source_audio: Path, *, vad_filter: bool = False) -> dict:
        audio = cls._decode_audio_for_whisper(source_audio)
        duration = len(audio) / 16000.0
        model, model_name, beam_size = cls._faster_whisper_runtime()
        with _FASTER_WHISPER_LOCK:
            segments, _info = model.transcribe(
                audio,
                word_timestamps=True,
                language="en",
                beam_size=beam_size,
                best_of=beam_size,
                temperature=0.0,
                condition_on_previous_text=False,
                vad_filter=vad_filter,
            )
            words: list[dict] = []
            segment_rows: list[dict] = []
            texts: list[str] = []
            for segment in segments:
                segment_words: list[dict] = []
                for word in segment.words or []:
                    token = str(word.word or "").strip()
                    if not normalized_word(token):
                        continue
                    item = {
                        "word": token,
                        "start": round(float(word.start), 3),
                        "end": round(float(word.end), 3),
                        "probability": round(float(getattr(word, "probability", 0.0) or 0.0), 4),
                    }
                    words.append(item)
                    segment_words.append(item)
                segment_text = str(segment.text or "").strip()
                if not segment_text and segment_words:
                    segment_text = " ".join(item["word"] for item in segment_words)
                if segment_text:
                    texts.append(segment_text)
                    segment_rows.append(
                        {
                            "start": round(float(segment.start), 3),
                            "end": round(float(segment.end), 3),
                            "text": segment_text,
                            "words": segment_words,
                        }
                    )
        return {
            "provider": "faster-whisper-word",
            "model": model_name,
            "language": "en",
            "duration": round(duration, 3),
            "text": " ".join(texts).strip(),
            "segments": segment_rows,
            "words": words,
        }

    def transcribe_audio(self, material_id: str, audio_path: Path | str | None = None) -> dict:
        """Transcribe an audio file into timestamped English sentences for the content-supply pipeline."""
        provider = os.environ.get("TINGDIAN_ASR_PROVIDER", "auto").strip().lower()
        source_audio = Path(audio_path) if audio_path else self.store.get_upload_audio_path(material_id)
        if not source_audio:
            raise RuntimeError("找不到上传音频")
        errors: list[str] = []
        if provider in {"auto", "faster-whisper"}:
            try:
                result = self._run_faster_whisper(source_audio, vad_filter=True)
                result["provider"] = "faster-whisper-transcribe"
                return result
            except Exception as exc:
                errors.append(f"faster-whisper:{type(exc).__name__}")
        if provider in {"auto", "openai"} and allow_external_ai() and os.environ.get("OPENAI_API_KEY"):
            try:
                raw_words = self._openai_word_timestamps(source_audio, "")
                words = []
                for word in raw_words:
                    token = str(word.get("word") or "").strip()
                    if not normalized_word(token):
                        continue
                    words.append(
                        {
                            "word": token,
                            "start": round(float(word.get("start", 0)), 3),
                            "end": round(float(word.get("end", 0)), 3),
                        }
                    )
                if words:
                    text = " ".join(item["word"] for item in words).strip()
                    start = min(item["start"] for item in words)
                    end = max(item["end"] for item in words)
                    return {
                        "provider": "openai-whisper-word",
                        "model": os.environ.get("TINGDIAN_ASR_MODEL") or "whisper-1",
                        "language": "en",
                        "duration": round(max(end, 0.0), 3),
                        "text": text,
                        "segments": [{"start": start, "end": end, "text": text, "words": words}],
                        "words": words,
                    }
                errors.append("openai:empty")
            except Exception as exc:
                errors.append(f"openai:{type(exc).__name__}")
        raise RuntimeError("自动转录不可用（" + ", ".join(errors or ["未配置 provider"]) + "）")

    def _faster_whisper_word_timestamps(
        self,
        material_id: str,
        audio_path: Path | str | None = None,
        transcript_hint: str = "",
    ) -> list[dict]:
        source_audio = Path(audio_path) if audio_path else self.store.get_upload_audio_path(material_id)
        if not source_audio:
            raise RuntimeError("找不到上传音频")
        _ = transcript_hint
        return self._run_faster_whisper(source_audio, vad_filter=False)["words"]

    @staticmethod
    def _decode_audio_for_whisper(source_audio: Path) -> Any:
        """Decode any PyAV-supported audio to 16 kHz mono float32 without relying on av.open(metadata_errors=...)."""
        try:
            import av
            import numpy as np
            from av.audio.resampler import AudioResampler
        except ImportError as exc:
            raise RuntimeError("PyAV/numpy 不可用") from exc
        chunks: list[Any] = []
        try:
            with av.open(str(source_audio), mode="r") as container:
                stream = next((item for item in container.streams if item.type == "audio"), None)
                if stream is None:
                    raise RuntimeError("音频文件没有音轨")
                resampler = AudioResampler(format="s16", layout="mono", rate=16000)
                for frame in container.decode(stream):
                    for output in resampler.resample(frame):
                        chunks.append(output.to_ndarray().reshape(-1))
                for output in resampler.resample(None):
                    chunks.append(output.to_ndarray().reshape(-1))
        except Exception as exc:
            raise RuntimeError(f"音频解码失败：{type(exc).__name__}") from exc
        if not chunks:
            raise RuntimeError("音频解码结果为空")
        return np.concatenate(chunks).astype(np.float32) / 32768.0


class EnrichmentService:
    def run(self, material: dict) -> dict:
        questions = material.get("questions", [])
        sentences = material.get("sentences", [])
        provider = "rules"
        warnings: list[str] = []
        generation_stage = None
        if not questions:
            from .question_generator import QuestionGenerator

            try:
                requested = max(3, min(5, int(os.environ.get("TINGDIAN_GENERATED_QUESTION_COUNT", "4"))))
            except ValueError:
                requested = 4
            generator = QuestionGenerator()
            questions = generator.generate(sentences, count=requested)
            material["questions"] = questions
            generation_stage = {
                "status": "ready" if questions else "empty",
                "provider": generator.last_provider,
                "mode": "llm" if generator.last_provider in {"deepseek", "openai"} else "rules",
                "count": len(questions),
                "requested": requested,
                "updated_at": utc_now(),
            }
            if not questions:
                warnings.append("未能生成符合证据校验条件的题目")

        pending_questions = [question for question in questions if not question.get("enrichment_provider")]
        if pending_questions and allow_external_ai():
            try:
                enriched = self._llm_enrich(sentences, pending_questions)
                if enriched:
                    self._merge_llm_enrichment(pending_questions, enriched)
                    provider = self._active_llm_provider()
            except Exception as exc:
                warnings.append(f"LLM 解题信息生成失败，已使用规则补全：{type(exc).__name__}")
                LOGGER.warning("LLM enrichment failed: %s", exc)

        for question in pending_questions:
            if question.get("enrichment_provider"):
                continue
            self._rule_enrich_question(question, sentences)
        if questions and not pending_questions:
            if generation_stage:
                provider = generation_stage.get("provider", provider)
            else:
                existing_providers = {str(item.get("enrichment_provider")) for item in questions if item.get("enrichment_provider")}
                provider = next(iter(existing_providers)) if len(existing_providers) == 1 else "prefilled"

        return {
            "questions": questions,
            "stage": {"status": "ready", "provider": provider, "question_count": len(questions), "updated_at": utc_now()},
            "generation": generation_stage,
            "warnings": warnings,
        }

    @staticmethod
    def _active_llm_provider() -> str:
        requested = os.environ.get("TINGDIAN_LLM_PROVIDER", "auto").strip().lower()
        if requested in {"deepseek", "openai"}:
            return requested
        if os.environ.get("DEEPSEEK_API_KEY"):
            return "deepseek"
        if os.environ.get("OPENAI_API_KEY"):
            return "openai"
        return "none"

    @classmethod
    def _llm_enrich(cls, sentences: list[dict], questions: list[dict]) -> list[dict]:
        provider = cls._active_llm_provider()
        if provider == "deepseek":
            api_key = os.environ.get("DEEPSEEK_API_KEY", "")
            base_url = os.environ.get("TINGDIAN_LLM_BASE_URL", "https://api.deepseek.com")
            model = os.environ.get("TINGDIAN_LLM_MODEL") or "deepseek-chat"
        elif provider == "openai":
            api_key = os.environ.get("OPENAI_API_KEY", "")
            base_url = os.environ.get("TINGDIAN_OPENAI_BASE_URL") or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1"
            model = os.environ.get("TINGDIAN_LLM_MODEL") or "gpt-4.1-mini"
        else:
            return []

        compact_sentences = [
            {"index": item.get("index"), "text": item.get("text", "")}
            for item in sentences
        ]
        compact_questions = [
            {
                "id": question.get("id"),
                "stem": question.get("stem", ""),
                "options": question.get("options", []),
                "answer": question.get("answer"),
                "evidence": question.get("evidence"),
            }
            for question in questions
        ]
        user_payload = {"sentences": compact_sentences, "questions": compact_questions}
        system_prompt = (
            "You are an English-listening exam analyst. Use ONLY the supplied transcript and evidence sentence. "
            "Return valid JSON only. For each question, provide: explanation in concise Chinese; replacements as an array "
            "of {from,to,kind} where from paraphrases the evidence or question and to is the exact phrase from evidence; "
            "signals as an array of exact English cue words from the evidence; traps as an array using labels such as "
            "'原词陷阱','因果倒置','范围扩大','答非所问','无中生有','正反表达'; option_analysis as four short Chinese strings in option order. "
            'Do not invent facts absent from the evidence. Output {"questions": [...]} with matching ids.'
        )
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.1,
            "max_tokens": 2800,
        }
        request = urllib.request.Request(
            f"{base_url.rstrip('/')}/chat/completions",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=90) as response:
            response_payload = json.loads(response.read().decode("utf-8"))
        content = response_payload.get("choices", [{}])[0].get("message", {}).get("content", "")
        parsed = json.loads(content)
        questions_result = parsed.get("questions")
        return questions_result if isinstance(questions_result, list) else []

    @staticmethod
    def _clean_text(value: Any, limit: int) -> str:
        return re.sub(r"\s+", " ", str(value or "")).strip()[:limit]

    @classmethod
    def _merge_llm_enrichment(cls, questions: list[dict], enriched: list[dict]) -> None:
        by_id = {str(item.get("id")): item for item in enriched if isinstance(item, dict) and item.get("id")}
        for index, question in enumerate(questions):
            item = by_id.get(str(question.get("id"))) or (enriched[index] if index < len(enriched) else None)
            if not item:
                continue
            question["explanation"] = cls._clean_text(item.get("explanation"), 500) or question.get("explanation", "")
            replacements = []
            for replacement in item.get("replacements", [])[:4]:
                if not isinstance(replacement, dict):
                    continue
                source = cls._clean_text(replacement.get("from"), 120)
                target = cls._clean_text(replacement.get("to"), 160)
                if source and target:
                    replacements.append({"from": source, "to": target, "kind": cls._clean_text(replacement.get("kind"), 30) or "同义替换"})
            question["replacements"] = replacements
            question["signals"] = [cls._clean_text(value, 40) for value in item.get("signals", [])[:8] if cls._clean_text(value, 40)]
            question["traps"] = [cls._clean_text(value, 30) for value in item.get("traps", [])[:6] if cls._clean_text(value, 30)]
            analyses = [cls._clean_text(value, 180) for value in item.get("option_analysis", [])[:4]]
            if len(analyses) == len(question.get("options", [])):
                question["option_analysis"] = analyses
            question["enrichment_provider"] = cls._active_llm_provider()

    @staticmethod
    def _rule_enrich_question(question: dict, sentences: list[dict]) -> None:
        options = question.get("options", [])
        answer_index = question.get("answer")
        evidence_index = question.get("evidence", 0)
        evidence_text = sentences[evidence_index].get("text", "") if 0 <= evidence_index < len(sentences) else ""
        evidence_stems = content_stems(evidence_text)
        stem_lower = question.get("stem", "").lower()

        signals = []
        lower_evidence = f" {evidence_text.lower()} "
        for pattern in SIGNAL_PATTERNS:
            if pattern in lower_evidence and pattern not in signals:
                signals.append(pattern)
        if not signals:
            for pattern in SIGNAL_PATTERNS:
                if pattern in f" {stem_lower} " and pattern not in signals:
                    signals.append(pattern)
        question["signals"] = signals[:6]

        if isinstance(answer_index, int) and 0 <= answer_index < len(options):
            correct_option = options[answer_index]
            answer_stems = content_stems(correct_option)
            overlap = sorted(answer_stems & evidence_stems)
            clauses = [item.strip() for item in re.split(r"[,;:.!?]", evidence_text) if len(item.strip()) > 4]
            best_clause = max(clauses, key=lambda item: len(content_stems(item) & answer_stems), default=evidence_text)
            source_phrase = best_clause[:150]
            replacement_kind = "词对词替换" if len(tokenize_words(source_phrase)) <= 3 and len(tokenize_words(correct_option)) <= 3 else "短语替换"
            question["replacements"] = [
                {"from": correct_option[:120], "to": source_phrase, "kind": replacement_kind}
            ] if correct_option and source_phrase else []
            question["explanation"] = (
                f"依据句 S{evidence_index + 1:02d} 指出：{source_phrase}。正确选项对其进行了概括或同义改写；"
                "其余选项需要核对是否出现原词干扰或逻辑偷换。"
            )
        else:
            question.setdefault("replacements", [])
            question.setdefault("explanation", "请结合依据句核对答案。")

        traps: list[str] = []
        analyses: list[str] = []
        for index, option in enumerate(options):
            option_stems = content_stems(option)
            overlap = sorted(option_stems & evidence_stems)
            if index == answer_index:
                analyses.append(f"正确：与依据句 S{evidence_index + 1:02d} 的同义或概括表达一致。")
            elif overlap:
                analyses.append(f"原文出现 {'、'.join(overlap[:3])} 等原词，但该选项没有回答问题或偷换了逻辑。")
                traps.append("原词陷阱")
            else:
                analyses.append("依据句没有支持该选项，属于无中生有或无关信息。")
                traps.append("无中生有")
        if stem_lower.startswith("why") and "因果倒置" not in traps:
            traps.append("因果倒置")
        if any(word in stem_lower for word in ("mainly", "main purpose", "purpose of")) and "范围扩大" not in traps:
            traps.append("范围扩大")
        question["traps"] = list(dict.fromkeys(traps))[:5]
        question["option_analysis"] = analyses
        question["enrichment_provider"] = "rules"


class PipelineError(RuntimeError):
    pass


class PipelineService:
    def __init__(self, store: MaterialStore, max_workers: int = 2):
        self.store = store
        self.executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="tingdian-ai")
        self.alignment = AlignmentService(store)
        self.phonetics = PhoneticEngine()
        self.enrichment = EnrichmentService()
        self._pending: set[str] = set()
        self._rerun_requested: set[str] = set()
        self._lock = threading.Lock()

    def enqueue(self, material_id: str, force: bool = False) -> bool:
        if not material_id.startswith("upload-"):
            return False
        with self._lock:
            if material_id in self._pending:
                if force:
                    self._rerun_requested.add(material_id)
                return False
            self._pending.add(material_id)
        material = self.store.get_material(material_id)
        processing = material.setdefault("processing", {})
        processing["status"] = "queued"
        processing["queued_at"] = utc_now()
        processing.setdefault("stages", {})
        processing.setdefault("warnings", [])
        self.store.update_upload_material(material_id, material)
        try:
            self.executor.submit(self._run, material_id)
        except Exception:
            with self._lock:
                self._pending.discard(material_id)
            raise
        return True

    def recover_pending(self) -> None:
        for material_id in self.store.list_upload_ids():
            try:
                material = self.store.get_material(material_id)
            except Exception:
                continue
            status = material.get("processing", {}).get("status")
            if status in {"queued", "processing"}:
                self.enqueue(material_id)

    @staticmethod
    def _transcription_sentences(transcription: dict) -> list[str]:
        pieces: list[str] = []
        for segment in transcription.get("segments") or []:
            if not isinstance(segment, dict):
                continue
            text = re.sub(r"\s+", " ", str(segment.get("text") or "")).strip()
            if not text:
                continue
            parts = [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]
            for part in parts:
                if re.search(r"[A-Za-z]{2,}", part):
                    pieces.append(part)
        if not pieces:
            text = re.sub(r"\s+", " ", str(transcription.get("text") or "")).strip()
            pieces = [
                part.strip()
                for part in re.split(r"(?<=[.!?])\s+", text)
                if part.strip() and re.search(r"[A-Za-z]{2,}", part)
            ]
        return pieces

    @staticmethod
    def _append_warning(processing: dict, warning: str | None) -> None:
        if warning and warning not in processing.setdefault("warnings", []):
            processing["warnings"].append(warning)

    def _run(self, material_id: str) -> None:
        material = None
        try:
            material = self.store.get_material(material_id)
            processing = material.setdefault("processing", {})
            processing.update(
                {
                    "status": "processing",
                    "version": 2,
                    "started_at": utc_now(),
                    "stages": processing.get("stages") or {},
                    "warnings": processing.get("warnings") or [],
                }
            )
            self.store.update_upload_material(material_id, material)

            has_transcript = material.get("upload_mode") != "audio_only" and any(
                str(sentence.get("text") or "").strip() and not sentence.get("placeholder")
                for sentence in material.get("sentences", [])
            )
            transcription = None
            if not has_transcript:
                try:
                    transcription = self.alignment.transcribe_audio(material_id)
                except Exception as exc:
                    raise PipelineError("自动转录不可用：请安装并配置 faster-whisper，或补充原文后重试") from exc
                transcript_text = re.sub(r"\s+", " ", str(transcription.get("text") or "")).strip()
                pieces = self._transcription_sentences(transcription)
                english_words = re.findall(r"[A-Za-z]{2,}", transcript_text)
                if not transcript_text or not pieces or len(english_words) < 2:
                    processing["stages"]["transcription"] = {
                        "status": "empty",
                        "provider": transcription.get("provider"),
                        "model": transcription.get("model"),
                        "updated_at": utc_now(),
                    }
                    raise PipelineError("未识别到可用英文语音，请补充原文或更换音频")
                try:
                    duration = float(transcription.get("duration") or material.get("duration") or 60)
                except (TypeError, ValueError):
                    duration = 60.0
                if not math.isfinite(duration) or duration <= 0:
                    duration = float(material.get("duration") or 60)
                from .upload_builder import build_sentences

                material["duration"] = round(duration, 3)
                material["transcript"] = transcript_text
                material["sentences"] = build_sentences(pieces, duration)
                material["questions"] = []
                material["subtitle"] = f"我的上传 · {intro_snippet(material['sentences'][0]['text'])}"
                processing["stages"]["transcription"] = {
                    "status": "ready",
                    "provider": transcription.get("provider"),
                    "model": transcription.get("model"),
                    "language": transcription.get("language") or "en",
                    "duration": round(duration, 3),
                    "sentence_count": len(pieces),
                    "word_count": len(transcription.get("words") or []),
                    "text_chars": len(transcript_text),
                    "updated_at": utc_now(),
                }
            else:
                processing["stages"]["transcription"] = {
                    "status": "skipped",
                    "provider": "user",
                    "sentence_count": len(material.get("sentences", [])),
                    "updated_at": utc_now(),
                }

            provider_override = None
            if transcription:
                provider_override = (
                    "openai-whisper-word"
                    if transcription.get("provider") == "openai-whisper-word"
                    else "faster-whisper-word"
                )
                alignment = self.alignment.run(
                    material_id,
                    material,
                    asr_words=transcription.get("words"),
                    provider_override=provider_override,
                )
            else:
                alignment = self.alignment.run(material_id, material)
            material["sentences"] = alignment["sentences"]
            material["words"] = alignment["words"]
            processing["stages"]["alignment"] = alignment["stage"]
            self._append_warning(processing, alignment.get("warning"))

            known_total = 0
            word_total = 0
            for sentence in material.get("sentences", []):
                analyzed, known, total = self.phonetics.analyze_sentence(sentence)
                material["sentences"][sentence.get("index", 0)] = analyzed
                known_total += known
                word_total += total
            coverage = round((known_total / word_total) * 100) if word_total else 0
            processing["stages"]["phonetics"] = {
                "status": "ready",
                "provider": "cmudict+rule",
                "coverage_percent": coverage,
                "known_words": known_total,
                "total_words": word_total,
                "updated_at": utc_now(),
            }

            had_questions = bool(material.get("questions"))
            enrichment = self.enrichment.run(material)
            material["questions"] = enrichment["questions"]
            processing["stages"]["enrichment"] = enrichment["stage"]
            if enrichment.get("generation"):
                processing["stages"]["question_generation"] = enrichment["generation"]
            for warning in enrichment.get("warnings", []):
                self._append_warning(processing, warning)

            from .question_generator import QuestionGenerator

            auditor = QuestionGenerator()
            valid_questions, quality = auditor.quality_check(
                material.get("questions", []),
                material.get("sentences", []),
                min_count=0 if had_questions else 3,
            )
            quality["source"] = "manual" if had_questions else "auto"
            quality["updated_at"] = utc_now()
            processing["stages"]["quality_check"] = quality
            if had_questions:
                if valid_questions:
                    material["questions"] = valid_questions
                if quality.get("rejected_count"):
                    self._append_warning(
                        processing,
                        f"题目质检剔除 {quality['rejected_count']} 道未通过证据校验的题目",
                    )
            else:
                material["questions"] = valid_questions
                if not quality.get("passed"):
                    raise PipelineError("自动出题质检未通过：有效题目不足 3 道，请补充原文或更换音频")

            processing["status"] = "ready"
            processing["completed_at"] = utc_now()
            material["processing"] = processing
            self.store.update_upload_material(material_id, material)
        except Exception as exc:
            if isinstance(exc, PipelineError):
                LOGGER.warning("Material pipeline rejected for %s: %s", material_id, exc)
            else:
                LOGGER.exception("Material pipeline failed for %s", material_id)
            try:
                if material is None:
                    material = self.store.get_material(material_id)
                processing = material.setdefault("processing", {})
                processing["status"] = "failed"
                processing["error"] = (
                    str(exc).strip()
                    if isinstance(exc, PipelineError)
                    else f"处理失败：{type(exc).__name__}"
                )
                processing["completed_at"] = utc_now()
                material["processing"] = processing
                self.store.update_upload_material(material_id, material)
            except Exception:
                LOGGER.exception("Could not persist failed pipeline state for %s", material_id)
        finally:
            with self._lock:
                self._pending.discard(material_id)
                rerun = material_id in self._rerun_requested
                self._rerun_requested.discard(material_id)
            if rerun:
                try:
                    self.enqueue(material_id, force=True)
                except Exception:
                    LOGGER.exception("Could not enqueue deferred rerun for %s", material_id)
