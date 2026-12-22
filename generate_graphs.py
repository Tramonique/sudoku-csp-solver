
# AI-assisted graph generation using ChatGPT.

import matplotlib

# Generate image files without requiring a GUI window
matplotlib.use("Agg")

import matplotlib.pyplot as plt

from analyse_results import (
    ANALYSIS_DIR,
    ALGORITHM_FILES,
    DIFFICULTIES,
    load_all_results,
    validate_results,
    assign_puzzle_numbers,
    analyse_overall,
    analyse_by_difficulty,
    compare_puzzles,
    summarise_comparisons
)


GRAPHS_DIR = ANALYSIS_DIR / "graphs"

ALGORITHM_LABELS = {
    "Backtracking": "Backtracking",
    "MRV": "MRV",
    "MRV + Forward Checking": "MRV + FC"
}

ALGORITHM_COLOURS = {
    "Backtracking": "#4C78A8",
    "MRV": "#F28E2B",
    "MRV + Forward Checking": "#59A14F"
}


def save_graph(fig, filename):
    GRAPHS_DIR.mkdir(parents=True, exist_ok=True)

    filepath = GRAPHS_DIR / filename

    fig.tight_layout()

    fig.savefig(
        filepath,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"[CREATED] {filename}")


def graph_execution_time(difficulty_summary):
    fig, ax = plt.subplots(figsize=(9, 5))

    difficulties = [
        difficulty.capitalize()
        for difficulty in DIFFICULTIES
    ]

    for algorithm in ALGORITHM_FILES:

        values = [
            difficulty_summary[difficulty][algorithm]
            ["statistics"]["execution_time"]["mean"]
            for difficulty in DIFFICULTIES
        ]

        ax.plot(
            difficulties,
            values,
            marker="o",
            linewidth=2,
            label=ALGORITHM_LABELS[algorithm],
            color=ALGORITHM_COLOURS[algorithm]
        )

        for difficulty, value in zip(difficulties, values):
            ax.annotate(
                f"{value:.2f}",
                (difficulty, value),
                textcoords="offset points",
                xytext=(0, 8),
                ha="center",
                fontsize=8
            )

    ax.set_title("Average Execution Time by Difficulty")
    ax.set_xlabel("Puzzle Difficulty")
    ax.set_ylabel("Mean Execution Time (ms)")
    ax.set_ylim(bottom=0)
    ax.margins(y=0.15)

    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    save_graph(fig, "01_execution_time_by_difficulty.png")


def graph_recursive_calls(difficulty_summary):
    fig, ax = plt.subplots(figsize=(10, 6))

    positions = list(range(len(DIFFICULTIES)))
    width = 0.25

    for index, algorithm in enumerate(ALGORITHM_FILES):

        values = [
            difficulty_summary[difficulty][algorithm]
            ["statistics"]["recursive_calls"]["mean"]
            for difficulty in DIFFICULTIES
        ]

        bar_positions = [
            position + (index - 1) * width
            for position in positions
        ]

        bars = ax.bar(
            bar_positions,
            values,
            width=width,
            label=ALGORITHM_LABELS[algorithm],
            color=ALGORITHM_COLOURS[algorithm]
        )

        ax.bar_label(
            bars,
            labels=[f"{value:,.0f}" for value in values],
            padding=3,
            fontsize=8
        )

    ax.set_title("Average Recursive Calls by Difficulty")
    ax.set_xlabel("Puzzle Difficulty")
    ax.set_ylabel("Mean Recursive Calls (Log Scale)")

    ax.set_xticks(positions)

    ax.set_xticklabels([
        difficulty.capitalize()
        for difficulty in DIFFICULTIES
    ])

    ax.set_yscale("log")
    ax.margins(y=0.15)

    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    save_graph(fig, "02_recursive_calls_by_difficulty.png")


def graph_mrv_vs_forward_checking(overall_summary):
    fig, ax = plt.subplots(figsize=(9, 5))

    metrics = [
        "recursive_calls",
        "assignments",
        "backtracks"
    ]

    labels = [
        "Recursive Calls",
        "Assignments",
        "Backtracks"
    ]

    algorithms = [
        "MRV",
        "MRV + Forward Checking"
    ]

    positions = list(range(len(metrics)))
    width = 0.35

    for index, algorithm in enumerate(algorithms):

        values = [
            overall_summary[algorithm]
            ["statistics"][metric]["mean"]
            for metric in metrics
        ]

        bar_positions = [
            position + (index - 0.5) * width
            for position in positions
        ]

        bars = ax.bar(
            bar_positions,
            values,
            width=width,
            label=ALGORITHM_LABELS[algorithm],
            color=ALGORITHM_COLOURS[algorithm]
        )

        ax.bar_label(
            bars,
            labels=[f"{value:.2f}" for value in values],
            padding=4,
            fontsize=9
        )

    ax.set_title("MRV vs. MRV + Forward Checking")
    ax.set_ylabel("Mean Operation Count")

    ax.set_xticks(positions)
    ax.set_xticklabels(labels)

    ax.set_ylim(bottom=0)
    ax.margins(y=0.15)

    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    save_graph(fig, "03_mrv_vs_forward_checking.png")


def graph_forward_checking_reduction(difficulty_summary):
    fig, ax = plt.subplots(figsize=(9, 5))

    reductions = []

    for difficulty in DIFFICULTIES:

        mrv_calls = (
            difficulty_summary[difficulty]["MRV"]
            ["statistics"]["recursive_calls"]["mean"]
        )

        fc_calls = (
            difficulty_summary[difficulty]
            ["MRV + Forward Checking"]
            ["statistics"]["recursive_calls"]["mean"]
        )

        reductions.append(mrv_calls - fc_calls)

    difficulties = [
        difficulty.capitalize()
        for difficulty in DIFFICULTIES
    ]

    bars = ax.bar(
        difficulties,
        reductions,
        color=ALGORITHM_COLOURS["MRV + Forward Checking"]
    )

    ax.bar_label(
        bars,
        labels=[
            f"{value:.2f}"
            for value in reductions
        ],
        padding=4
    )

    ax.set_title(
        "Recursive Calls Avoided by Forward Checking"
    )

    ax.set_xlabel("Puzzle Difficulty")
    ax.set_ylabel("Mean MRV Calls Minus Mean FC Calls")

    ax.margins(y=0.15)
    ax.grid(axis="y", alpha=0.3)

    save_graph(fig, "04_forward_checking_call_reduction.png")


def graph_execution_time_comparisons(comparison_summary):
    fig, ax = plt.subplots(figsize=(10, 5))

    labels = []
    improved = []
    equal = []
    worse = []

    for (reference, target), summary in comparison_summary.items():

        if summary["comparable_puzzles"] == 0:
            continue

        labels.append(
            f"{ALGORITHM_LABELS[reference]} to "
            f"{ALGORITHM_LABELS[target]}"
        )

        stats = summary["metrics"]["execution_time"]

        improved.append(stats["improved"])
        equal.append(stats["equal"])
        worse.append(stats["worse"])

    positions = list(range(len(labels)))

    improved_bars = ax.barh(
        positions,
        improved,
        label="Target Faster",
        color="#59A14F"
    )

    equal_bars = ax.barh(
        positions,
        equal,
        left=improved,
        label="Equal",
        color="#BAB0AC"
    )

    worse_bars = ax.barh(
        positions,
        worse,
        left=[
            i + e for i, e in zip(improved, equal)
        ],
        label="Target Slower",
        color="#E15759"
    )

    for bars in [improved_bars, equal_bars, worse_bars]:

        ax.bar_label(
            bars,
            labels=[
                str(int(bar.get_width()))
                if bar.get_width() >= 5
                else ""
                for bar in bars
            ],
            label_type="center",
            fontsize=10
        )

    ax.set_yticks(positions)
    ax.set_yticklabels(labels)

    ax.set_title("Execution Time Comparison Frequency")
    ax.set_xlabel("Number of Puzzles")

    ax.invert_yaxis()
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.25),
              ncol=3)

    ax.grid(axis="x", alpha=0.2)

    save_graph(fig, "05_execution_time_comparisons.png")



def main():
    print("\nGENERATING PERFORMANCE GRAPHS")
    print("=" * 60)

    # Load and validate the existing benchmark results
    all_results = load_all_results()

    indexed_results = validate_results(all_results)

    assign_puzzle_numbers(indexed_results)

    # Reuse existing analysis functions
    overall_summary = analyse_overall(all_results)

    difficulty_summary = analyse_by_difficulty(all_results)

    comparisons = compare_puzzles(indexed_results)

    comparison_summary = summarise_comparisons(comparisons)

    print("\nGENERATING IMAGE FILES")
    print("-" * 60)

    # Generate all five graphs
    graph_execution_time(difficulty_summary)

    graph_recursive_calls(difficulty_summary)

    graph_mrv_vs_forward_checking(overall_summary)

    graph_forward_checking_reduction(difficulty_summary)

    graph_execution_time_comparisons(comparison_summary)

    print("\nGRAPH GENERATION COMPLETE")
    print(f"Output directory: {GRAPHS_DIR}")


if __name__ == "__main__":
    main()
