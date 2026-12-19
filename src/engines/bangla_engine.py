"""Bangla language engine with script-aware text diagnostics."""
from __future__ import annotations
import re
import unicodedata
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
    normalized = re.sub(r"[ \\t\\r\\f\\v]+", " ", normalized)
    normalized = re.sub(r" *\\n *", "\\n", normalized).strip()
    tokens = _BN.findall(normalized)
    punctuation = sum(unicodedata.category(ch).startswith("P") for ch in normalized)
    controls = sum(unicodedata.category(ch) == "Cc" for ch in normalized)
    return {
        "ok": True, "normalized_text": normalized, "changed": normalized != text,
        "bangla_token_count": len(tokens), "unique_bangla_token_count": len(set(tokens)),
        "punctuation_count": punctuation, "control_character_count": controls,
        "normalization": "Unicode NFC and whitespace only; spelling and morphology are not corrected",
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

def create_engine():
    return BanglaEngine()
