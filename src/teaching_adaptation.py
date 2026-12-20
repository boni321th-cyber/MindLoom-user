"""Response-aware teaching moves for the existing assessment submission flow.

This module does not infer a misconception from a single multiple-choice answer.
It selects a conservative next teaching move from verified correctness and the
explanation already stored with that assessment question.
"""
from __future__ import annotations

from typing import Any


def build_assessment_teaching_adaptation(
    *, is_correct: Any, explanation: Any
) -> dict[str, str]:
    """Return a small, non-diagnostic teaching move for the learner's next step."""
    if not isinstance(is_correct, bool):
        raise ValueError("is_correct must be a boolean")

    safe_explanation = explanation.strip() if isinstance(explanation, str) else ""
    safe_explanation = safe_explanation[:1600]

    if is_correct:
        return {
            "mode": "extend",
            "teacher_move": (
                "উত্তরটি ঠিক হয়েছে। এবার একই ধারণাটি নিজের ভাষায় ব্যাখ্যা করতে "
                "পারো কি না ভাবো; তারপর পরের প্রশ্নে একটু গভীরে যাও।"
            ),
            "reason": "verified_correct_answer",
            "explanation": safe_explanation,
        }

    return {
        "mode": "rebuild",
        "teacher_move": (
            "একটু থামি—এখানে কোন ধারণাটি কাজে লাগবে, সেটি আগে পরিষ্কার করি। "
            "ব্যাখ্যাটি দেখে মূল নিয়মটি ধরো, তারপর নতুনভাবে চেষ্টা করো।"
        ),
        "reason": "verified_incorrect_answer",
        "explanation": safe_explanation,
    }
