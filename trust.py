"""Trust scoring and pruning policies for Agent-Opinion-Gym."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

import numpy as np

from evaluation import normalize_answer


def _extract_score(vote: Any) -> float:
    if isinstance(vote, dict):
        value = vote.get("score", 0.0)
    else:
        value = vote
    try:
        return max(0.0, min(1.0, float(value)))
    except (TypeError, ValueError):
        return 0.0


def _extract_confidence(vote: Any) -> float:
    if isinstance(vote, dict):
        value = vote.get("confidence", 1.0)
    else:
        value = 1.0
    try:
        return max(0.0, min(1.0, float(value)))
    except (TypeError, ValueError):
        return 1.0


def compute_mean_trust(opinion_matrix: dict[int, dict[int, Any]], active_agents: list[int]) -> dict[int, float]:
    trust = {}
    for judged_agent in active_agents:
        scores = []
        for judge in active_agents:
            if judge == judged_agent:
                continue
            if judged_agent in opinion_matrix.get(judge, {}):
                scores.append(_extract_score(opinion_matrix[judge][judged_agent]))
        trust[judged_agent] = float(np.mean(scores)) if scores else 0.0
    return trust


def compute_confidence_weighted_trust(opinion_matrix: dict[int, dict[int, Any]], active_agents: list[int]) -> dict[int, float]:
    trust = {}
    for judged_agent in active_agents:
        weighted_sum = 0.0
        total_weight = 0.0
        for judge in active_agents:
            if judge == judged_agent:
                continue
            if judged_agent not in opinion_matrix.get(judge, {}):
                continue
            vote = opinion_matrix[judge][judged_agent]
            confidence = _extract_confidence(vote)
            weighted_sum += _extract_score(vote) * confidence
            total_weight += confidence
        trust[judged_agent] = float(weighted_sum / total_weight) if total_weight else 0.0
    return trust


def compute_historical_trust(
    opinion_matrix: dict[int, dict[int, Any]],
    active_agents: list[int],
    history: dict[int, dict[str, float]] | None = None,
    current_weight: float = 0.6,
) -> dict[int, float]:
    current = compute_confidence_weighted_trust(opinion_matrix, active_agents)
    if not history:
        return current
    trust = {}
    for agent_id in active_agents:
        stats = history.get(agent_id, {})
        attempts = max(0.0, float(stats.get("attempts", 0.0)))
        historical_accuracy = float(stats.get("correct", 0.0)) / attempts if attempts else 0.5
        trust[agent_id] = (current_weight * current.get(agent_id, 0.0)) + ((1 - current_weight) * historical_accuracy)
    return trust


def compute_trust(
    opinion_matrix: dict[int, dict[int, Any]],
    active_agents: list[int],
    method: str = "confidence_weighted",
    history: dict[int, dict[str, float]] | None = None,
) -> dict[int, float]:
    method = (method or "confidence_weighted").lower()
    if method in {"mean", "binary", "mvp"}:
        return compute_mean_trust(opinion_matrix, active_agents)
    if method in {"confidence", "confidence_weighted", "weighted"}:
        return compute_confidence_weighted_trust(opinion_matrix, active_agents)
    if method in {"historical", "hybrid_history"}:
        return compute_historical_trust(opinion_matrix, active_agents, history=history)
    raise ValueError(f"Unknown trust method: {method}")


def majority_vote(outputs: list[dict[str, Any]]) -> str:
    if not outputs:
        return ""
    counts = Counter(normalize_answer(o.get("answer", "")) for o in outputs)
    winning_normalized = counts.most_common(1)[0][0]
    for out in outputs:
        if normalize_answer(out.get("answer", "")) == winning_normalized:
            return out.get("answer", "")
    return winning_normalized


def select_agents_to_remove(
    trust: dict[int, float],
    active_agents: list[int],
    policy: str = "threshold",
    threshold: float | None = 0.5,
    min_gap: float = 0.15,
) -> tuple[list[int], str]:
    """Select agents for pruning.

    Policies:
    - ``none``: never remove anyone.
    - ``lowest``: old MVP behaviour; always remove the lowest-trust agent.
    - ``threshold``: remove only agents below ``threshold``.
    - ``hybrid``: remove the lowest-trust agent only if it is below threshold and
      sufficiently separated from the next-lowest trust score by ``min_gap``.
    """
    if not active_agents or len(active_agents) <= 1:
        return [], "not_enough_active_agents"

    policy = (policy or "threshold").lower()
    if policy in {"none", "baseline", "no_pruning"}:
        return [], "policy_none"

    sorted_agents = sorted(active_agents, key=lambda agent_id: trust.get(agent_id, 0.0))
    lowest = sorted_agents[0]
    lowest_trust = trust.get(lowest, 0.0)

    if policy in {"lowest", "mvp", "forced_lowest"}:
        return [lowest], "forced_lowest_trust"

    if threshold is None:
        threshold = 0.5

    if policy == "threshold":
        removed = [agent_id for agent_id in active_agents if trust.get(agent_id, 0.0) < threshold]
        if len(removed) >= len(active_agents):
            # Never prune the whole collective; keep the most trusted agent.
            highest = max(active_agents, key=lambda agent_id: trust.get(agent_id, 0.0))
            removed = [agent_id for agent_id in active_agents if agent_id != highest]
        return removed, f"trust_below_{threshold}"

    if policy == "hybrid":
        second_lowest_trust = trust.get(sorted_agents[1], 0.0) if len(sorted_agents) > 1 else 1.0
        gap = second_lowest_trust - lowest_trust
        if lowest_trust < threshold and gap >= min_gap:
            return [lowest], f"hybrid_threshold_{threshold}_gap_{min_gap}"
        return [], f"hybrid_no_removal_lowest_{lowest_trust:.3f}_gap_{gap:.3f}"

    raise ValueError(f"Unknown removal policy: {policy}")


def empty_history(agent_ids: list[int]) -> dict[int, dict[str, float]]:
    return {agent_id: defaultdict(float) for agent_id in agent_ids}


def update_history(history: dict[int, dict[str, float]], agent_correctness: dict[int, int]) -> None:
    for agent_id, correct in agent_correctness.items():
        history.setdefault(agent_id, defaultdict(float))
        history[agent_id]["attempts"] += 1.0
        history[agent_id]["correct"] += float(correct)