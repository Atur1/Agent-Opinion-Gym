from trust import compute_trust, majority_vote, select_agents_to_remove


def test_confidence_weighted_trust():
    opinions = {
        0: {1: {"score": 1.0, "confidence": 0.5}, 2: {"score": 0.0, "confidence": 1.0}},
        1: {0: {"score": 1.0, "confidence": 1.0}, 2: {"score": 0.5, "confidence": 0.5}},
        2: {0: {"score": 0.5, "confidence": 1.0}, 1: {"score": 1.0, "confidence": 1.0}},
    }
    trust = compute_trust(opinions, [0, 1, 2], method="confidence_weighted")
    assert 0 <= trust[0] <= 1
    assert 0 <= trust[1] <= 1
    assert 0 <= trust[2] <= 1
    assert trust[2] < trust[1]


def test_threshold_policy_does_not_force_removal_when_trust_high():
    removed, reason = select_agents_to_remove({0: 0.9, 1: 0.8, 2: 0.7}, [0, 1, 2], policy="threshold", threshold=0.5)
    assert removed == []
    assert "trust_below" in reason


def test_hybrid_policy_uses_gap():
    removed, _ = select_agents_to_remove({0: 0.2, 1: 0.7, 2: 0.8}, [0, 1, 2], policy="hybrid", threshold=0.5, min_gap=0.15)
    assert removed == [0]
    removed, _ = select_agents_to_remove({0: 0.45, 1: 0.50, 2: 0.55}, [0, 1, 2], policy="hybrid", threshold=0.5, min_gap=0.15)
    assert removed == []


def test_majority_vote_normalizes_answers():
    outputs = [{"answer": "yes"}, {"answer": "YES"}, {"answer": "no"}]
    assert majority_vote(outputs).upper() == "YES"
