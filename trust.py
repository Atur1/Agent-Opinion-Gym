import numpy as np
from collections import Counter


def compute_trust(opinion_matrix, active_agents):
    trust = {}

    for j in active_agents:
        scores = []
        for i in active_agents:
            if i != j:
                scores.append(opinion_matrix.get(i, {}).get(j, 0))

        trust[j] = np.mean(scores) if scores else 0

    return trust


def majority_vote(outputs):
    if not outputs:
        return ""
    answers = [o["answer"] for o in outputs]
    return Counter(answers).most_common(1)[0][0]
