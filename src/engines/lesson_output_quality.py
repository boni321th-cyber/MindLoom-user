"""Conservative quality signals and independent checks for generated lessons.

This module flags repetition and validates only machine-checkable, structured claims.
It never rewrites generated lessons or treats lexical evidence overlap as factual proof.
"""
from __future__ import annotations

import ast
import math
import re
import unicodedata
from collections import Counter
from typing import Any

_SENTENCE = re.compile(r"(?<=[.!?।])\s+")
_WORD = re.compile(r"[\w\u0980-\u09ff]+", re.UNICODE)


def _normalise_sentence(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(_WORD.findall(value))


def detect_repetition(text: str, *, min_words: int = 5) -> dict[str, Any]:
    """Find exact repeated sentences and repeated long clauses; flag-only."""
    if not isinstance(text, str):
        return {"status": "invalid_input", "repeated_sentences": [], "repeated_phrases": []}
    sentences = []
    for raw in _SENTENCE.split(text):
        normalized = _normalise_sentence(raw)
        if len(normalized.split()) >= min_words:
            sentences.append((raw.strip(), normalized))
    counts = Counter(normalized for _, normalized in sentences)
    repeated_sentences = [
        {"sentence": raw, "occurrences": counts[norm]}
        for raw, norm in sentences if counts[norm] > 1
    ]
    words = _WORD.findall(unicodedata.normalize("NFKC", text).casefold())
    phrase_counts: Counter[tuple[str, ...]] = Counter()
    for size in (5, 6, 7):
        phrase_counts.update(tuple(words[i:i + size]) for i in range(max(0, len(words) - size + 1)))
    repeated_phrases = [
        {"phrase": " ".join(phrase), "occurrences": count}
        for phrase, count in phrase_counts.items() if count > 1
    ][:30]
    return {
        "status": "flags_found" if repeated_sentences or repeated_phrases else "no_exact_repetition_found",
        "repeated_sentences": repeated_sentences,
        "repeated_phrases": repeated_phrases,
        "warning": "A repetition flag is an editorial review signal, not proof that repetition is pedagogically wrong.",
    }


def verify_math_equation(equation: str) -> dict[str, Any]:
    """Use MindLoom's bounded AST→SymPy solver and return only substitution-verified roots."""
    try:
        from src.engines.symbolic_math_executor import SymbolicMathExecutor
        result = SymbolicMathExecutor().solve(equation)
    except ImportError:
        return {"status": "needs_review", "reason": "symbolic_solver_unavailable"}
    if not isinstance(result, dict) or result.get("ok") is not True:
        return {"status": "needs_review", "reason": "unsupported_or_unsolved_equation",
                "solver_result": result if isinstance(result, dict) else None}
    verification = result.get("verification")
    if not isinstance(verification, str) or not verification.strip() or result.get("status") != "solved":
        return {"status": "needs_review", "reason": "solver_did_not_confirm_all_roots"}
    return {"status": "independently_checked", "equation": equation,
            "verified_solutions": result.get("solutions", []),
            "method": "bounded AST parser + SymPy symbolic solve + substitution residual"}


def verify_physics_kinematics(claim: dict[str, Any], *, rel_tol: float = 1e-9) -> dict[str, Any]:
    """Independently recompute 1-D constant-acceleration values from SI inputs."""
    required = ("initial_velocity_m_s", "acceleration_m_s2", "time_s")
    try:
        raw = [claim[key] for key in required]
        if any(isinstance(value, bool) for value in raw):
            raise ValueError
        u, a, t = (float(value) for value in raw)
        if not all(math.isfinite(v) for v in (u, a, t)) or t < 0:
            raise ValueError
        expected = {"final_velocity_m_s": u + a * t,
                    "displacement_m": u * t + 0.5 * a * t * t}
        if not all(math.isfinite(v) for v in expected.values()):
            raise ValueError
    except (KeyError, TypeError, ValueError, OverflowError):
        return {"status": "needs_review", "reason": "invalid_or_missing_SI_inputs"}
    missing = [key for key in expected if key not in claim]
    if missing:
        return {"status": "needs_review", "reason": "claimed_outputs_missing", "missing": missing}
    mismatches = {}
    for key, value in expected.items():
        try:
            actual = float(claim[key])
        except (TypeError, ValueError, OverflowError):
            mismatches[key] = {"expected": value, "actual": claim[key]}
            continue
        if not math.isfinite(actual) or not math.isclose(actual, value, rel_tol=rel_tol, abs_tol=1e-12):
            mismatches[key] = {"expected": value, "actual": actual}
    return {"status": "independently_checked" if not mismatches else "mismatch",
            "expected": expected, "mismatches": mismatches,
            "method": "independent SI formula recomputation; assumes constant acceleration in one dimension"}


def audit_biology_sequence(sequence: str) -> dict[str, Any]:
    """Recompute DNA base counts, GC percentage and reverse complement independently."""
    if not isinstance(sequence, str):
        return {"status": "needs_review", "reason": "sequence_must_be_text"}
    normalized = "".join(sequence.upper().split()).replace("U", "T")
    if not normalized or len(normalized) > 2_000_000 or set(normalized) - set("ACGTN"):
        return {"status": "needs_review", "reason": "invalid_or_unsupported_DNA_sequence"}
    counts = {base: normalized.count(base) for base in "ACGTN"}
    known = len(normalized) - counts["N"]
    gc = (counts["G"] + counts["C"]) / known * 100 if known else None
    complement = normalized.translate(str.maketrans("ACGTN", "TGCAN"))
    return {"status": "independently_checked", "length_bases": len(normalized),
            "base_counts": counts, "gc_percent_of_known_bases": round(gc, 6) if gc is not None else None,
            "reverse_complement": complement[::-1],
            "scope": "Sequence arithmetic only; this does not verify biological interpretation or organism-specific claims."}


def audit_computer_science_source(code: str) -> dict[str, Any]:
    """Parse bounded Python syntax and expose structure; never execute submitted code."""
    if not isinstance(code, str) or not code.strip() or len(code) > 100_000:
        return {"status": "needs_review", "reason": "invalid_or_oversized_source"}
    try:
        tree = ast.parse(code, mode="exec")
        nodes = 0
        stack = [tree]
        while stack:
            node = stack.pop()
            nodes += 1
            if nodes > 20_000:
                return {"status": "needs_review", "reason": "AST_node_limit_exceeded"}
            stack.extend(ast.iter_child_nodes(node))
    except (SyntaxError, ValueError, MemoryError, RecursionError) as exc:
        return {"status": "mismatch", "reason": "python_syntax_invalid",
                "detail": getattr(exc, "msg", type(exc).__name__)[:200]}
    return {"status": "syntax_checked_not_semantically_verified",
            "top_level_statements": len(tree.body), "ast_nodes": len(nodes),
            "warning": "Syntax validity does not prove algorithmic correctness, complexity, safety or edge-case behavior."}


def evaluate_lesson_quality(lesson: dict[str, Any], subject: str) -> dict[str, Any]:
    """Produce flag-only lesson report; original lesson object is never mutated."""
    if not isinstance(lesson, dict) or not isinstance(lesson.get("steps"), list):
        return {"status": "invalid_lesson"}
    spoken = []
    visible = []
    for step in lesson["steps"]:
        if not isinstance(step, dict):
            continue
        sequence = step.get("sequence", [])
        if not isinstance(sequence, list):
            sequence = []
        for value in [step.get("say")] + [
            unit.get(field) for unit in sequence if isinstance(unit, dict)
            for field in ("pronounce", "explain")
        ]:
            if isinstance(value, str):
                spoken.append(value)
        draw = step.get("draw")
        content = draw.get("content") if isinstance(draw, dict) else draw
        if isinstance(content, str):
            visible.append(content)
    return {
        "status": "review_required",
        "subject": str(subject),
        "repetition": detect_repetition(" ".join(spoken)),
        "spoken_characters": sum(map(len, spoken)),
        "visible_characters": sum(map(len, visible)),
        "domain_verification": "not_run_without_explicit_structured_claims",
        "original_lesson_mutated": False,
        "warning": "This report is a set of deterministic signals, not a lesson correctness score. Human/domain review remains required.",
    }
