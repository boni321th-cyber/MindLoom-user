"""Explainable, topic-independent teaching strategy selection.

The selector chooses a strategy family from task intent and bounded learner evidence.
It does not diagnose a learner, infer a learning style, or store topic-specific presets.
"""
from __future__ import annotations

import json
from typing import Any

STRATEGY_POLICY_VERSION = "1.0.0"

_INTENT_STRATEGIES = {
    "explain": ("concept_first", "Build intuition before formal detail."),
    "solve": ("worked_example", "Model a justified solution before reducing scaffolding."),
    "calculate": ("worked_example", "Show formula, substitution, units and an independent check."),
    "prove": ("guided_inquiry", "Make assumptions and logical dependencies explicit."),
    "analyze": ("guided_inquiry", "Separate evidence, inference and conclusion."),
    "compare": ("contrastive_comparison", "Use shared criteria to make similarities and differences visible."),
    "summarize": ("retrieval_summary", "Organize the core ideas and prompt recall."),
    "translate": ("meaning_preserving_language", "Preserve meaning and clarify important language choices."),
    "create": ("guided_creation", "Build the requested artifact through explained decisions."),
    "other": ("concept_first", "Address the actual request with a clear, accessible explanation."),
}

_STRATEGY_DETAILS = {
    "concept_first": {
        "sequence": ["familiar_anchor", "core_idea", "formal_representation", "worked_example", "recap"],
        "checkpoint": "Ask one short prediction or recall question at a natural boundary.",
        "fallback": "Use a simpler accurate example and explain the missing prerequisite.",
    },
    "worked_example": {
        "sequence": ["goal_and_knowns", "worked_steps_with_reasons", "verification", "partially_supported_practice"],
        "checkpoint": "Ask the learner to explain why one selected step is valid.",
        "fallback": "Return to the first unsupported step and model only that step.",
    },
    "guided_inquiry": {
        "sequence": ["question_or_claim", "evidence_or_assumptions", "guided_reasoning", "conclusion_and_limits"],
        "checkpoint": "Ask what evidence or inference supports the next move.",
        "fallback": "Make the hidden assumption explicit and provide a smaller reasoning prompt.",
    },
    "contrastive_comparison": {
        "sequence": ["shared_criteria", "item_a", "item_b", "decisive_differences", "application"],
        "checkpoint": "Ask the learner to classify a new case using one stated criterion.",
        "fallback": "Compare one criterion at a time with a concrete counterexample.",
    },
    "retrieval_summary": {
        "sequence": ["organizing_question", "key_relationships", "recall_prompt", "concise_summary"],
        "checkpoint": "Ask the learner to retrieve one central relationship without looking.",
        "fallback": "Give a small cue, then ask for retrieval again.",
    },
    "meaning_preserving_language": {
        "sequence": ["source_meaning", "natural_rendering", "important_choice", "brief_check"],
        "checkpoint": "Ask whether the wording preserves the intended meaning in context.",
        "fallback": "Explain the ambiguous phrase and offer a context-sensitive alternative.",
    },
    "guided_creation": {
        "sequence": ["purpose_and_constraints", "first_decision", "draft_or_construct", "review_and_refine"],
        "checkpoint": "Ask the learner to justify one design or construction choice.",
        "fallback": "Reduce the task to its next concrete decision.",
    },
    "prerequisite_bridge": {
        "sequence": ["identify_required_prerequisite", "brief_reteach", "connect_to_target", "resume_target"],
        "checkpoint": "Check the prerequisite with one small new example.",
        "fallback": "Explain the prerequisite using a more concrete representation.",
    },
    "misconception_repair": {
        "sequence": ["surface_current_reasoning", "compare_candidate_explanations", "discriminating_example", "rebuild_concept"],
        "checkpoint": "Ask one discriminating question; do not treat a wrong answer as proof of a misconception.",
        "fallback": "Mark the cause as unknown and ask for the learner's reasoning.",
    },
    "challenge_transfer": {
        "sequence": ["brief_recall", "novel_context", "independent_attempt", "feedback_and_limits"],
        "checkpoint": "Ask the learner to apply the idea in a genuinely new context.",
        "fallback": "Offer a partial hint without repeating the full elementary explanation.",
    },
}


def _bounded_items(value: Any, key: str) -> list[dict]:
    if not isinstance(value, dict):
        return []
    items = value.get(key)
    if not isinstance(items, list):
        return []
    return [item for item in items[:5] if isinstance(item, dict)]


def _learner_signals(value: Any) -> tuple[bool, bool, bool]:
    """Read only the known bounded JSON shape emitted by build_learner_context."""
    if not isinstance(value, str) or not value.strip():
        return False, False, False
    try:
        data = json.loads(value)
    except (TypeError, ValueError):
        return False, False, False
    if not isinstance(data, dict):
        return False, False, False
    low = bool(_bounded_items(data, "revisit_gently"))
    recurring = bool(_bounded_items(data, "recurring_misconceptions"))
    confident = bool(_bounded_items(data, "already_confident"))
    return low, recurring, confident


def select_teaching_strategy(
    intent: str = "explain",
    level: str = "beginner",
    learner_context: str = "",
    prerequisite_status: str = "unknown",
    response_signal: str = "none",
) -> dict:
    """Return a deterministic, explainable strategy decision for a teaching task."""
    normalized_intent = intent.strip().lower() if isinstance(intent, str) else "other"
    if normalized_intent not in _INTENT_STRATEGIES:
        normalized_intent = "other"
    normalized_level = level.strip().lower() if isinstance(level, str) else "beginner"
    if normalized_level not in {"beginner", "intermediate", "advanced"}:
        normalized_level = "beginner"
    normalized_prerequisite = prerequisite_status.strip().lower() if isinstance(prerequisite_status, str) else "unknown"
    normalized_signal = response_signal.strip().lower() if isinstance(response_signal, str) else "none"
    low_mastery, recurring_errors, confident = _learner_signals(learner_context)

    base_strategy, base_reason = _INTENT_STRATEGIES[normalized_intent]
    reasons = [f"intent:{normalized_intent}"]
    strategy = base_strategy
    rationale = base_reason

    if normalized_signal in {"confused", "incorrect", "repeated_error"} or recurring_errors:
        strategy = "misconception_repair"
        rationale = "Investigate the learner's reasoning before selecting a correction; current signals are hypotheses, not diagnoses."
        reasons.append("response_or_recurring_error_signal")
    elif normalized_prerequisite in {"missing", "weak", "not_demonstrated"} or low_mastery:
        strategy = "prerequisite_bridge"
        rationale = "A prerequisite may need support before the target idea; verify it with a small checkpoint."
        reasons.append("prerequisite_support_signal")
    elif normalized_signal in {"correct_with_reasoning", "ready_for_transfer"} or (confident and normalized_level == "advanced"):
        strategy = "challenge_transfer"
        rationale = "Use a new application to check whether the learner can transfer the idea beyond familiar examples."
        reasons.append("transfer_readiness_signal")

    details = _STRATEGY_DETAILS[strategy]
    return {
        "policy_version": STRATEGY_POLICY_VERSION,
        "strategy_id": strategy,
        "intent": normalized_intent,
        "level": normalized_level,
        "rationale": rationale,
        "reason_codes": reasons,
        "sequence": list(details["sequence"]),
        "checkpoint": details["checkpoint"],
        "fallback": details["fallback"],
        "confidence": "rule_based",
        "limitations": [
            "This is a teaching-strategy suggestion, not a diagnosis or a claim of learner mastery.",
            "No learner response signal is inferred when evidence is unavailable.",
            "The decision uses no topic-specific or chapter-specific presets.",
        ],
    }


def format_strategy_context(decision: dict) -> str:
    """Serialize a validated selector result for the lesson prompt."""
    if not isinstance(decision, dict) or decision.get("policy_version") != STRATEGY_POLICY_VERSION:
        return ""
    try:
        return json.dumps(decision, ensure_ascii=False, allow_nan=False, separators=(",", ":"))[:2400]
    except (TypeError, ValueError, OverflowError):
        return ""
