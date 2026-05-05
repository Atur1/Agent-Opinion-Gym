import pandas as pd
import matplotlib.pyplot as plt

df_mvp = pd.read_csv("mvp_results.csv")
df_base = pd.read_csv("baseline_results.csv")

def plot_accuracy_comparison(df_mvp, df_base):
    mvp_acc = df_mvp["correct"].mean()
    base_acc = df_base["correct"].mean()

    labels = ["Baseline", "MVP"]
    values = [base_acc, mvp_acc]

    plt.figure()
    plt.bar(labels, values)
    plt.title("Final Accuracy Comparison")
    plt.ylabel("Accuracy")
    plt.xlabel("Method")
    plt.show()

def plot_accuracy_by_type(df_mvp, df_base):
    mvp_group = df_mvp.groupby("type")["correct"].mean()
    base_group = df_base.groupby("type")["correct"].mean()

    labels = mvp_group.index.tolist()

    x = range(len(labels))

    plt.figure()
    plt.bar(x, base_group.values, width=0.4, label="Baseline")
    plt.bar([i + 0.4 for i in x], mvp_group.values, width=0.4, label="MVP")

    plt.xticks([i + 0.2 for i in x], labels)
    plt.title("Accuracy by Puzzle Type")
    plt.ylabel("Accuracy")
    plt.xlabel("Puzzle Type")
    plt.legend()
    plt.show()

def plot_false_removal_rate(df_mvp):
    # Count cases where:
    # - agent was removed
    # - final answer was correct
    false_removals = df_mvp[
        (df_mvp["removed_agent"].notna()) &
        (df_mvp["correct"] == 1)
    ]

    rate = len(false_removals) / len(df_mvp)

    plt.figure()
    plt.bar(["False Removal Rate"], [rate])
    plt.title("False Removal Rate")
    plt.ylabel("Rate")
    plt.show()

def plot_active_agents(df_mvp):
    counts = df_mvp["num_active"].value_counts().sort_index()

    plt.figure()
    plt.bar(counts.index.astype(str), counts.values)
    plt.title("Active Agents After Pruning")
    plt.xlabel("Number of Agents")
    plt.ylabel("Frequency")
    plt.show()

def plot_accuracy_distribution(df_mvp, df_base):
    plt.figure()

    plt.hist(df_base["correct"], bins=2, alpha=0.5, label="Baseline")
    plt.hist(df_mvp["correct"], bins=2, alpha=0.5, label="MVP")

    plt.title("Accuracy Distribution")
    plt.xlabel("Correct (1) / Incorrect (0)")
    plt.ylabel("Frequency")
    plt.legend()
    plt.show()


def run_all_plots():
    plot_accuracy_comparison(df_mvp, df_base)
    plot_accuracy_by_type(df_mvp, df_base)
    plot_false_removal_rate(df_mvp)
    plot_active_agents(df_mvp)
    plot_accuracy_distribution(df_mvp, df_base)