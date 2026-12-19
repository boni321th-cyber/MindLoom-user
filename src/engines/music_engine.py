"""Music theory engine with deterministic MIDI pitch/frequency conversion."""
from __future__ import annotations
import math
from src.engines.demand_driven_subject_engine import CapabilitySpec
from src.engines.source_grounded_subject_engine import SourceGroundedSubjectEngine

def _midi_pitch(p):
    try:
        note = p["midi_note"]
        tuning = p.get("concert_a_hz", 440.0)
        if isinstance(note, bool) or isinstance(tuning, bool):
            raise ValueError
        numeric_note = float(note)
        tuning = float(tuning)
        if (not math.isfinite(numeric_note) or not numeric_note.is_integer()
                or not math.isfinite(tuning) or tuning <= 0):
            raise ValueError
        note = int(numeric_note)
        if note < 0 or note > 127:
            raise ValueError
        frequency = tuning * (2 ** ((note - 69) / 12))
        names = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
        return {"ok": True, "midi_note": note, "note_name": f"{names[note % 12]}{note // 12 - 1}",
                "frequency_hz": frequency, "concert_a_hz": tuning,
                "formula": "f = A4 × 2^((n − 69)/12)"}
    except (KeyError, TypeError, ValueError, OverflowError):
        return {"ok": False, "error": "midi_note_must_be_an_integer_0_to_127_and_tuning_positive"}


def _music_chord_analysis(payload):
    """Identify pitch-class/chord properties from supplied note spellings via music21."""
    try:
        notes = payload.get("notes")
        if not isinstance(notes, list) or not 2 <= len(notes) <= 16:
            raise ValueError("notes_must_be_list_of_2_to_16_note_names")
        if any(not isinstance(note, str) or not note.strip() or len(note) > 12 for note in notes):
            raise ValueError("each_note_must_be_bounded_note_text")
        try:
            from music21 import chord, pitch
        except ImportError:
            return {"ok": False, "error": "music21_unavailable",
                    "dependency": "requirements-optional/music.txt"}
        parsed = [pitch.Pitch(note.strip()) for note in notes]
        if any(not math.isfinite(float(item.ps)) for item in parsed):
            raise ValueError("invalid_pitch_value")
        music_chord = chord.Chord(parsed)
        return {
            "ok": True, "input_notes": notes,
            "pitch_classes": sorted({int(item.pitchClass) for item in parsed}),
            "pitch_class_names": list(music_chord.pitchClasses),
            "common_name": music_chord.commonName,
            "pitched_common_name": music_chord.pitchedCommonName,
            "normal_order": list(music_chord.normalOrder),
            "tool": "music21",
            "limitations": "Chord naming is theory- and spelling-dependent; enharmonic spellings, inversions, omissions, voicings and musical context can admit multiple interpretations. This does not infer function or style from a full score.",
        }
    except (TypeError, ValueError, OverflowError) as exc:
        return {"ok": False, "error": str(exc)[:160]}


class MusicEngine(SourceGroundedSubjectEngine):
    def __init__(self):
        super().__init__("music", "Music", version="1.1.0")
        self.declare_capability(CapabilitySpec(
            "music_chord_analysis",
            "Analyze supplied note spellings and identify common chord properties with music21",
            lambda: _music_chord_analysis, ("notes",), version="1.0.0"))
        self.declare_capability(CapabilitySpec(
            "midi_pitch_frequency", "Convert MIDI note number to equal-tempered pitch and frequency",
            lambda: _midi_pitch, ("midi_note",), version="1.0.0"))

def create_engine():
    return MusicEngine()
