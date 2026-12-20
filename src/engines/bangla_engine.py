"""Bangla language engine with script-aware text diagnostics."""
from __future__ import annotations
import re
import unicodedata
from functools import lru_cache
from src.engines.demand_driven_subject_engine import CapabilitySpec
from src.engines.source_grounded_subject_engine import SourceGroundedSubjectEngine

_BN = re.compile(r"[\u0980-\u09FF]+")
def _text_profile(p):
    text = p.get("text")
    if not isinstance(text, str) or not text.strip() or len(text) > 20000:
        return {"ok": False, "error": "text_required_or_too_long"}
    words = re.findall(r"[\u0980-\u09FF]+", text)
    sentences = [s for s in re.split(r"[।!?]+", text) if s.strip()]
    return {"ok": True, "bangla_word_count": len(words),
            "sentence_count": len(sentences),
            "unique_word_count": len(set(words)),
            "bangla_character_count": len(_BN.findall(text)) and sum(len(x) for x in _BN.findall(text)) or 0,
            "method": "Unicode Bengali-block tokenization; morphology is not inferred"}

def _text_normalization_profile(p):
    text = p.get("text")
    if not isinstance(text, str) or not text.strip() or len(text) > 20000:
        return {"ok": False, "error": "text_required_or_too_long"}
    normalized = unicodedata.normalize("NFC", text)
    normalized = re.sub(r"[ \t\r\f\v]+", " ", normalized)
    normalized = re.sub(r" *\n *", "\n", normalized).strip()
    tokens = _BN.findall(normalized)
    punctuation = sum(unicodedata.category(ch).startswith("P") for ch in normalized)
    controls = sum(unicodedata.category(ch) == "Cc" for ch in normalized)
    return {
        "ok": True, "normalized_text": normalized, "changed": normalized != text,
        "bangla_token_count": len(tokens), "unique_bangla_token_count": len(set(tokens)),
        "punctuation_count": punctuation, "control_character_count": controls,
        "normalization": "Unicode NFC and whitespace only; spelling and morphology are not corrected",
    }


@lru_cache(maxsize=2)
def _epitran_engine(code: str):
    import epitran
    return epitran.Epitran(code)


def _word_pronunciation(p):
    raw_words = p.get("words")
    if raw_words is None and isinstance(p.get("word"), str):
        raw_words = [p["word"]]
    if not isinstance(raw_words, list) or not 1 <= len(raw_words) <= 12:
        return {"ok": False, "error": "one_to_twelve_bangla_words_required"}
    dialect = p.get("dialect", "ben-Beng-east")
    allowed_dialects = {
        "ben-Beng-east": "Eastern Bengali (Bangladesh-oriented)",
        "ben-Beng": "Bengali (general)",
        "ben-Beng-red": "Bengali (reduced transcription)",
    }
    if not isinstance(dialect, str) or dialect not in allowed_dialects:
        return {"ok": False, "error": "unsupported_bangla_pronunciation_dialect"}
    words = []
    for raw_word in raw_words:
        if not isinstance(raw_word, str):
            return {"ok": False, "error": "each_entry_must_be_one_bangla_word"}
        word = unicodedata.normalize("NFC", raw_word.strip())
        if len(word) > 64 or not re.fullmatch(r"[\u0980-\u09FF]+", word):
            return {"ok": False, "error": "each_entry_must_be_one_bangla_word"}
        try:
            ipa = _epitran_engine(dialect).transliterate(word).strip()
        except ImportError:
            return {"ok": False, "error": "epitran_dependency_unavailable",
                    "required_package": "epitran"}
        except (OSError, ValueError, KeyError):
            return {"ok": False, "error": "epitran_transcription_failed", "word": word}
        if not ipa:
            return {"ok": False, "error": "no_ipa_transcription_returned", "word": word}
        words.append({"word": word, "ipa": f"/{ipa}/"})
    return {
        "ok": True, "language": "Bangla",
        "dialect": allowed_dialects[dialect], "dialect_code": dialect,
        "transcriber": "Epitran", "words": words,
        "method": "orthography-to-IPA transcription using the selected Bengali script mapping",
        "limitation": "Rule-based IPA transcription; regional, lexical and connected-speech variation may differ. Not an audio-verified pronunciation.",
    }


class BanglaEngine(SourceGroundedSubjectEngine):
    def __init__(self):
        super().__init__("bangla", "Bangla", version="1.0.0")
        self.declare_capability(CapabilitySpec(
            "text_normalization_profile",
            "Normalize Bangla Unicode text and report script-aware diagnostics without correcting spelling",
            lambda: _text_normalization_profile, ("text",), version="1.0.0"))
        self.declare_capability(CapabilitySpec(
            "text_profile", "Analyze supplied Bangla-script text without inventing linguistic labels",
            lambda: _text_profile, ("text",), version="1.0.0"))
        self.declare_capability(CapabilitySpec(
            "word_pronunciation",
            "Transcribe one or more Bangla words into IPA with an explicit Bengali dialect mapping",
            lambda: _word_pronunciation, ("words",), version="1.0.0"))

def create_engine():
    return BanglaEngine()
