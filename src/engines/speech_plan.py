"""Provider-neutral speech-plan contract with lossless source-span mapping.

Language detection here is conservative metadata only. It does not select or switch
TTS providers; provider routing requires a separately validated benchmark.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata
from typing import Iterable


PLAN_VERSION = 1
_ALLOWED_INTENTS = {
    "explain", "define", "derive", "example", "ask", "recap",
    "warn", "transition", "unknown",
}
_ALLOWED_PACE = {"slow", "measured", "normal", "brisk"}


@dataclass(frozen=True)
class LanguageSpan:
    start: int
    end: int
    language: str
    confidence: str
    text: str


@dataclass(frozen=True)
class PronunciationOverride:
    start: int
    end: int
    spoken_text: str
    reason: str


@dataclass(frozen=True)
class SpeechPlan:
    version: int
    visible_text: str
    spoken_text: str
    language_spans: tuple[LanguageSpan, ...]
    source_map: tuple[tuple[int, int], ...]
    teaching_intent: str
    pace: str


def _script_language(token: str) -> tuple[str, str]:
    has_bengali = False
    has_latin = False
    for character in token:
        category = unicodedata.category(character)
        if category[0] not in {"L", "M"}:
            continue
        name = unicodedata.name(character, "")
        if "BENGALI" in name:
            has_bengali = True
        elif "LATIN" in name:
            has_latin = True
    if has_bengali and has_latin:
        return "und", "mixed-script"
    if has_bengali:
        return "bn-BD", "script"
    if has_latin:
        return "en", "script"
    return "und", "unknown"


def detect_language_spans(text: str, default_language: str = "bn-BD") -> tuple[LanguageSpan, ...]:
    """Conservatively label Bengali/Latin token runs while preserving source offsets.

    Numerals and punctuation inherit the nearest preceding detected language where
    possible. Mixed-script tokens remain undetermined instead of being guessed.
    """
    source = str(text or "")
    tokens = list(re.finditer(r"\S+", source, flags=re.UNICODE))
    classified = []
    previous = default_language if default_language in {"bn-BD", "en"} else "und"
    for token in tokens:
        language, confidence = _script_language(token.group())
        if language == "und" and confidence == "unknown":
            language = previous
            confidence = "context"
        elif language in {"bn-BD", "en"}:
            previous = language
        classified.append((token.start(), token.end(), language, confidence))

    spans: list[LanguageSpan] = []
    for start, end, language, confidence in classified:
        if spans and spans[-1].language == language and spans[-1].confidence == confidence:
            prior = spans[-1]
            spans[-1] = LanguageSpan(
                prior.start, end, language, confidence, source[prior.start:end]
            )
        else:
            spans.append(LanguageSpan(start, end, language, confidence, source[start:end]))
    return tuple(spans)


def _validate_overrides(
    visible_text: str, overrides: Iterable[PronunciationOverride | dict]
) -> tuple[PronunciationOverride, ...]:
    normalized = []
    for item in overrides:
        if isinstance(item, dict):
            item = PronunciationOverride(
                start=item.get("start"), end=item.get("end"),
                spoken_text=item.get("spoken_text"), reason=item.get("reason", "explicit"),
            )
        if not isinstance(item, PronunciationOverride):
            raise TypeError("pronunciation_override_must_be_a_mapping_or_dataclass")
        if (isinstance(item.start, bool) or not isinstance(item.start, int)
                or isinstance(item.end, bool) or not isinstance(item.end, int)
                or item.start < 0 or item.end <= item.start or item.end > len(visible_text)):
            raise ValueError("pronunciation_override_source_span_invalid")
        if not isinstance(item.spoken_text, str) or not item.spoken_text.strip():
            raise ValueError("pronunciation_override_spoken_text_empty")
        if not isinstance(item.reason, str) or not item.reason.strip():
            raise ValueError("pronunciation_override_reason_required")
        normalized.append(item)
    normalized.sort(key=lambda item: (item.start, item.end))
    for left, right in zip(normalized, normalized[1:]):
        if right.start < left.end:
            raise ValueError("pronunciation_override_spans_overlap")
    return tuple(normalized)


def build_speech_plan(
    visible_text: str,
    *,
    spoken_text: str | None = None,
    source_map: Iterable[tuple[int, int]] | None = None,
    default_language: str = "bn-BD",
    pronunciation_overrides: Iterable[PronunciationOverride | dict] = (),
    teaching_intent: str = "unknown",
    pace: str = "measured",
) -> SpeechPlan:
    """Create a validated immutable plan; transformations must retain source mapping."""
    visible = str(visible_text or "")
    spoken = visible if spoken_text is None else str(spoken_text)
    if teaching_intent not in _ALLOWED_INTENTS:
        raise ValueError("speech_plan_teaching_intent_invalid")
    if pace not in _ALLOWED_PACE:
        raise ValueError("speech_plan_pace_invalid")

    overrides = _validate_overrides(visible, pronunciation_overrides)
    if source_map is None:
        if spoken != visible:
            if overrides:
                # Construct a lossless map by applying non-overlapping overrides.
                pieces: list[str] = []
                mapping: list[tuple[int, int]] = []
                cursor = 0
                for override in overrides:
                    unchanged = visible[cursor:override.start]
                    pieces.append(unchanged)
                    mapping.extend((index, index + 1) for index in range(cursor, override.start))
                    pieces.append(override.spoken_text)
                    mapping.extend([(override.start, override.end)] * len(override.spoken_text))
                    cursor = override.end
                pieces.append(visible[cursor:])
                mapping.extend((index, index + 1) for index in range(cursor, len(visible)))
                derived_spoken = "".join(pieces)
                if derived_spoken != spoken:
                    raise ValueError("speech_plan_spoken_text_does_not_match_overrides")
                source_mapping = tuple(mapping)
            else:
                raise ValueError("speech_plan_transformation_requires_source_map")
        else:
            source_mapping = tuple((index, index + 1) for index in range(len(spoken)))
    else:
        source_mapping = tuple(source_map)
        if len(source_mapping) != len(spoken):
            raise ValueError("speech_plan_source_map_length_mismatch")
        for start, end in source_mapping:
            if (isinstance(start, bool) or not isinstance(start, int)
                    or isinstance(end, bool) or not isinstance(end, int)
                    or start < 0 or end <= start or end > len(visible)):
                raise ValueError("speech_plan_source_map_span_invalid")

    return SpeechPlan(
        version=PLAN_VERSION,
        visible_text=visible,
        spoken_text=spoken,
        language_spans=detect_language_spans(visible, default_language),
        source_map=source_mapping,
        teaching_intent=teaching_intent,
        pace=pace,
    )
