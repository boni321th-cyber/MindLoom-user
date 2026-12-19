"""Unified Biology engine with a lazy Biopython sequence adapter.

No organism catalogue, chapter list, topic bank or sample biological facts are bundled.
Biopython is preferred when installed in the biology worker; a bounded standard-library
fallback keeps the base API usable without loading optional native/scientific packages.
"""
from __future__ import annotations

from collections import Counter
from typing import Any

_IUPAC_DNA = "ACGTRYSWKMBDHVN"
_IUPAC_DNA_COMPLEMENT = str.maketrans(_IUPAC_DNA, "TGCAYRSWMKVHDBN")
_CANONICAL_DNA = frozenset("ACGT")

from src.engines.demand_driven_subject_engine import CapabilitySpec
from src.engines.source_grounded_subject_engine import SourceGroundedSubjectEngine


def _normalise_sequence(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("sequence_must_be_text")
    # DNA/IUPAC symbols are ASCII by definition. Reject Unicode before case
    # conversion: characters such as long-s and sharp-s can uppercase into
    # valid-looking IUPAC letters and silently change the supplied sequence.
    if not value.isascii():
        raise ValueError("sequence_contains_invalid_bases")
    if len(value) > 4_000_000:
        raise ValueError("sequence_input_too_large")
    sequence = "".join(value.upper().split()).replace("U", "T")
    if not sequence:
        raise ValueError("sequence_required")
    if len(sequence) > 2_000_000:
        raise ValueError("sequence_too_long")
    if any(base not in _IUPAC_DNA for base in sequence):
        raise ValueError("sequence_contains_invalid_bases")
    return sequence


def _sequence_analysis(payload: dict[str, Any]) -> dict[str, Any]:
    try:
        sequence = _normalise_sequence(payload.get("sequence"))
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}

    counts = {base: 0 for base in _IUPAC_DNA}
    counts.update(Counter(sequence))
    # Only unambiguous A/C/G/T bases contribute to the canonical GC fraction.
    known = sum(counts[base] for base in _CANONICAL_DNA)
    ambiguous = len(sequence) - known

    gc_percent = ((counts["G"] + counts["C"]) / known * 100) if known else None

    try:
        import Bio
        from Bio.Seq import Seq
    except ImportError:
        complemented = sequence.translate(_IUPAC_DNA_COMPLEMENT)
        reverse_complement = complemented[::-1]
        transcript = sequence.replace("T", "U")
        tool = "Python standard-library fallback"
        tool_version = None
    else:
        dna = Seq(sequence)
        complemented = str(dna.complement())
        reverse_complement = str(dna.reverse_complement())
        transcript = str(dna.transcribe())
        tool = "Biopython"
        tool_version = Bio.__version__

    return {
        "ok": True,
        "length_bases": len(sequence),
        "base_counts": counts,
        "known_bases": known,
        "ambiguous_bases": ambiguous,
        "gc_percent_of_known_bases": round(gc_percent, 6) if gc_percent is not None else None,
        "complement": complemented,
        "reverse_complement": reverse_complement,
        "rna_transcript": transcript,
        "tool": tool,
        "tool_version": tool_version,
        "assumptions": [
            "Input is treated as a DNA sequence; U is normalized to T.",
            "IUPAC ambiguity symbols (including N) are preserved by complement operations and excluded from GC percentage.",
        ],
    }


def _dna_translation(payload: dict[str, Any]) -> dict[str, Any]:
    """Translate a supplied coding-strand DNA segment with Biopython."""
    try:
        sequence = _normalise_sequence(payload.get("sequence"))
        if len(sequence) > 300_000:
            raise ValueError("translation_sequence_too_long")
        frame, table_id = payload.get("frame", 0), payload.get("table_id", 1)
        to_stop, cds = payload.get("to_stop", False), payload.get("cds", False)
        if isinstance(frame, bool) or not isinstance(frame, int) or frame not in (0, 1, 2):
            raise ValueError("frame_must_be_0_1_or_2")
        if isinstance(table_id, bool) or not isinstance(table_id, int) or not 1 <= table_id <= 33:
            raise ValueError("table_id_must_be_between_1_and_33")
        if not isinstance(to_stop, bool) or not isinstance(cds, bool):
            raise ValueError("to_stop_and_cds_must_be_boolean")
        if cds and (frame != 0 or to_stop):
            raise ValueError("cds_requires_frame_zero_and_to_stop_false")
        try:
            import Bio
            from Bio.Seq import Seq
        except ImportError:
            return {"ok": False, "error": "biopython_unavailable",
                    "dependency": "requirements-optional/biology.txt"}
        coding_region = sequence[frame:]
        if len(coding_region) < 3:
            raise ValueError("sequence_has_no_complete_codon_in_selected_frame")
        protein = str(Seq(coding_region).translate(table=table_id, to_stop=to_stop, cds=cds))
        if len(protein) > 100_000:
            raise ValueError("translated_protein_too_long")
        return {
            "ok": True, "protein_sequence": protein,
            "protein_length_amino_acids": len(protein), "frame": frame,
            "genetic_code_table_id": table_id, "complete_cds_validation": cds,
            "stop_at_first_stop": to_stop, "trailing_incomplete_bases": len(coding_region) % 3,
            "tool": "Biopython", "tool_version": Bio.__version__,
            "assumptions": ["Input is the coding-strand DNA; reverse complement is not selected automatically.",
                            "Translation follows the selected NCBI genetic code table.",
                            "Ambiguous codons may translate to X."],
            "limitations": "Translation does not establish gene identity, expression, protein folding or biological function. Correct strand, frame and genetic code require evidence."
        }
    except (TypeError, ValueError, OverflowError) as exc:
        return {"ok": False, "error": str(exc)[:160]}


class BiologyEngine(SourceGroundedSubjectEngine):
    """One Biology engine; evidence-based knowledge plus reusable biological computation."""

    def __init__(self) -> None:
        super().__init__("biology", "Biology", version="1.4.0")
        self.declare_capability(CapabilitySpec(
            "dna_translation", "Translate supplied coding-strand DNA using Biopython and a selected genetic code",
            lambda: _dna_translation, ("sequence",), version="1.0.0"))
        self.declare_capability(CapabilitySpec(
            "dna_sequence_analysis", "Validate and analyze a supplied DNA sequence with Biopython when available",
            lambda: _sequence_analysis, ("sequence",), version="1.2.0"))


def create_engine() -> BiologyEngine:
    return BiologyEngine()
