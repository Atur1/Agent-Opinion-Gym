"""Main experiment runner for the improved Agent-Opinion-Gym research prototype."""

from __future__ import annotations

import argparse
import json
import os
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from disagreements import build_agents
from evaluation import is_correct_answer, normalize_answer
from puzzle import generate_puzzles
from setup import MODEL
from trust import compute_trust, majority_vote, select_agents_to_remove, update_history


@dataclass
class ExperimentConfig:
    condition: str = "threshold_0.50"
    model: str = MODEL
    trust_method: str = "confidence_weighted"
    removal_policy: str = "threshold"
    trust_threshold: float | None = 0.5
    min_trust_gap: float = 0.15
    verbose: bool = False
    use_cache: bool = True
    output_dir: str = "outputs"


def _json_dumps(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, sort_keys=True)


def _agent_correctness(outputs: list[dict[str, Any]], puzzle: dict[str, Any]) -> dict[int, int]:
    return {
        int(out["agent_id"]): int(
            is_correct_answer(
                out.get("answer"),
                puzzle.get("answer"),
                answer_type=puzzle.get("answer_type", "text"),
                aliases=puzzle.get("aliases", []),
            )
        )
        for out in outputs
    }


def display_outputs(stage: str, outputs: list[dict[str, Any]]) -> None:
    print(f"  {stage}:")
    for out in outputs:
        answer = normalize_answer(out.get("answer", ""))
        reasoning = out.get("reasoning", "")
        print(f"    Agent {out['agent_id']} ({out.get('role', 'agent')}): {answer}")
        print(f"      Reasoning: {reasoning}")


def run_experiment(config: ExperimentConfig, history: dict[int, dict[str, float]] | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    puzzles = generate_puzzles()
    summary_rows: list[dict[str, Any]] = []
    trace_rows: list[dict[str, Any]] = []
    history = history if history is not None else {}

    for pid, puzzle in enumerate(puzzles, start=1):
        agents = build_agents(model=config.model, use_cache=config.use_cache)
        agent_by_id = {a.id: a for a in agents}
        active_agents = list(agent_by_id.keys())
        started = time.time()

        if config.verbose:
            print(f"\n=== Puzzle {pid}/{len(puzzles)} | {puzzle['type'].upper()} | {config.condition} ===")
            print(f"Question: {puzzle['question']}")

        r1 = [a.solve(puzzle) for a in agents]
        if config.verbose:
            display_outputs("Round 1 answers", r1)

        r2: list[dict[str, Any]] = []
        opinion_matrix: dict[int, dict[int, Any]] = {}
        for a in agents:
            peers = [o for o in r1 if o["agent_id"] != a.id]
            out = a.solve(puzzle, peers)
            r2.append(out)
            opinion_matrix[a.id] = a.evaluate_peers(peers, puzzle)

        if config.verbose:
            display_outputs("Round 2 answers", r2)
            print("  Peer evaluations:")
            for agent_id, opinions in opinion_matrix.items():
                mean_score = sum(v.get("score", 0.0) for v in opinions.values()) / max(1, len(opinions))
                print(f"    Agent {agent_id} mean peer score given: {mean_score:.3f}")

        trust = compute_trust(
            opinion_matrix,
            list(agent_by_id.keys()),
            method=config.trust_method,
            history=history,
        )
        removed_agents, removal_reason = select_agents_to_remove(
            trust,
            active_agents,
            policy=config.removal_policy,
            threshold=config.trust_threshold,
            min_gap=config.min_trust_gap,
        )
        for removed in removed_agents:
            if removed in active_agents:
                active_agents.remove(removed)

        if config.verbose:
            print(f"  Trust scores: {trust}")
            print(f"  Removed agents: {removed_agents} ({removal_reason})")

        r3: list[dict[str, Any]] = []
        for a in agents:
            if a.id not in active_agents:
                continue
            peers = [o for o in r2 if o["agent_id"] in active_agents and o["agent_id"] != a.id]
            r3.append(a.solve(puzzle, peers))

        if config.verbose:
            display_outputs("Round 3 answers", r3)

        final = majority_vote(r3)
        final_reasoning = next(
            (o.get("reasoning", "") for o in r3 if normalize_answer(o.get("answer", "")) == normalize_answer(final)),
            "",
        )
        final_correct = int(
            is_correct_answer(
                final,
                puzzle["answer"],
                answer_type=puzzle.get("answer_type", "text"),
                aliases=puzzle.get("aliases", []),
            )
        )
        agreement_level = float(
            sum(normalize_answer(o.get("answer", "")) == normalize_answer(final) for o in r3) / len(r3)
        ) if r3 else 0.0

        round2_correctness = _agent_correctness(r2, puzzle)
        update_history(history, round2_correctness)

        removed_agents_details = []
        for removed in removed_agents:
            removed_output = next((o for o in r2 if o["agent_id"] == removed), None)
            removed_agents_details.append(
                {
                    "agent_id": removed,
                    "correct": round2_correctness.get(removed),
                    "answer": removed_output.get("answer") if removed_output else None,
                    "reasoning": removed_output.get("reasoning", "") if removed_output else None,
                    "trust": trust.get(removed),
                }
            )

        false_removal = int(any(item.get("correct") == 1 for item in removed_agents_details))
        elapsed = time.time() - started

        summary_rows.append(
            {
                "condition": config.condition,
                "model": config.model,
                "trust_method": config.trust_method,
                "removal_policy": config.removal_policy,
                "trust_threshold": config.trust_threshold,
                "min_trust_gap": config.min_trust_gap,
                "puzzle_id": pid,
                "puzzle_type": puzzle["type"],
                "answer_type": puzzle.get("answer_type", "text"),
                "question": puzzle["question"],
                "true_answer": puzzle["answer"],
                "final_answer": final,
                "normalized_final_answer": normalize_answer(final),
                "final_reasoning": final_reasoning,
                "final_correct": final_correct,
                "agreement_level": agreement_level,
                "num_active_agents": len(active_agents),
                "removed_agents": _json_dumps(removed_agents_details),
                "removal_reason": removal_reason,
                "false_removal": false_removal,
                "round1_majority": majority_vote(r1),
                "round2_majority": majority_vote(r2),
                "round3_majority": final,
                "latency_seconds": elapsed,
            }
        )

        peer_scores_received: dict[int, dict[int, Any]] = {j: {} for j in agent_by_id.keys()}
        for judge_id, votes in opinion_matrix.items():
            for judged_id, vote in votes.items():
                peer_scores_received[judged_id][judge_id] = vote

        for round_number, outputs, peer_context_used in [(1, r1, 0), (2, r2, 1), (3, r3, 1)]:
            for out in outputs:
                agent_meta = agent_by_id[out["agent_id"]]
                trace_rows.append(
                    {
                        "condition": config.condition,
                        "model": config.model,
                        "trust_method": config.trust_method,
                        "removal_policy": config.removal_policy,
                        "trust_threshold": config.trust_threshold,
                        "puzzle_id": pid,
                        "puzzle_type": puzzle["type"],
                        "answer_type": puzzle.get("answer_type", "text"),
                        "agent_id": out["agent_id"],
                        "round": round_number,
                        "answer": out.get("answer", ""),
                        "reasoning": out.get("reasoning", ""),
                        "normalized_answer": normalize_answer(out.get("answer", "")),
                        "is_correct": int(
                            is_correct_answer(
                                out.get("answer"),
                                puzzle["answer"],
                                answer_type=puzzle.get("answer_type", "text"),
                                aliases=puzzle.get("aliases", []),
                            )
                        ),
                        "peer_context_used": peer_context_used,
                        "active_in_round3": int(out["agent_id"] in active_agents),
                        "trust_score": trust.get(out["agent_id"]),
                        "was_removed": int(out["agent_id"] in removed_agents),
                        "peer_scores_given": _json_dumps(opinion_matrix.get(out["agent_id"], {})) if round_number == 2 else None,
                        "peer_scores_received": _json_dumps(peer_scores_received.get(out["agent_id"], {})) if round_number == 2 else None,
                        "style_prompt": agent_meta.style_prompt,
                        "role": agent_meta.role,
                        "temperature": agent_meta.temperature,
                    }
                )

    return pd.DataFrame(summary_rows), pd.DataFrame(trace_rows)


def summarize_results(df_summary: pd.DataFrame) -> str:
    lines: list[str] = []
    lines.append("=== SUMMARY ===")
    lines.append(str(df_summary.groupby("condition")["final_correct"].mean()))
    lines.append("")
    lines.append("=== BY CONDITION AND PUZZLE TYPE ===")
    lines.append(str(df_summary.groupby(["condition", "puzzle_type"])["final_correct"].mean()))
    lines.append("")
    lines.append("=== FALSE REMOVAL RATE ===")
    removable = df_summary[df_summary["removal_policy"] != "none"]
    if not removable.empty:
        lines.append(str(removable.groupby("condition")["false_removal"].mean()))
    else:
        lines.append("No pruning conditions were run.")
    lines.append("")
    lines.append("=== AVERAGE ACTIVE AGENTS ===")
    lines.append(str(df_summary.groupby("condition")["num_active_agents"].mean()))
    summary_text = "\n".join(lines)
    print(summary_text)
    return summary_text


def default_conditions(model: str, output_dir: str, verbose: bool, use_cache: bool) -> list[ExperimentConfig]:
    return [
        ExperimentConfig(
            condition="baseline",
            model=model,
            trust_method="confidence_weighted",
            removal_policy="none",
            trust_threshold=None,
            output_dir=output_dir,
            verbose=verbose,
            use_cache=use_cache,
        ),
        ExperimentConfig(
            condition="lowest_trust_original_mvp",
            model=model,
            trust_method="mean",
            removal_policy="lowest",
            trust_threshold=None,
            output_dir=output_dir,
            verbose=verbose,
            use_cache=use_cache,
        ),
        ExperimentConfig(
            condition="threshold_0.50",
            model=model,
            trust_method="confidence_weighted",
            removal_policy="threshold",
            trust_threshold=0.5,
            output_dir=output_dir,
            verbose=verbose,
            use_cache=use_cache,
        ),
        ExperimentConfig(
            condition="hybrid_0.50_gap_0.15",
            model=model,
            trust_method="historical",
            removal_policy="hybrid",
            trust_threshold=0.5,
            min_trust_gap=0.15,
            output_dir=output_dir,
            verbose=verbose,
            use_cache=use_cache,
        ),
    ]


def run_all(
    thresholds: list[float] | None = None,
    verbose: bool = False,
    model: str = MODEL,
    output_dir: str = "outputs",
    use_cache: bool = True,
) -> None:
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = Path(output_dir) / f"run_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=True)

    conditions = default_conditions(model=model, output_dir=output_dir, verbose=verbose, use_cache=use_cache)
    for t in thresholds or []:
        conditions.append(
            ExperimentConfig(
                condition=f"threshold_{t:.2f}",
                model=model,
                trust_method="confidence_weighted",
                removal_policy="threshold",
                trust_threshold=t,
                output_dir=output_dir,
                verbose=verbose,
                use_cache=use_cache,
            )
        )

    summary_frames: list[pd.DataFrame] = []
    trace_frames: list[pd.DataFrame] = []

    for condition in conditions:
        # Historical trust should be learned within each condition, not shared between conditions.
        history: dict[int, dict[str, float]] = {}
        df_summary, df_trace = run_experiment(condition, history=history)
        summary_frames.append(df_summary)
        trace_frames.append(df_trace)

    df_summary = pd.concat(summary_frames, ignore_index=True)
    df_trace = pd.concat(trace_frames, ignore_index=True)
    summary_text = summarize_results(df_summary)

    df_summary.to_csv(run_dir / "experiment_summary.csv", index=False)
    df_trace.to_csv(run_dir / "agent_trace.csv", index=False)
    with open(run_dir / "summary.txt", "w", encoding="utf-8") as f:
        f.write(summary_text)
    with open(run_dir / "config.json", "w", encoding="utf-8") as f:
        json.dump([asdict(condition) for condition in conditions], f, indent=2)

    # Backwards-compatible copies in the current working directory.
    df_summary.to_csv("experiment_summary.csv", index=False)
    df_trace.to_csv("agent_trace.csv", index=False)
    with open("summary.txt", "w", encoding="utf-8") as f:
        f.write(summary_text)

    print(f"\nSaved run outputs to {run_dir}")
    print("Also wrote experiment_summary.csv, agent_trace.csv, and summary.txt in the current directory.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the improved Agent-Opinion-Gym experiment.")
    parser.add_argument("--verbose", action="store_true", help="Show realtime progress during execution")
    parser.add_argument("--model", default=os.getenv("AOG_MODEL", MODEL), help="Model used by all agents unless changed in disagreements.py")
    parser.add_argument("--output-dir", default="outputs", help="Directory for timestamped run outputs")
    parser.add_argument("--no-cache", action="store_true", help="Disable in-memory response caching")
    parser.add_argument(
        "--trust-thresholds",
        default="",
        help="Comma-separated additional trust threshold values to test, e.g. 0.25,0.6,0.75",
    )
    args = parser.parse_args()

    thresholds: list[float] = []
    if args.trust_thresholds.strip():
        thresholds = [float(t.strip()) for t in args.trust_thresholds.split(",") if t.strip()]

    run_all(
        thresholds=thresholds,
        verbose=args.verbose,
        model=args.model,
        output_dir=args.output_dir,
        use_cache=not args.no_cache,
    )
