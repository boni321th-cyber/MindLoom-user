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
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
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


_ARPABET_TO_IPA = {
    "AA": "ɑ", "AE": "æ", "AH": "ʌ", "AO": "ɔ", "AW": "aʊ", "AY": "aɪ",
    "B": "b", "CH": "tʃ", "D": "d", "DH": "ð", "EH": "ɛ", "ER": "ɝ",
    "EY": "eɪ", "F": "f", "G": "ɡ", "HH": "h", "IH": "ɪ", "IY": "i",
    "JH": "dʒ", "K": "k", "L": "l", "M": "m", "N": "n", "NG": "ŋ",
    "OW": "oʊ", "OY": "ɔɪ", "P": "p", "R": "ɹ", "S": "s", "SH": "ʃ",
    "T": "t", "TH": "θ", "UH": "ʊ", "UW": "u", "V": "v", "W": "w",
    "Y": "j", "Z": "z", "ZH": "ʒ",
}


def _arpabet_to_ipa(phones):
    """Convert CMU ARPAbet to IPA, placing stress before the stressed syllable onset."""
    ipa = []
    pending_onset = []
    vowel_symbols = {
        "AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER",
        "EY", "IH", "IY", "OW", "OY", "UH", "UW",
    }
    for phone in phones:
        match = re.fullmatch(r"([A-Z]+)([012]?)", phone)
        if not match:
            return None
        symbol, stress = match.groups()
        phoneme = _ARPABET_TO_IPA.get(symbol)
        if phoneme is None:
            return None
        if symbol not in vowel_symbols:
            pending_onset.append(phoneme)
            continue

        # Stress is a syllable-level feature. Buffer consonants since the
        # previous vowel so the marker appears before the onset (e.g.
        # HH AH0 L OW1 -> həˈloʊ, not həlˈoʊ).
        if stress == "1":
            ipa.append("ˈ")
        elif stress == "2":
            ipa.append("ˌ")
        ipa.extend(pending_onset)
        pending_onset.clear()
        if symbol == "AH" and stress == "0":
            phoneme = "ə"
        ipa.append(phoneme)

    ipa.extend(pending_onset)
    return "".join(ipa)

def _word_pronunciation(p):
    raw_words = p.get("words")
    if raw_words is None and isinstance(p.get("word"), str):
        raw_words = [p["word"]]
    if not isinstance(raw_words, list) or not 1 <= len(raw_words) <= 12:
        return {"ok": False, "error": "one_to_twelve_english_words_required"}
    words = []
    for raw_word in raw_words:
        if (not isinstance(raw_word, str)
                or not re.fullmatch(r"[A-Za-z]+(?:['’-][A-Za-z]+)*", raw_word.strip())
                or len(raw_word) > 64):
            return {"ok": False, "error": "each_entry_must_be_one_english_word"}
        word = raw_word.strip()
        try:
            import pronouncing
        except ImportError:
            return {"ok": False, "error": "pronouncing_dependency_unavailable",
                    "required_package": "pronouncing"}
        entries = pronouncing.phones_for_word(word.casefold())
        if not entries:
            return {"ok": False, "error": "word_not_found_in_cmudict",
                    "dictionary": "CMU Pronouncing Dictionary", "word": word}
        variants = []
        for entry in entries[:4]:
            phones = entry.split()
            ipa = _arpabet_to_ipa(phones)
            if ipa:
                variants.append({"arpabet": entry, "ipa": f"/{ipa}/"})
        if not variants:
            return {"ok": False, "error": "cmudict_entry_could_not_be_transcribed",
                    "word": word}
        words.append({"word": word, "pronunciations": variants})
    return {
        "ok": True, "language": "English",
        "accent": "General American (CMU Pronouncing Dictionary)",
        "dictionary": "CMU Pronouncing Dictionary",
        "words": words,
        "method": "CMU ARPAbet dictionary lookup converted to IPA with the documented phoneme inventory",
        "limitation": "US English dictionary variants only; words absent from CMUdict are not guessed.",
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
        self.declare_capability(CapabilitySpec(
            "word_pronunciation",
            "Look up one or more English words in CMUdict and return supported General American pronunciations",
            lambda: _word_pronunciation, ("words",), version="1.0.0"))

def create_engine():
    return EnglishEngine()
