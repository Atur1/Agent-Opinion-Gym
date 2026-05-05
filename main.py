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


def run_experiment(remove_agent=True, condition="mvp", trust_threshold=None, verbose=False):
    puzzles = generate_puzzles()
    summary_rows = []
    trace_rows = []

    for pid, puzzle in enumerate(puzzles, start=1):
        agents = build_agents()
        agent_by_id = {a.id: a for a in agents}
        active_agents = list(agent_by_id.keys())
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

        trust = compute_trust(opinion_matrix, list(agent_by_id.keys()))
        removed_agents = []
        if remove_agent:
            if trust_threshold is None:
                removed_agents = [min(trust, key=trust.get)]
            else:
                removed_agents = [j for j, t in trust.items() if t < trust_threshold]
                if len(removed_agents) >= len(active_agents):
                    highest = max(trust, key=trust.get)
                    removed_agents = [j for j in active_agents if j != highest]
            for removed in removed_agents:
                if removed in active_agents:
                    active_agents.remove(removed)
            if verbose:
                if removed_agents:
                    print(f"  Removed agents: {removed_agents} (threshold={trust_threshold})")
                else:
                    print(f"  No agents removed under threshold {trust_threshold}")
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

        removed_agents_details = []
        for removed in removed_agents:
            removed_output = next((o for o in r2 if o["agent_id"] == removed), None)
            removed_agents_details.append({
                "agent_id": removed,
                "correct": int(normalize_answer(removed_output["answer"]) == normalize_answer(puzzle["answer"])) if removed_output is not None else None,
                "answer": removed_output["answer"] if removed_output is not None else None,
                "reasoning": removed_output.get("reasoning", "") if removed_output is not None else None,
                "trust": trust.get(removed),
            })

        summary_rows.append({
            "condition": condition,
            "trust_threshold": trust_threshold,
            "puzzle_id": pid,
            "puzzle_type": puzzle["type"],
            "question": puzzle["question"],
            "true_answer": puzzle["answer"],
            "final_answer": final,
            "final_reasoning": final_reasoning,
            "final_correct": correct,
            "agreement_level": agreement_level,
            "num_active_agents": len(active_agents),
            "removed_agents": json.dumps(removed_agents_details),
            "round1_majority": majority_vote(r1),
            "round2_majority": majority_vote(r2),
        })

        peer_scores_received = {j: {} for j in agent_by_id.keys()}
        for i, votes in opinion_matrix.items():
            for j, score in votes.items():
                peer_scores_received[j][i] = score

        for out in r1:
            agent_meta = agent_by_id[out["agent_id"]]
            trace_rows.append({
                "condition": condition,
                "trust_threshold": trust_threshold,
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
                "was_removed": int(out["agent_id"] in removed_agents),
                "peer_scores_given": None,
                "peer_scores_received": None,
                "style_prompt": agent_meta.style_prompt,
                "temperature": agent_meta.temperature,
            })

        for out in r2:
            agent_meta = agent_by_id[out["agent_id"]]
            trace_rows.append({
                "condition": condition,
                "trust_threshold": trust_threshold,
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
                "was_removed": int(out["agent_id"] in removed_agents),
                "peer_scores_given": json.dumps(opinion_matrix.get(out["agent_id"], {})),
                "peer_scores_received": json.dumps(peer_scores_received.get(out["agent_id"], {})),
                "style_prompt": agent_meta.style_prompt,
                "temperature": agent_meta.temperature,
            })

        for out in r3:
            agent_meta = agent_by_id[out["agent_id"]]
            trace_rows.append({
                "condition": condition,
                "trust_threshold": trust_threshold,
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
                "style_prompt": agent_meta.style_prompt,
                "temperature": agent_meta.temperature,
            })

    return pd.DataFrame(summary_rows), pd.DataFrame(trace_rows)


def summarize_results(df_summary):
    lines = []
    lines.append("=== SUMMARY ===")
    lines.append(str(df_summary.groupby("condition")["final_correct"].mean()))
    lines.append("")
    lines.append("=== BY CONDITION AND PUZZLE TYPE ===")
    lines.append(str(df_summary.groupby(["condition", "puzzle_type"])["final_correct"].mean()))
    lines.append("")

    for condition, group in df_summary.groupby("condition"):
        if condition == "baseline":
            continue
        false_removal = group[group["removed_agents"].apply(lambda x: any(item.get("correct") for item in (x if isinstance(x, list) else json.loads(x))))]
        false_removal_rate = len(false_removal) / len(group)
        lines.append(f"{condition} false removal rate: {false_removal_rate:.3f}")
    lines.append("")

    avg_active = df_summary.groupby("condition")["num_active_agents"].mean()
    lines.append("Average active agents by condition:")
    lines.append(str(avg_active))
    lines.append("")

    summary_text = "\n".join(lines)
    print(summary_text)
    return summary_text


def run_all(thresholds=None, verbose=False):
    if thresholds is None:
        thresholds = []

    conditions = [
        {"name": "baseline", "remove_agent": False, "threshold": None},
        {"name": "mvp", "remove_agent": True, "threshold": None},
    ]

    for t in thresholds:
        conditions.append({"name": f"threshold_{t}", "remove_agent": True, "threshold": t})

    summary_frames = []
    trace_frames = []

    for condition in conditions:
        df_summary, df_trace = run_experiment(
            remove_agent=condition["remove_agent"],
            condition=condition["name"],
            trust_threshold=condition["threshold"],
            verbose=verbose,
        )
        summary_frames.append(df_summary)
        trace_frames.append(df_trace)

    df_summary = pd.concat(summary_frames, ignore_index=True)
    df_trace = pd.concat(trace_frames, ignore_index=True)

    summary_text = summarize_results(df_summary)
    df_summary.to_csv("experiment_summary.csv", index=False)
    df_trace.to_csv("agent_trace.csv", index=False)
    with open("summary.txt", "w", encoding="utf-8") as f:
        f.write(summary_text)
    print("\nSaved results to experiment_summary.csv, agent_trace.csv, and summary.txt")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Agent-Opinion-Gym experiment.")
    parser.add_argument("--verbose", action="store_true", help="Show realtime progress during execution")
    parser.add_argument(
        "--trust-thresholds",
        default="",
        help="Comma-separated list of trust threshold values to test, e.g. 0.6,0.7,0.8",
    )
    args = parser.parse_args()

    thresholds = []
    if args.trust_thresholds.strip():
        thresholds = [float(t.strip()) for t in args.trust_thresholds.split(",") if t.strip()]

    run_all(thresholds=thresholds, verbose=args.verbose)
