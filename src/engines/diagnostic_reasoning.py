"""Evidence-gated learner response diagnosis shared by all subject engines."""
from __future__ import annotations
from typing import Any

DIAGNOSIS_VERSION = "1.0"


def validate_diagnostic_hypotheses(value: Any) -> dict[str, Any]:
    """Validate engine proposals; schema validity is not domain-truth verification."""
    if not isinstance(value, list) or not value:
        return {"ok": False, "status": "no_validated_hypotheses", "hypotheses": []}
    accepted = []
    required = ("hypothesis_id", "claim", "evidence_basis", "discriminating_probe",
                "outcomes", "capability_id", "provenance")
    for row in value[:8]:
        if not isinstance(row, dict) or any(
            not isinstance(row.get(k), str) or not row[k].strip()
            for k in required if k != "outcomes"
        ):
            continue
        outcomes = row.get("outcomes")
        if (not isinstance(outcomes, dict) or len(outcomes) < 2 or
            any(not isinstance(k, str) or not k.strip() or
                not isinstance(v, str) or not v.strip() for k, v in outcomes.items())):
            continue
        accepted.append({k: (dict(outcomes) if k == "outcomes" else row[k].strip())
                         for k in required})
    return {"ok": bool(accepted),
            "status": "validated_hypotheses" if accepted else "no_validated_hypotheses",
            "hypotheses": accepted,
            "limitations": ["Schema validation does not establish domain truth.",
                            "A probe must distinguish competing explanations, not repeat the same item."]}


def diagnose_response_evidence(*, answer_correct: bool,
    reasoning_supported: bool | None = None, self_corrected: bool = False,
    parallel_probe_correct: bool | None = None, repeated_same_rule_evidence: int = 0,
    counter_probe_supports_rule: bool | None = None, prerequisite_evidence: bool = False,
    targeted_probe_resolves_gap: bool | None = None,
    contradictory_evidence: bool = False) -> dict[str, Any]:
    """Return a provisional evidence label; never infer a diagnosis from one wrong answer."""
    if type(answer_correct) is not bool:
        raise TypeError("answer_correct must be bool")
    if (not isinstance(repeated_same_rule_evidence, int) or
        isinstance(repeated_same_rule_evidence, bool) or repeated_same_rule_evidence < 0):
        raise ValueError("repeated_same_rule_evidence must be a non-negative integer")
    if contradictory_evidence:
        label, confidence, reason = "unresolved", "insufficient", "contradictory_evidence"
    elif answer_correct:
        label, confidence, reason = "no_error_observed", "limited", "current_item_correct"
    elif reasoning_supported is True and (self_corrected or parallel_probe_correct is True):
        label, confidence, reason = "slip", "provisional", "supported_reasoning_and_independent_recovery"
    elif repeated_same_rule_evidence >= 2 and counter_probe_supports_rule is True:
        label, confidence, reason = "misconception_candidate", "provisional", "repeated_rule_and_discriminating_counter_probe"
    elif prerequisite_evidence and targeted_probe_resolves_gap is False:
        label, confidence, reason = "incomplete_knowledge", "provisional", "prerequisite_gap_persists_on_targeted_probe"
    else:
        label, confidence, reason = "unresolved", "insufficient", "more_discriminating_evidence_required"
    return {"version": DIAGNOSIS_VERSION, "label": label, "confidence": confidence,
            "reason_code": reason, "is_final_diagnosis": False,
            "evidence": {"answer_correct": answer_correct,
                "reasoning_supported": reasoning_supported, "self_corrected": self_corrected,
                "parallel_probe_correct": parallel_probe_correct,
                "repeated_same_rule_evidence": repeated_same_rule_evidence,
                "counter_probe_supports_rule": counter_probe_supports_rule,
                "prerequisite_evidence": prerequisite_evidence,
                "targeted_probe_resolves_gap": targeted_probe_resolves_gap}}
