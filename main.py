import argparse
import json
import pandas as pd
from puzzle import generate_puzzles
from disagreements import build_agents
from trust import compute_trust, majority_vote
from evaluation import normalize_answer


def display_outputs(stage, outputs):
    print(f"  {stage}:")
    for out in outputs:
        answer = normalize_answer(out["answer"])
        reasoning = out.get("reasoning", "")
        print(f"    Agent {out['agent_id']}: {answer}")
        print(f"      Reasoning: {reasoning}")


def run_experiment(remove_agent=True, condition="mvp", verbose=False):
    puzzles = generate_puzzles()
    summary_rows = []
    trace_rows = []

    for pid, puzzle in enumerate(puzzles, start=1):
        agents = build_agents()
        active_agents = list(range(5))
        if verbose:
            print(f"\n=== Puzzle {pid}/{len(puzzles)} | {puzzle['type'].upper()} ===")
            print(f"Question: {puzzle['question']}")

        r1 = [a.solve(puzzle) for a in agents]
        if verbose:
            display_outputs("Round 1 answers", r1)

        r2 = []
        opinion_matrix = {}

        for a in agents:
            peers = [o for o in r1 if o["agent_id"] != a.id]
            out = a.solve(puzzle, peers)
            r2.append(out)
            opinion_matrix[a.id] = a.evaluate_peers(peers, puzzle)

        if verbose:
            display_outputs("Round 2 answers", r2)
            print("  Peer evaluations:")
            for agent_id, opinions in opinion_matrix.items():
                score = sum(opinions.values())
                total = len(opinions)
                print(f"    Agent {agent_id} rated peers correct {score}/{total}")

        trust = compute_trust(opinion_matrix, list(range(len(agents))))
        removed = None
        removed_correct = None
        if remove_agent:
            removed = min(trust, key=trust.get)
            active_agents.remove(removed)
            removed_output = next((o for o in r2 if o["agent_id"] == removed), None)
            if removed_output is not None:
                removed_correct = int(normalize_answer(removed_output["answer"]) == normalize_answer(puzzle["answer"]))
            if verbose:
                print(f"  Removed agent: {removed} (trust={trust[removed]:.3f})")
        else:
            if verbose:
                print("  No agent removal in baseline mode")

        r3 = []
        for a in agents:
            if a.id not in active_agents:
                continue
            peers = [o for o in r2 if o["agent_id"] in active_agents and o["agent_id"] != a.id]
            r3.append(a.solve(puzzle, peers))

        if verbose:
            display_outputs("Round 3 answers", r3)

        final = majority_vote(r3)
        final_reasoning = ""
        for o in r3:
            if normalize_answer(o["answer"]) == normalize_answer(final):
                final_reasoning = o.get("reasoning", "")
                break

        correct = int(normalize_answer(final) == normalize_answer(puzzle["answer"]))
        agreement_level = float(sum(normalize_answer(o["answer"]) == normalize_answer(final) for o in r3) / len(r3))

        if verbose:
            print(f"  Final majority answer: {normalize_answer(final)}")
            print(f"  Final reasoning: {final_reasoning}")
            print(f"  Correct: {correct}")
            print("  " + "-" * 40)

        round1_majority = majority_vote(r1)
        round2_majority = majority_vote(r2)

        removed_answer = None
        removed_reasoning = None
        removed_trust = None
        if removed is not None:
            removed_output = next((o for o in r2 if o["agent_id"] == removed), None)
            if removed_output is not None:
                removed_answer = removed_output["answer"]
                removed_reasoning = removed_output.get("reasoning", "")
            removed_trust = trust.get(removed, None)

        summary_rows.append({
            "condition": condition,
            "puzzle_id": pid,
            "puzzle_type": puzzle["type"],
            "question": puzzle["question"],
            "true_answer": puzzle["answer"],
            "final_answer": final,
            "final_reasoning": final_reasoning,
            "final_correct": correct,
            "agreement_level": agreement_level,
            "num_active_agents": len(active_agents),
            "removed_agent": removed,
            "removed_agent_correct": removed_correct,
            "removed_agent_answer": removed_answer,
            "removed_agent_reasoning": removed_reasoning,
            "removed_agent_trust": removed_trust,
            "round1_majority": round1_majority,
            "round2_majority": round2_majority,
        })

        peer_scores_received = {j: {} for j in range(len(agents))}
        for i, votes in opinion_matrix.items():
            for j, score in votes.items():
                peer_scores_received[j][i] = score

        for out in r1:
            trace_rows.append({
                "condition": condition,
                "puzzle_id": pid,
                "puzzle_type": puzzle["type"],
                "agent_id": out["agent_id"],
                "round": 1,
                "answer": out["answer"],
                "reasoning": out.get("reasoning", ""),
                "normalized_answer": normalize_answer(out["answer"]),
                "is_correct": int(normalize_answer(out["answer"]) == normalize_answer(puzzle["answer"])),
                "peer_context_used": 0,
                "active_in_round3": int(out["agent_id"] in active_agents),
                "trust_score": trust.get(out["agent_id"]),
                "was_removed": int(out["agent_id"] == removed) if removed is not None else 0,
                "peer_scores_given": None,
                "peer_scores_received": None,
            })

        for out in r2:
            trace_rows.append({
                "condition": condition,
                "puzzle_id": pid,
                "puzzle_type": puzzle["type"],
                "agent_id": out["agent_id"],
                "round": 2,
                "answer": out["answer"],
                "reasoning": out.get("reasoning", ""),
                "normalized_answer": normalize_answer(out["answer"]),
                "is_correct": int(normalize_answer(out["answer"]) == normalize_answer(puzzle["answer"])),
                "peer_context_used": 1,
                "active_in_round3": int(out["agent_id"] in active_agents),
                "trust_score": trust.get(out["agent_id"]),
                "was_removed": int(out["agent_id"] == removed) if removed is not None else 0,
                "peer_scores_given": json.dumps(opinion_matrix.get(out["agent_id"], {})),
                "peer_scores_received": json.dumps(peer_scores_received.get(out["agent_id"], {})),
            })

        for out in r3:
            trace_rows.append({
                "condition": condition,
                "puzzle_id": pid,
                "puzzle_type": puzzle["type"],
                "agent_id": out["agent_id"],
                "round": 3,
                "answer": out["answer"],
                "reasoning": out.get("reasoning", ""),
                "normalized_answer": normalize_answer(out["answer"]),
                "is_correct": int(normalize_answer(out["answer"]) == normalize_answer(puzzle["answer"])),
                "peer_context_used": 1,
                "active_in_round3": 1,
                "trust_score": trust.get(out["agent_id"]),
                "was_removed": 0,
                "peer_scores_given": None,
                "peer_scores_received": None,
            })

    return pd.DataFrame(summary_rows), pd.DataFrame(trace_rows)


def summarize_results(df_mvp, df_base):
    lines = []
    lines.append("=== SUMMARY ===")
    lines.append(f"MVP accuracy: {df_mvp['final_correct'].mean():.3f}")
    lines.append(f"Baseline accuracy: {df_base['final_correct'].mean():.3f}")
    lines.append(f"Accuracy delta: {df_mvp['final_correct'].mean() - df_base['final_correct'].mean():.3f}")
    lines.append("")
    lines.append("=== BY PUZZLE TYPE ===")
    lines.append(str(df_mvp.groupby("puzzle_type")["final_correct"].mean().rename("MVP")))
    lines.append(str(df_base.groupby("puzzle_type")["final_correct"].mean().rename("Baseline")))

    false_removal = df_mvp[(df_mvp["removed_agent"].notna()) & (df_mvp["removed_agent_correct"] == 1)]
    false_removal_rate = len(false_removal) / len(df_mvp)
    lines.append("")
    lines.append(f"False removal rate: {false_removal_rate:.3f}")
    lines.append(f"Average agreement level: {df_mvp['agreement_level'].mean():.3f}")
    lines.append("")

    summary_text = "\n".join(lines)
    print(summary_text)
    return summary_text


def run_all(verbose=False):
    df_mvp, trace_mvp = run_experiment(remove_agent=True, condition="mvp", verbose=verbose)
    df_base, trace_base = run_experiment(remove_agent=False, condition="baseline", verbose=verbose)

    df_summary = pd.concat([df_mvp, df_base], ignore_index=True)
    df_trace = pd.concat([trace_mvp, trace_base], ignore_index=True)

    summary_text = summarize_results(df_mvp, df_base)
    df_summary.to_csv("experiment_summary.csv", index=False)
    df_trace.to_csv("agent_trace.csv", index=False)
    with open("summary.txt", "w", encoding="utf-8") as f:
        f.write(summary_text)
    print("\nSaved results to experiment_summary.csv, agent_trace.csv, and summary.txt")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Agent-Opinion-Gym experiment.")
    parser.add_argument("--verbose", action="store_true", help="Show realtime progress during execution")
    args = parser.parse_args()
    run_all(verbose=args.verbose)
