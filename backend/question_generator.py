from __future__ import annotations

import json
import os
import re
import urllib.request
from pathlib import Path
from typing import Any

from .ai_pipeline import EnrichmentService, allow_external_ai
from .learning_agent import LearningService
from .trap_taxonomy import CANONICAL_TRAPS, normalize_traps, unknown_traps


class QuestionGenerator:
    """Generate evidence-grounded listening questions from transcript sentences."""

    def __init__(self) -> None:
        self.last_provider = "rules"
        self.last_metrics: dict = {}
        self._few_shot_examples: list[dict] | None = None

    def generate(self, sentences: list[dict], count: int = 4) -> list[dict]:
        count = max(3, min(5, int(count or 4)))
        compact = [
            {"index": int(item.get("index", position)), "text": str(item.get("text", "")).strip()}
            for position, item in enumerate(sentences)
            if str(item.get("text", "")).strip()
        ]
        if not compact:
            self.last_provider = "none"
            self.last_metrics = {"mode": "none", "requested": count, "raw_count": 0, "validated_count": 0, "rejected_count": 0, "final_count": 0}
            return []

        target_indices = self._select_targets(compact, count)
        compact_context = self._compact_context(compact, target_indices)
        llm_metrics: dict | None = None
        if allow_external_ai():
            provider = EnrichmentService._active_llm_provider()
            if provider != "none":
                try:
                    generated = self._generate_with_llm(compact_context, count, target_indices)
                    self.last_provider = provider
                    validated = self._validate_many(generated, sentences, allowed_evidence=target_indices)[:count]
                    llm_metrics = {
                        "mode": "llm",
                        "provider": provider,
                        "requested": count,
                        "raw_count": len(generated),
                        "validated_count": len(validated),
                        "rejected_count": max(0, len(generated) - len(validated)),
                        "final_count": len(validated),
                        "fallback_used": not bool(validated),
                        "target_indices": target_indices,
                        "context_sentence_count": len(compact_context),
                        "few_shot_count": len(self._load_few_shot_examples()),
                        "prompt_chars": getattr(self, "last_prompt_chars", 0),
                    }
                    if validated:
                        self.last_metrics = llm_metrics
                        return validated
                except Exception:
                    pass

        self.last_provider = "rules"
        fallback = self._rule_generate(sentences, count)
        if llm_metrics is None:
            llm_metrics = {
                "mode": "rules",
                "provider": "rules",
                "requested": count,
                "raw_count": len(fallback),
                "validated_count": len(fallback),
                "rejected_count": 0,
                "target_indices": target_indices,
                "context_sentence_count": len(compact_context),
                "few_shot_count": len(self._load_few_shot_examples()),
            }
        llm_metrics["final_count"] = len(fallback)
        llm_metrics["fallback_used"] = True
        self.last_metrics = llm_metrics
        return fallback

    @staticmethod
    def _select_targets(sentences: list[dict], count: int) -> list[int]:
        total = len(sentences)
        if total <= 0:
            return []
        if count >= total:
            return [int(item["index"]) for item in sentences]
        if count == 1:
            return [int(sentences[total // 2]["index"])]
        positions = sorted({round(i * (total - 1) / (count - 1)) for i in range(count)})
        return [int(sentences[position]["index"]) for position in positions]

    @staticmethod
    def _compact_context(sentences: list[dict], target_indices: list[int]) -> list[dict]:
        target_set = set(target_indices)
        target_positions = {position for position, item in enumerate(sentences) if int(item["index"]) in target_set}
        window_positions = set()
        for position in target_positions:
            window_positions.update({position - 1, position, position + 1})
        window_positions = {position for position in window_positions if 0 <= position < len(sentences)}
        return [
            {
                "index": int(sentences[position]["index"]),
                "text": sentences[position]["text"],
                "target": position in target_positions,
            }
            for position in sorted(window_positions)
        ]

    @classmethod
    def _build_json_schema(cls, count: int, target_indices: list[int]) -> dict:
        return {
            "type": "object",
            "required": ["questions"],
            "properties": {
                "questions": {
                    "type": "array",
                    "minItems": count,
                    "maxItems": count,
                    "items": {
                        "type": "object",
                        "required": ["stem", "options", "answer", "evidence", "type", "explanation", "replacements", "signals", "traps"],
                        "properties": {
                            "stem": {"type": "string", "minLength": 8, "maxLength": 400},
                            "options": {"type": "array", "minItems": 4, "maxItems": 4, "items": {"type": "string", "minLength": 1}},
                            "answer": {"type": "integer", "minimum": 0, "maximum": 3},
                            "evidence": {"type": "integer", "enum": target_indices},
                            "type": {"type": "string"},
                            "explanation": {"type": "string", "minLength": 1},
                            "replacements": {"type": "array", "items": {"type": "object", "required": ["from", "to", "kind"]}},
                            "signals": {"type": "array", "items": {"type": "string"}},
                            "traps": {"type": "array", "items": {"type": "string", "enum": CANONICAL_TRAPS}},
                        },
                    },
                }
            },
        }

    def _load_few_shot_examples(self, limit: int = 3) -> list[dict]:
        if self._few_shot_examples is not None:
            return self._few_shot_examples[:limit]
        examples: list[dict] = []
        library_dir = Path(__file__).resolve().parent.parent / "data" / "library"
        for path in sorted(library_dir.glob("*.json")):
            if len(examples) >= limit:
                break
            try:
                material = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if material.get("source_type") == "real":
                continue
            curated = next(
                (
                    question for question in material.get("questions", [])
                    if question.get("enrichment_provider") == "curated"
                    and question.get("explanation")
                    and len(question.get("options", [])) == 4
                ),
                None,
            )
            if not curated:
                continue
            sentences = material.get("sentences", [])
            evidence_index = int(curated.get("evidence", 0))
            context_positions = [position for position in (evidence_index - 1, evidence_index, evidence_index + 1) if 0 <= position < len(sentences)]
            compact = [
                {"index": int(sentences[position].get("index", position)), "text": sentences[position].get("text", "")}
                for position in context_positions
            ]
            examples.append(
                {
                    "sentences": compact,
                    "output": {
                        "questions": [
                            {
                                "stem": curated.get("stem"),
                                "options": curated.get("options"),
                                "answer": curated.get("answer"),
                                "evidence": evidence_index,
                                "type": curated.get("type") or curated.get("question_type") or "细节理解",
                                "explanation": curated.get("explanation"),
                                "replacements": curated.get("replacements", []),
                                "signals": curated.get("signals", []),
                                "traps": normalize_traps(curated.get("traps", [])),
                            }
                        ]
                    },
                }
            )
        self._few_shot_examples = examples
        return examples[:limit]

    def _generate_with_llm(self, compact_context: list[dict], count: int, target_indices: list[int]) -> list[dict]:
        provider = EnrichmentService._active_llm_provider()
        if provider == "deepseek":
            api_key = os.environ.get("DEEPSEEK_API_KEY", "")
            base_url = os.environ.get("TINGDIAN_LLM_BASE_URL", "https://api.deepseek.com")
            model = os.environ.get("TINGDIAN_LLM_MODEL") or "deepseek-chat"
        elif provider == "openai":
            api_key = os.environ.get("OPENAI_API_KEY", "")
            base_url = (
                os.environ.get("TINGDIAN_OPENAI_BASE_URL")
                or os.environ.get("OPENAI_BASE_URL")
                or "https://api.openai.com/v1"
            )
            model = os.environ.get("TINGDIAN_LLM_MODEL") or "gpt-4.1-mini"
        else:
            raise RuntimeError("未配置可用 LLM provider")

        schema = self._build_json_schema(count, target_indices)
        examples = self._load_few_shot_examples()
        system_prompt = (
            "你是大学英语四六级听力命题人。只依据用户提供的句子出题，不得编造原文没有的信息。"
            "输入句子中 target=true 是本题目标句，相邻句子仅提供上下文；每道题的 evidence 必须取自 target=true 的句子 index。"
            f"必须生成恰好 {count} 道四项单选题，严格遵守以下 JSON Schema："
            + json.dumps(schema, ensure_ascii=False)
            + "\n以下是 2-3 个高质量示例，输出风格和证据约束必须保持一致："
            + json.dumps({"examples": examples}, ensure_ascii=False)
            + "\nanswer 必须是 0-3 的整数；options 必须恰好 4 个非空字符串；"
            + f"traps 只能从这 6 种标签里选择：{ '、'.join(CANONICAL_TRAPS) }；"
            + "explanation、replacements、signals 中引用的英文必须来自 evidence 句。"
            + "只返回符合 schema 的 JSON 对象，不要输出 Markdown 或额外解释。"
        )
        user_prompt = json.dumps({"sentences": compact_context}, ensure_ascii=False)
        self.last_prompt_chars = len(system_prompt) + len(user_prompt)
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.15,
            "max_tokens": 3000,
        }
        request = urllib.request.Request(
            f"{base_url.rstrip('/')}/chat/completions",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))
        content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
        parsed = json.loads(content)
        questions = parsed.get("questions")
        return questions if isinstance(questions, list) else []

    @staticmethod
    def _grounded(phrase: str, evidence_words: set[str], minimum_ratio: float = 0.6) -> bool:
        words = LearningService._content_words(phrase)
        if not words:
            return True
        overlap = len(words & evidence_words)
        return overlap / len(words) >= minimum_ratio

    @staticmethod
    def _english_fragments(text: str) -> list[str]:
        fragments = []
        for fragment in re.findall(r"[A-Za-z][A-Za-z0-9'’ -]{2,}", text or ""):
            cleaned = fragment.strip()
            if cleaned and not re.fullmatch(r"[Ss]\d+", cleaned):
                fragments.append(cleaned)
        return fragments

    def _validate_question(
        self,
        raw: Any,
        sentences: list[dict],
        position: int,
        allowed_evidence: list[int] | None = None,
    ) -> dict | None:
        if not isinstance(raw, dict):
            return None
        stem = re.sub(r"\s+", " ", str(raw.get("stem") or "")).strip()
        options = raw.get("options")
        if len(stem) < 8 or len(stem) > 400 or not isinstance(options, list) or len(options) != 4:
            return None
        options = [re.sub(r"\s+", " ", str(option or "")).strip() for option in options]
        if any(not option for option in options):
            return None

        answer = raw.get("answer")
        evidence = raw.get("evidence")
        if isinstance(answer, bool) or not isinstance(answer, int) or answer < 0 or answer > 3:
            return None
        if isinstance(evidence, bool) or not isinstance(evidence, int):
            return None
        if allowed_evidence is not None and evidence not in set(allowed_evidence):
            return None
        sentence = next((item for item in sentences if int(item.get("index", -1)) == evidence), None)
        if not sentence:
            return None
        evidence_text = str(sentence.get("text", ""))
        evidence_words = LearningService._content_words(evidence_text)
        if not evidence_words:
            return None

        explanation = re.sub(r"\s+", " ", str(raw.get("explanation") or "")).strip()[:600]
        if not explanation:
            return None
        for fragment in self._english_fragments(explanation):
            if not self._grounded(fragment, evidence_words, minimum_ratio=0.5):
                return None

        correct_words = LearningService._content_words(options[answer])
        raw_replacements = raw.get("replacements") if isinstance(raw.get("replacements"), list) else []
        replacements = []
        for item in raw_replacements[:5]:
            if not isinstance(item, dict):
                return None
            source = re.sub(r"\s+", " ", str(item.get("from") or "")).strip()[:180]
            target = re.sub(r"\s+", " ", str(item.get("to") or "")).strip()[:220]
            if not source or not target:
                return None
            if not self._grounded(target, evidence_words, minimum_ratio=0.75):
                return None
            source_words = LearningService._content_words(source)
            if source_words and not (source_words & correct_words) and not self._grounded(source, evidence_words, minimum_ratio=0.5):
                return None
            replacements.append(
                {
                    "from": source,
                    "to": target,
                    "kind": re.sub(r"\s+", " ", str(item.get("kind") or "同义替换")).strip()[:40],
                }
            )

        signals = []
        for signal in raw.get("signals", []) if isinstance(raw.get("signals"), list) else []:
            phrase = re.sub(r"\s+", " ", str(signal or "")).strip()[:60]
            if phrase and self._grounded(phrase, evidence_words, minimum_ratio=0.5):
                signals.append(phrase)

        raw_traps = raw.get("traps", []) if isinstance(raw.get("traps"), list) else []
        if unknown_traps(raw_traps):
            return None
        traps = normalize_traps(raw_traps)

        analyses = raw.get("option_analysis")
        if isinstance(analyses, list) and len(analyses) == 4:
            option_analysis = [re.sub(r"\s+", " ", str(item or "")).strip()[:220] for item in analyses]
        else:
            option_analysis = [
                "正确：依据句对该选项提供了直接支持。" if index == answer else "依据句没有支持该选项。"
                for index in range(4)
            ]

        return {
            "id": f"generated-q{position + 1}",
            "number": position + 1,
            "type": re.sub(r"\s+", " ", str(raw.get("type") or "细节理解")).strip()[:60],
            "question_type": re.sub(r"\s+", " ", str(raw.get("type") or "细节理解")).strip()[:60],
            "stem": stem,
            "options": options,
            "answer": answer,
            "evidence": evidence,
            "points": 7.1,
            "explanation": explanation,
            "replacements": replacements,
            "signals": list(dict.fromkeys(signals))[:6],
            "traps": list(dict.fromkeys(traps))[:6],
            "option_analysis": option_analysis,
            "enrichment_provider": self.last_provider,
            "generation_provider": "llm" if self.last_provider in {"deepseek", "openai"} else "rules",
        }

    def _validate_many(
        self,
        raw_questions: list[Any],
        sentences: list[dict],
        allowed_evidence: list[int] | None = None,
    ) -> list[dict]:
        validated: list[dict] = []
        seen: set[tuple[str, int]] = set()
        for raw in raw_questions:
            candidate = self._validate_question(
                raw,
                sentences,
                len(validated),
                allowed_evidence=allowed_evidence,
            )
            if not candidate:
                continue
            signature = (candidate["stem"].lower(), candidate["evidence"])
            if signature in seen:
                continue
            seen.add(signature)
            candidate["id"] = f"generated-q{len(validated) + 1}"
            candidate["number"] = len(validated) + 1
            validated.append(candidate)
        return validated

    def quality_check(
        self,
        questions: list[Any],
        sentences: list[dict],
        *,
        min_count: int = 0,
    ) -> tuple[list[dict], dict]:
        """Audit final questions without mutating them; return accepted questions and a QA stage payload."""
        checked = list(questions or [])
        valid: list[dict] = []
        issues: list[dict] = []
        seen_stems: set[str] = set()
        for index, question in enumerate(checked, start=1):
            if not isinstance(question, dict):
                issues.append({"question": index, "reason": "题目不是对象"})
                continue
            evidence = question.get("evidence")
            allowed = None
            if isinstance(evidence, int) and not isinstance(evidence, bool):
                allowed = [evidence]
            auditor = QuestionGenerator()
            auditor.last_provider = str(
                question.get("enrichment_provider") or question.get("generation_provider") or "rules"
            )
            candidate = auditor._validate_question(
                question,
                sentences,
                len(valid),
                allowed_evidence=allowed,
            )
            if not candidate:
                issues.append({"question": index, "reason": "题干/选项/答案/依据句/解析校验未通过"})
                continue
            signature = candidate["stem"].strip().lower()
            if signature in seen_stems:
                issues.append({"question": index, "reason": "题干重复"})
                continue
            seen_stems.add(signature)
            valid.append(question)

        required = max(0, int(min_count or 0))
        if checked:
            passed = len(valid) >= required and len(valid) > 0
        else:
            passed = required == 0
        report = {
            "status": "passed" if passed else "failed",
            "passed": passed,
            "checked": len(checked),
            "valid_count": len(valid),
            "rejected_count": max(0, len(checked) - len(valid)),
            "min_required": required,
            "issues": issues[:8],
        }
        return valid, report

    @staticmethod
    def _phrase_candidates(sentence_text: str, limit: int = 4) -> list[str]:
        stop = {
            "a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "can", "could", "did", "do", "does",
            "for", "from", "had", "has", "have", "he", "her", "him", "his", "i", "in", "into", "is", "it", "its",
            "me", "my", "of", "on", "or", "our", "she", "so", "that", "the", "their", "them", "there", "they",
            "this", "to", "was", "we", "were", "what", "when", "where", "which", "who", "why", "will", "with", "would", "you", "your",
        }
        tokens = re.findall(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?", sentence_text or "")
        runs: list[list[str]] = []
        current: list[str] = []
        for token in tokens:
            if token.lower() in stop:
                if current:
                    runs.append(current)
                    current = []
            else:
                current.append(token)
        if current:
            runs.append(current)

        candidates: list[str] = []
        ranked = sorted(runs, key=lambda run: (min(3, len(run)), sum(len(item) for item in run)), reverse=True)
        for run in ranked:
            for width in range(min(3, len(run)), 0, -1):
                for start in range(0, len(run) - width + 1):
                    phrase = " ".join(run[start:start + width])
                    if phrase and phrase.lower() not in {item.lower() for item in candidates}:
                        candidates.append(phrase)
                    if len(candidates) >= limit:
                        return candidates
        return candidates

    def _rule_generate(self, sentences: list[dict], count: int) -> list[dict]:
        available = [item for item in sentences if str(item.get("text", "")).strip()]
        if not available:
            return []
        target = max(3, min(count, len(available) * 2))
        questions = []
        for position in range(target):
            evidence_index = position % len(available)
            sentence = available[evidence_index]
            evidence_text = re.sub(r"\s+", " ", str(sentence.get("text", ""))).strip()
            own_phrases = self._phrase_candidates(evidence_text, limit=5)
            if own_phrases:
                correct = own_phrases[(position // len(available)) % len(own_phrases)]
            else:
                correct = evidence_text[:160]
            stem_text = re.sub(re.escape(correct), "______", evidence_text, count=1, flags=re.IGNORECASE) if correct in evidence_text else evidence_text.replace(correct, "______")
            if "______" not in stem_text:
                stem_text = f"{evidence_text[:180]} ______"
            stem = f"Which phrase best completes this statement from the listening material? {stem_text}"

            distractors = []
            for offset in range(1, len(available)):
                candidate_sentence = available[(evidence_index + offset) % len(available)]
                for phrase in self._phrase_candidates(str(candidate_sentence.get("text", "")), limit=4):
                    if phrase.lower() != correct.lower() and phrase.lower() not in {item.lower() for item in distractors}:
                        distractors.append(phrase)
                    if len(distractors) == 3:
                        break
                if len(distractors) == 3:
                    break
            if len(distractors) < 3:
                for phrase in own_phrases:
                    if phrase.lower() != correct.lower() and phrase.lower() not in {item.lower() for item in distractors}:
                        distractors.append(phrase)
                    if len(distractors) == 3:
                        break
            generic = [
                "a different place",
                "another time period",
                "an unrelated activity",
            ]
            for fallback in generic:
                if len(distractors) == 3:
                    break
                distractors.append(fallback)
            answer_position = position % 4
            options = distractors[:3]
            options.insert(answer_position, correct)
            questions.append(
                {
                    "id": f"generated-q{position + 1}",
                    "number": position + 1,
                    "type": "细节填空",
                    "question_type": "细节填空",
                    "stem": stem,
                    "options": options,
                    "answer": answer_position,
                    "evidence": int(sentence.get("index", evidence_index)),
                    "points": 7.1,
                    "explanation": f"依据句 S{int(sentence.get('index', evidence_index)) + 1:02d} 中的原短语是“{correct}”，其他选项来自其他句子或无关内容。",
                    "replacements": [{"from": correct, "to": correct, "kind": "原短语填空"}],
                    "signals": [],
                    "traps": ["原词陷阱"],
                    "option_analysis": [
                        "正确：补全后与依据句原短语一致。" if index == answer_position else "来自其他句子或无关内容，不能补全本句。"
                        for index in range(4)
                    ],
                    "enrichment_provider": "",
                    "generation_provider": "rules",
                }
            )
        return questions
