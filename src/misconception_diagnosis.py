"""Evidence-based, domain-agnostic misconception hypothesis evaluation.

The caller supplies domain-authored hypotheses, evidence likelihoods and probe
predictions. This module never invents topic-specific misconceptions and never
treats a wrong response as a diagnosis.
"""
from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

BASELINE_HYPOTHESIS_ID = "no_stable_misconception"
DEFAULT_MIN_POSTERIOR = 0.80
DEFAULT_MIN_MARGIN = 0.20
MIN_INDEPENDENT_OBSERVATIONS = 2


def _probability(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite probability")
    result = float(value)
    if not math.isfinite(result) or not 0.0 < result < 1.0:
        raise ValueError(f"{label} must be strictly between 0 and 1")
    return result


def _entropy(distribution: Mapping[str, float]) -> float:
    return -sum(p * math.log2(p) for p in distribution.values() if p > 0.0)


def _normalize_log_scores(scores: Mapping[str, float]) -> dict[str, float]:
    maximum = max(scores.values())
    weights = {key: math.exp(value - maximum) for key, value in scores.items()}
    total = sum(weights.values())
    if not math.isfinite(total) or total <= 0.0:
        raise ValueError("evidence produced an invalid posterior distribution")
    return {key: value / total for key, value in weights.items()}


def _validated_inputs(
    hypotheses: Sequence[Mapping[str, Any]],
    observations: Sequence[Mapping[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    if isinstance(hypotheses, (str, bytes)) or not isinstance(hypotheses, Sequence):
        raise ValueError("hypotheses must be a sequence of objects")
    if isinstance(observations, (str, bytes)) or not isinstance(observations, Sequence):
        raise ValueError("observations must be a sequence of objects")
    if len(hypotheses) < 2:
        raise ValueError("at least two competing hypotheses are required")
    if len(observations) > 20:
        raise ValueError("at most 20 observations may be evaluated at once")

    normalized_hypotheses: list[dict[str, Any]] = []
    seen_hypotheses: set[str] = set()
    for index, item in enumerate(hypotheses):
        if not isinstance(item, Mapping):
            raise ValueError(f"hypothesis {index} must be an object")
        hypothesis_id = item.get("id")
        if not isinstance(hypothesis_id, str) or not hypothesis_id.strip():
            raise ValueError(f"hypothesis {index} requires a non-empty id")
        hypothesis_id = hypothesis_id.strip()
        if hypothesis_id in seen_hypotheses:
            raise ValueError("hypothesis ids must be unique")
        seen_hypotheses.add(hypothesis_id)
        prior = _probability(item.get("prior"), f"prior for {hypothesis_id}")
        likelihoods = item.get("evidence_likelihoods")
        if not isinstance(likelihoods, Mapping):
            raise ValueError(f"{hypothesis_id} requires evidence_likelihoods")
        normalized_likelihoods = {
            str(key): _probability(value, f"likelihood {key} for {hypothesis_id}")
            for key, value in likelihoods.items()
        }
        predictions = item.get("probe_predictions", {})
        if not isinstance(predictions, Mapping):
            raise ValueError(f"probe_predictions for {hypothesis_id} must be an object")
        normalized_predictions: dict[str, dict[str, float]] = {}
        for probe_id, outcomes in predictions.items():
            if not isinstance(probe_id, str) or not isinstance(outcomes, Mapping) or not outcomes:
                raise ValueError(f"invalid probe prediction for {hypothesis_id}")
            values = {
                str(outcome): _probability(prob, f"prediction {probe_id}/{outcome}")
                for outcome, prob in outcomes.items()
            }
            if not math.isclose(sum(values.values()), 1.0, rel_tol=1e-6, abs_tol=1e-6):
                raise ValueError(f"probe prediction probabilities must sum to 1: {probe_id}")
            normalized_predictions[probe_id] = values
        normalized_hypotheses.append({
            "id": hypothesis_id,
            "label": str(item.get("label") or hypothesis_id)[:180],
            "prior": prior,
            "evidence_likelihoods": normalized_likelihoods,
            "probe_predictions": normalized_predictions,
        })

    if BASELINE_HYPOTHESIS_ID not in seen_hypotheses:
        raise ValueError(f"include the baseline hypothesis {BASELINE_HYPOTHESIS_ID!r}")

    prior_total = sum(item["prior"] for item in normalized_hypotheses)
    for item in normalized_hypotheses:
        item["prior"] /= prior_total

    normalized_observations: list[dict[str, Any]] = []
    seen_observations: set[str] = set()
    for index, item in enumerate(observations):
        if not isinstance(item, Mapping):
            raise ValueError(f"observation {index} must be an object")
        evidence_id = item.get("id")
        if not isinstance(evidence_id, str) or not evidence_id.strip():
            raise ValueError(f"observation {index} requires a non-empty id")
        evidence_id = evidence_id.strip()
        if evidence_id in seen_observations:
            raise ValueError("observation ids must be unique")
        if type(item.get("observed")) is not bool:
            raise ValueError(f"observation {evidence_id} requires a boolean observed value")
        seen_observations.add(evidence_id)
        if any(evidence_id not in h["evidence_likelihoods"] for h in normalized_hypotheses):
            raise ValueError(f"every hypothesis must define likelihood for {evidence_id}")
        normalized_observations.append({"id": evidence_id, "observed": item["observed"]})

    return normalized_hypotheses, normalized_observations


def _select_discriminating_probe(
    hypotheses: list[dict[str, Any]],
    posterior: Mapping[str, float],
    probes: Sequence[Mapping[str, Any]],
) -> dict[str, Any] | None:
    if isinstance(probes, (str, bytes)) or not isinstance(probes, Sequence):
        raise ValueError("probes must be a sequence of objects")
    if len(probes) > 20:
        raise ValueError("at most 20 candidate probes may be evaluated")
    current_entropy = _entropy(posterior)
    best: dict[str, Any] | None = None

    for probe in probes:
        if not isinstance(probe, Mapping):
            continue
        probe_id, question = probe.get("id"), probe.get("question")
        outcomes = probe.get("outcomes")
        if (not isinstance(probe_id, str) or not probe_id.strip()
                or not isinstance(question, str) or not question.strip()
                or not isinstance(outcomes, list) or len(outcomes) < 2
                or any(not isinstance(outcome, str) or not outcome for outcome in outcomes)
                or len(set(outcomes)) != len(outcomes)):
            continue
        predictions = {h["id"]: h["probe_predictions"].get(probe_id) for h in hypotheses}
        if any(not isinstance(value, dict) or set(value) != set(outcomes)
               for value in predictions.values()):
            continue

        expected_entropy = 0.0
        outcome_probabilities: dict[str, float] = {}
        for outcome in outcomes:
            probability = sum(
                posterior[h["id"]] * predictions[h["id"]][outcome]
                for h in hypotheses
            )
            outcome_probabilities[outcome] = probability
            if probability <= 0.0:
                continue
            after = {
                h["id"]: posterior[h["id"]] * predictions[h["id"]][outcome] / probability
                for h in hypotheses
            }
            expected_entropy += probability * _entropy(after)
        information_gain = max(0.0, current_entropy - expected_entropy)
        if best is None or information_gain > best["expected_information_gain_bits"]:
            best = {
                "id": probe_id,
                "question": question.strip()[:1000],
                "outcomes": outcomes,
                "predicted_outcome_probabilities": outcome_probabilities,
                "expected_information_gain_bits": round(information_gain, 6),
            }
    return best


def diagnose_misconceptions(
    hypotheses: Sequence[Mapping[str, Any]],
    observations: Sequence[Mapping[str, Any]],
    probes: Sequence[Mapping[str, Any]] = (),
    *,
    min_posterior: float = DEFAULT_MIN_POSTERIOR,
    min_margin: float = DEFAULT_MIN_MARGIN,
) -> dict[str, Any]:
    """Compare supplied hypotheses; return a diagnosis only with strong evidence.

    Evidence likelihoods are P(observed evidence | hypothesis). The baseline
    candidate must represent no stable misconception (e.g. slip, ambiguity,
    incomplete evidence or an unmodelled cause). Observations are assumed
    conditionally independent given a hypothesis; callers must avoid counting
    correlated signals as separate evidence. Thresholds are conservative
    guardrails, not empirically calibrated MindLoom cutoffs.
    """
    threshold = _probability(min_posterior, "min_posterior")
    margin_threshold = _probability(min_margin, "min_margin")
    candidates, evidence = _validated_inputs(hypotheses, observations)

    log_scores: dict[str, float] = {}
    for hypothesis in candidates:
        score = math.log(hypothesis["prior"])
        for observation in evidence:
            probability = hypothesis["evidence_likelihoods"][observation["id"]]
            score += math.log(probability if observation["observed"] else 1.0 - probability)
        log_scores[hypothesis["id"]] = score

    posterior = _normalize_log_scores(log_scores)
    ranked = sorted(candidates, key=lambda h: posterior[h["id"]], reverse=True)
    top = ranked[0]
    second_probability = posterior[ranked[1]["id"]]
    top_probability = posterior[top["id"]]
    enough_evidence = len(evidence) >= MIN_INDEPENDENT_OBSERVATIONS
    decisive = enough_evidence and top_probability >= threshold and (
        top_probability - second_probability >= margin_threshold
    )

    if not enough_evidence:
        status = "insufficient_evidence"
    elif not decisive:
        status = "uncertain"
    elif top["id"] == BASELINE_HYPOTHESIS_ID:
        status = "no_stable_misconception_supported"
    else:
        status = "supported_hypothesis"

    baseline = next(h for h in candidates if h["id"] == BASELINE_HYPOTHESIS_ID)
    evidence_for: list[str] = []
    counter_evidence: list[str] = []
    if top["id"] != BASELINE_HYPOTHESIS_ID:
        for observation in evidence:
            candidate_likelihood = top["evidence_likelihoods"][observation["id"]]
            baseline_likelihood = baseline["evidence_likelihoods"][observation["id"]]
            candidate_likelihood = candidate_likelihood if observation["observed"] else 1.0 - candidate_likelihood
            baseline_likelihood = baseline_likelihood if observation["observed"] else 1.0 - baseline_likelihood
            if candidate_likelihood > baseline_likelihood:
                evidence_for.append(observation["id"])
            elif candidate_likelihood < baseline_likelihood:
                counter_evidence.append(observation["id"])

    next_probe = _select_discriminating_probe(candidates, posterior, probes)
    return {
        "status": status,
        "diagnosis": top["id"] if decisive and top["id"] != BASELINE_HYPOTHESIS_ID else None,
        "baseline_supported": decisive and top["id"] == BASELINE_HYPOTHESIS_ID,
        "posterior": [
            {"id": h["id"], "label": h["label"], "probability": round(posterior[h["id"]], 6)}
            for h in ranked[:5]
        ],
        "evidence_for": evidence_for,
        "counter_evidence": counter_evidence,
        "next_probe": next_probe,
        "observation_count": len(evidence),
        "limitations": [
            "A wrong answer alone is not a misconception diagnosis.",
            "Results depend on caller-supplied, domain-validated likelihoods and probe predictions.",
            "The model assumes conditional independence of supplied observations.",
            "Confidence thresholds are guardrails and are not calibrated on MindLoom learner data.",
            "Unmodelled causes remain possible; uncertain results must remain uncertain.",
        ],
    }
