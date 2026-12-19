"""English language engine with deterministic text diagnostics and optional NLP adapters."""
from __future__ import annotations
import re
from src.engines.demand_driven_subject_engine import CapabilitySpec
from src.engines.source_grounded_subject_engine import SourceGroundedSubjectEngine

def _text_profile(p):
    text = p.get("text")
    if not isinstance(text, str) or not text.strip() or len(text) > 20000:
        return {"ok": False, "error": "text_required_or_too_long"}
    words = re.findall(r"[A-Za-z]+(?:['’-][A-Za-z]+)*", text)
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
    syllable_estimate = None
    try:
        import spacy
        # Use an installed model only; never download one implicitly.
        model_name = p.get("spacy_model")
        # Only canonical installed model package names are accepted. Never let
        # request data select an arbitrary filesystem path or custom model code.
        allowed_models = {"en_core_web_sm", "en_core_web_md", "en_core_web_lg", "en_core_web_trf"}
        if isinstance(model_name, str) and model_name in allowed_models:
            nlp = spacy.load(model_name)
            doc = nlp(text)
            return {"ok": True, "word_count": len(words), "sentence_count": len(sentences),
                    "token_count": len(doc), "entities": [{"text": e.text, "label": e.label_} for e in doc.ents],
                    "nlp_model": model_name}
    except (ImportError, OSError, ValueError):
        pass
    return {"ok": True, "word_count": len(words), "sentence_count": len(sentences),
            "average_words_per_sentence": round(len(words) / len(sentences), 2) if sentences else 0,
            "unique_word_count": len({w.casefold() for w in words}),
            "syllable_estimate": syllable_estimate, "method": "standard-library lexical profile"}

def _reading_level_estimate(p):
    text = p.get("text")
    if not isinstance(text, str) or not text.strip() or len(text) > 20000:
        return {"ok": False, "error": "text_required_or_too_long"}
    words = re.findall(r"[A-Za-z]+(?:['’-][A-Za-z]+)*", text)
    sentences = [s for s in re.split(r"(?<=[.!?])\\s+", text.strip()) if s]
    if not words or not sentences:
        return {"ok": False, "error": "english_prose_required"}
    def syllables(word):
        value = re.sub(r"[^a-z]", "", word.casefold())
        if not value:
            return 0
        groups = len(re.findall(r"[aeiouy]+", value))
        if value.endswith("e") and groups > 1 and not value.endswith(("le", "ye")):
            groups -= 1
        if value.endswith("le") and len(value) > 2 and value[-3] not in "aeiouy":
            groups += 1
        return max(1, groups)
    count = len(words)
    sentence_count = len(sentences)
    syllable_count = sum(syllables(word) for word in words)
    words_per_sentence = count / sentence_count
    syllables_per_word = syllable_count / count
    score = 206.835 - 1.015 * words_per_sentence - 84.6 * syllables_per_word
    bands = ((90, "very_easy"), (80, "easy"), (70, "fairly_easy"),
             (60, "standard"), (50, "fairly_difficult"), (30, "difficult"))
    band = next((name for threshold, name in bands if score >= threshold), "very_difficult")
    return {
        "ok": True, "word_count": count, "sentence_count": sentence_count,
        "estimated_syllable_count": syllable_count,
        "words_per_sentence": round(words_per_sentence, 3),
        "syllables_per_word": round(syllables_per_word, 3),
        "flesch_reading_ease": round(score, 2), "reading_ease_band": band,
        "method": "Flesch Reading Ease with heuristic English syllable counting",
        "limitation": "Approximate screening metric, not a grade-level diagnosis; unsuitable for non-English text, lists, poetry and technical notation.",
    }


class EnglishEngine(SourceGroundedSubjectEngine):
    def __init__(self):
        super().__init__("english", "English", version="1.0.0")
        self.declare_capability(CapabilitySpec(
            "reading_level_estimate",
            "Estimate English prose reading ease with a transparent Flesch heuristic; not a grade diagnosis",
            lambda: _reading_level_estimate, ("text",), version="1.0.0"))
        self.declare_capability(CapabilitySpec(
            "text_profile", "Analyze supplied English text length and lexical structure; optional spaCy model",
            lambda: _text_profile, ("text",), version="1.0.0"))

def create_engine():
    return EnglishEngine()
