"""Plot utilities for improved experiment_summary.csv and agent_trace.csv outputs."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def _ensure_dir(path: str | Path) -> Path:
    out = Path(path)
    out.mkdir(parents=True, exist_ok=True)
    return out


def plot_accuracy_comparison(df_summary: pd.DataFrame, output_dir: str | Path = "outputs/plots") -> Path:
    out = _ensure_dir(output_dir)
    values = df_summary.groupby("condition")["final_correct"].mean().sort_index()
    plt.figure(figsize=(9, 5))
    plt.bar(values.index.astype(str), values.values)
    plt.title("Final Accuracy by Condition")
    plt.ylabel("Accuracy")
    plt.xlabel("Condition")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    path = out / "accuracy_by_condition.png"
    plt.savefig(path, dpi=200)
    plt.close()
    return path


def plot_accuracy_by_type(df_summary: pd.DataFrame, output_dir: str | Path = "outputs/plots") -> Path:
    out = _ensure_dir(output_dir)
    pivot = df_summary.pivot_table(index="puzzle_type", columns="condition", values="final_correct", aggfunc="mean")
    pivot.plot(kind="bar", figsize=(9, 5))
    plt.title("Accuracy by Puzzle Type")
    plt.ylabel("Accuracy")
    plt.xlabel("Puzzle Type")
    plt.xticks(rotation=0)
    plt.tight_layout()
    path = out / "accuracy_by_puzzle_type.png"
    plt.savefig(path, dpi=200)
    plt.close()
    return path


def plot_false_removal_rate(df_summary: pd.DataFrame, output_dir: str | Path = "outputs/plots") -> Path:
    out = _ensure_dir(output_dir)
    removable = df_summary[df_summary["removal_policy"] != "none"]
    values = removable.groupby("condition")["false_removal"].mean().sort_index()
    plt.figure(figsize=(9, 5))
    plt.bar(values.index.astype(str), values.values)
    plt.title("False Removal Rate by Pruning Condition")
    plt.ylabel("False Removal Rate")
    plt.xlabel("Condition")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    path = out / "false_removal_rate.png"
    plt.savefig(path, dpi=200)
    plt.close()
    return path


def plot_active_agents(df_summary: pd.DataFrame, output_dir: str | Path = "outputs/plots") -> Path:
    out = _ensure_dir(output_dir)
    pivot = df_summary.pivot_table(index="condition", values="num_active_agents", aggfunc="mean")
    plt.figure(figsize=(9, 5))
    plt.bar(pivot.index.astype(str), pivot["num_active_agents"].values)
    plt.title("Average Number of Active Agents After Pruning")
    plt.ylabel("Active Agents")
    plt.xlabel("Condition")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    path = out / "active_agents.png"
    plt.savefig(path, dpi=200)
    plt.close()
    return path


def run_all_plots(summary_csv: str = "experiment_summary.csv", output_dir: str = "outputs/plots") -> list[Path]:
    df_summary = pd.read_csv(summary_csv)
    return [
        plot_accuracy_comparison(df_summary, output_dir),
        plot_accuracy_by_type(df_summary, output_dir),
        plot_false_removal_rate(df_summary, output_dir),
        plot_active_agents(df_summary, output_dir),
    ]