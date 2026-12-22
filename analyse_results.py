
# AI-assisted analysis implementation using ChatGPT.

import csv
from pathlib import Path
from statistics import mean, median
from contextlib import redirect_stdout


# Directory paths
BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
ANALYSIS_DIR = BASE_DIR / "analysis"


# Benchmark result files
ALGORITHM_FILES = {
    "Backtracking": "baseline_backtracking.csv",
    "MRV": "mrv.csv",
    "MRV + Forward Checking": "mrv_forward_checking.csv"
}

METRICS = {
    "execution_time": "Execution Time (ms)",
    "recursive_calls": "Recursive Calls",
    "assignments": "Assignments",
    "backtracks": "Backtracks"
}

DIFFICULTIES = ["easy", "medium", "hard", "diabolical"]

COMPARISONS = [
    ("Backtracking", "MRV"),
    ("Backtracking", "MRV + Forward Checking"),
    ("MRV", "MRV + Forward Checking")
]

#Retrieves results from csv files created by benchmark.py
def load_results(filename):
    results = []

    with open(RESULTS_DIR / filename, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            result = {
                "id": row["id"],
                "difficulty": row["difficulty"],
                "rating": float(row["rating"]),
                "solved": row["solved"] == "True",
                "execution_time": float(row["execution_time"]),
                "recursive_calls": int(row["recursive_calls"]),
                "assignments": int(row["assignments"]),
                "backtracks": int(row["backtracks"])
            }

            results.append(result)

    return results

#Places all the results into a single dictionary for analysis
def load_all_results():
    all_results = {}

    for algorithm, filename in ALGORITHM_FILES.items():
        all_results[algorithm] = load_results(filename)

    return all_results

#Ensures results are valid for analysis
def validate_results(all_results):
    indexed_results = {}

    # Index each algorithm's results using the original puzzle ID
    for algorithm, results in all_results.items():
        indexed_results[algorithm] = {}

        for result in results:
            puzzle_id = result["id"]

            if puzzle_id in indexed_results[algorithm]:
                raise ValueError(
                    f"Duplicate puzzle ID in {algorithm}: {puzzle_id}"
                )

            indexed_results[algorithm][puzzle_id] = result

    # Use Backtracking as the reference dataset
    baseline = indexed_results["Backtracking"]
    baseline_ids = set(baseline.keys())

    # Compare each algorithm against the reference dataset
    for algorithm, results in indexed_results.items():
        if set(results.keys()) != baseline_ids:
            raise ValueError(
                f"Puzzle IDs do not match for {algorithm}"
            )

        for puzzle_id, result in results.items():
            reference = baseline[puzzle_id]

            if result["difficulty"] != reference["difficulty"]:
                raise ValueError(
                    f"Difficulty mismatch for puzzle {puzzle_id}"
                )

            if result["rating"] != reference["rating"]:
                raise ValueError(
                    f"Rating mismatch for puzzle {puzzle_id}"
                )

    print("\nDATA VALIDATION")
    print("-" * 50)
    print("No duplicate puzzle IDs found.")
    print("Puzzle IDs match across all algorithms.")
    print("Puzzle difficulties and ratings match.")
    print(f"Total unique puzzles: {len(baseline_ids)}")

    print("\nSUCCESSFUL SOLUTIONS")

    for algorithm, results in all_results.items():
        solved = sum(1 for result in results if result["solved"])
        print(f"{algorithm:<30} {solved}/{len(results)}")

    return indexed_results

#assigns readable numbers to each puzzle
def assign_puzzle_numbers(indexed_results):
    baseline = indexed_results["Backtracking"]

    # Assign a number to each unique puzzle
    for number, puzzle_id in enumerate(baseline, start=1):

        # Apply the same number across all algorithms
        for algorithm, results in indexed_results.items():
            results[puzzle_id]["puzzle_number"] = number

    print("\nPUZZLE NUMBERING")
    print("-" * 50)
    print(f"Assigned puzzle numbers 1 to {len(baseline)}.")

    # Display the first five puzzles for verification
    print(f"\n{'Number':<10}{'Original ID':<20}{'Difficulty':<15}")
    print("-" * 50)

    for result in list(baseline.values())[:5]:
        print(
            f"{result['puzzle_number']:<10}"
            f"{result['id']:<20}"
            f"{result['difficulty']:<15}"
        )

    # Display the number ranges for each difficulty
    print("\nPUZZLE NUMBER RANGES")
    print("-" * 50)

    difficulties = ["easy", "medium", "hard", "diabolical"]

    for difficulty in difficulties:
        numbers = [
            result["puzzle_number"]
            for result in baseline.values()
            if result["difficulty"] == difficulty
        ]

        if numbers:
            print(
                f"{difficulty.capitalize():<15}"
                f"{min(numbers):>3} - {max(numbers):<3}"
                f" ({len(numbers)} puzzles)"
            )

#Statistical data retrieving and calculations 
def calculate_statistics(results, metric):
    # Extract the values for the selected metric
    values = [result[metric] for result in results]

    # Identify the puzzles with the minimum and maximum values
    min_result = min(results, key=lambda result: result[metric])
    max_result = max(results, key=lambda result: result[metric])

    # Convert execution time from seconds to milliseconds
    scale = 1000 if metric == "execution_time" else 1

    return {
        "mean": mean(values) * scale,
        "median": median(values) * scale,
        "minimum": min(values) * scale,
        "maximum": max(values) * scale,
        "min_puzzle": min_result["puzzle_number"],
        "max_puzzle": max_result["puzzle_number"]
    }

#Uses calculate_statistics to summarise data from results
def analyse_overall(all_results):
    overall_summary = {}

    for algorithm, results in all_results.items():
        total = len(results)
        solved = sum(1 for result in results if result["solved"])

        summary = {
            "total_puzzles": total,
            "solved": solved,
            "failed": total - solved,
            "success_rate": (solved / total) * 100,
            "statistics": {}
        }

        # Calculate statistics for each performance metric
        for metric in METRICS:
            summary["statistics"][metric] = calculate_statistics(
                results, metric
            )

        overall_summary[algorithm] = summary

    return overall_summary

#Displays summarised results.
def display_overall(overall_summary):
    print("\nOVERALL PERFORMANCE ANALYSIS")
    print("=" * 100)

    for algorithm, summary in overall_summary.items():
        print(f"\n{algorithm.upper()}")
        print("-" * 100)

        print(f"Total puzzles: {summary['total_puzzles']}")
        print(f"Solved: {summary['solved']}")
        print(f"Failed: {summary['failed']}")
        print(f"Success rate: {summary['success_rate']:.2f}%")

        print()

        print(
            f"{'Metric':<23}"
            f"{'Mean':>13}"
            f"{'Median':>13}"
            f"{'Minimum':>13}"
            f"{'Maximum':>13}"
            f"{'Min ID':>10}"
            f"{'Max ID':>10}"
        )

        print("-" * 100)

        for metric, label in METRICS.items():
            stats = summary["statistics"][metric]

            decimals = 3 if metric == "execution_time" else 2

            print(
                f"{label:<23}"
                f"{stats['mean']:>13,.{decimals}f}"
                f"{stats['median']:>13,.{decimals}f}"
                f"{stats['minimum']:>13,.{decimals}f}"
                f"{stats['maximum']:>13,.{decimals}f}"
                f"{stats['min_puzzle']:>10}"
                f"{stats['max_puzzle']:>10}"
            )

        print("-" * 100)

#Difficulty analysis for its contribution to the results
def analyse_by_difficulty(all_results):
    difficulty_summary = {}

    for difficulty in DIFFICULTIES:
        filtered_results = {}

        for algorithm, results in all_results.items():

            # Select only puzzles of the current difficulty
            filtered_results[algorithm] = [
                result for result in results
                if result["difficulty"] == difficulty
            ]

        # Reuse the existing statistical analysis function
        difficulty_summary[difficulty] = analyse_overall(
            filtered_results
        )

    return difficulty_summary

#Takes a difficulty analysis and displays results
def display_difficulty(difficulty_summary):
    print("\nPERFORMANCE ANALYSIS BY DIFFICULTY")
    print("=" * 110)

    for difficulty, algorithms in difficulty_summary.items():
        print(f"\n{difficulty.upper()} PUZZLES")
        print("-" * 110)

        print(
            f"{'Algorithm':<28}"
            f"{'Solved':>10}"
            f"{'Time (ms)':>14}"
            f"{'Calls':>15}"
            f"{'Assignments':>15}"
            f"{'Backtracks':>15}"
        )

        print("-" * 110)

        for algorithm, summary in algorithms.items():
            stats = summary["statistics"]

            solved = (
                f"{summary['solved']}/"
                f"{summary['total_puzzles']}"
            )

            print(
                f"{algorithm:<28}"
                f"{solved:>10}"
                f"{stats['execution_time']['mean']:>14,.3f}"
                f"{stats['recursive_calls']['mean']:>15,.2f}"
                f"{stats['assignments']['mean']:>15,.2f}"
                f"{stats['backtracks']['mean']:>15,.2f}"
            )

        print("-" * 110)

    print("\nPerformance metrics shown are mean values.")

#Observe performance differences/improvements among the algorithms
def compare_puzzles(indexed_results):
    comparisons = {}

    for reference, target in COMPARISONS:
        comparison_rows = []

        reference_results = indexed_results[reference]
        target_results = indexed_results[target]

        for puzzle_id, reference_result in reference_results.items():
            target_result = target_results[puzzle_id]

            row = {
                "puzzle_number": reference_result["puzzle_number"],
                "id": puzzle_id,
                "difficulty": reference_result["difficulty"],
                "reference_solved": reference_result["solved"],
                "target_solved": target_result["solved"]
            }

            # Compare each performance metric
            for metric in METRICS:
                reference_value = reference_result[metric]
                target_value = target_result[metric]

                scale = 1000 if metric == "execution_time" else 1

                row[f"{metric}_reference"] = reference_value * scale
                row[f"{metric}_target"] = target_value * scale

                row[f"{metric}_reduction"] = (
                    reference_value - target_value
                ) * scale

                if reference_value != 0:
                    row[f"{metric}_percentage"] = (
                        (reference_value - target_value)
                        / reference_value
                    ) * 100
                else:
                    row[f"{metric}_percentage"] = None

            # Execution time speedup
            if target_result["execution_time"] > 0:
                row["speedup"] = (
                    reference_result["execution_time"]
                    / target_result["execution_time"]
                )
            else:
                row["speedup"] = None

            comparison_rows.append(row)

        comparisons[(reference, target)] = comparison_rows

    return comparisons


def summarise_comparisons(comparisons):
    comparison_summary = {}

    for comparison, rows in comparisons.items():
        summary = {}

        # Compare computational effort only for puzzles
        # successfully solved by both algorithms.
        valid_rows = [
            row for row in rows
            if row["reference_solved"] and row["target_solved"]
        ]

        summary["total_puzzles"] = len(rows)
        summary["comparable_puzzles"] = len(valid_rows)
        summary["excluded_puzzles"] = len(rows) - len(valid_rows)
        summary["metrics"] = {}

        if not valid_rows:
            comparison_summary[comparison] = summary
            continue

        for metric in METRICS:
            reduction_key = f"{metric}_reduction"

            reductions = [
                row[reduction_key] for row in valid_rows
            ]

            improved = sum(
                1 for value in reductions if value > 0
            )

            equal = sum(
                1 for value in reductions if value == 0
            )

            worse = sum(
                1 for value in reductions if value < 0
            )

            best_row = max(
                valid_rows,
                key=lambda row: row[reduction_key]
            )

            worst_row = min(
                valid_rows,
                key=lambda row: row[reduction_key]
            )

            total_reference = sum(
                row[f"{metric}_reference"]
                for row in valid_rows
            )

            total_target = sum(
                row[f"{metric}_target"]
                for row in valid_rows
            )

            total_reduction = total_reference - total_target

            if total_reference != 0:
                percentage_reduction = (
                    total_reduction / total_reference
                ) * 100
            else:
                percentage_reduction = None

            summary["metrics"][metric] = {
                "improved": improved,
                "equal": equal,
                "worse": worse,
                "mean_reduction": mean(reductions),
                "median_reduction": median(reductions),
                "total_reduction": total_reduction,
                "maximum_reduction": best_row[reduction_key],
                "max_puzzle": best_row["puzzle_number"],
                "minimum_reduction": worst_row[reduction_key],
                "min_puzzle": worst_row["puzzle_number"],
                "percentage_reduction": percentage_reduction
            }

        # Calculate aggregate execution time speedup
        total_reference_time = sum(
            row["execution_time_reference"]
            for row in valid_rows
        )

        total_target_time = sum(
            row["execution_time_target"]
            for row in valid_rows
        )

        if total_target_time > 0:
            summary["overall_speedup"] = (
                total_reference_time / total_target_time
            )
        else:
            summary["overall_speedup"] = None

        comparison_summary[comparison] = summary

    return comparison_summary


def display_comparisons(comparison_summary):
    print("\nDIRECT ALGORITHM COMPARISONS")
    print("=" * 110)

    for (reference, target), summary in comparison_summary.items():
        print(f"\n{reference.upper()} VS {target.upper()}")
        print("-" * 110)

        print(f"Reference algorithm: {reference}")
        print(f"Target algorithm: {target}")
        print(f"Puzzles compared: {summary['comparable_puzzles']}")
        print(f"Puzzles excluded: {summary['excluded_puzzles']}")

        if summary["comparable_puzzles"] == 0:
            print("No successfully matched solutions.")
            continue

        print()

        print(
            f"{'Metric':<23}"
            f"{'Improved':>10}"
            f"{'Equal':>10}"
            f"{'Worse':>10}"
            f"{'Mean Saved':>15}"
            f"{'Reduction':>15}"
        )

        print("-" * 110)

        for metric, label in METRICS.items():
            stats = summary["metrics"][metric]

            percentage = stats["percentage_reduction"]

            percentage_text = (
                f"{percentage:.2f}%"
                if percentage is not None
                else "N/A"
            )

            print(
                f"{label:<23}"
                f"{stats['improved']:>10}"
                f"{stats['equal']:>10}"
                f"{stats['worse']:>10}"
                f"{stats['mean_reduction']:>15,.3f}"
                f"{percentage_text:>15}"
            )

        print("-" * 110)

        speedup = summary["overall_speedup"]

        if speedup is not None:
            print(f"Overall execution time speedup: {speedup:.2f}x")
        else:
            print("Overall execution time speedup: N/A")

        print("\nLARGEST OBSERVED REDUCTIONS")

        for metric, label in METRICS.items():
            stats = summary["metrics"][metric]

            print(
                f"{label:<23}"
                f"{stats['maximum_reduction']:>15,.3f}"
                f"    Puzzle {stats['max_puzzle']}"
            )

        print("-" * 110)



def write_csv(filename, rows):
    filepath = ANALYSIS_DIR / filename

    if not rows:
        return

    with open(filepath, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)


def write_text(filename, display_function, data):
    filepath = ANALYSIS_DIR / filename

    with open(filepath, "w", encoding="utf-8") as file:
        with redirect_stdout(file):
            display_function(data)


def flatten_summary(algorithm, summary, difficulty="all"):
    row = {
        "algorithm": algorithm,
        "difficulty": difficulty,
        "total_puzzles": summary["total_puzzles"],
        "solved": summary["solved"],
        "failed": summary["failed"],
        "success_rate": summary["success_rate"]
    }

    for metric, stats in summary["statistics"].items():

        # Clearly indicate the execution time unit
        prefix = (
            "execution_time_ms"
            if metric == "execution_time"
            else metric
        )

        for statistic, value in stats.items():
            row[f"{prefix}_{statistic}"] = value

    return row


def export_overall(overall_summary):
    rows = []

    for algorithm, summary in overall_summary.items():
        rows.append(
            flatten_summary(algorithm, summary)
        )

    write_csv("overall_summary.csv", rows)

    write_text(
        "overall_summary.txt",
        display_overall,
        overall_summary
    )


def display_difficulty_report(difficulty_summary):
    # Display concise comparative tables first
    display_difficulty(difficulty_summary)

    # Include detailed statistics for each difficulty
    print("\nDETAILED DIFFICULTY STATISTICS")

    for difficulty, algorithms in difficulty_summary.items():
        print("\n" + "=" * 100)
        print(f"DIFFICULTY: {difficulty.upper()}")
        print("=" * 100)

        display_overall(algorithms)


def export_difficulty(difficulty_summary):
    rows = []

    for difficulty, algorithms in difficulty_summary.items():

        for algorithm, summary in algorithms.items():
            rows.append(
                flatten_summary(
                    algorithm,
                    summary,
                    difficulty
                )
            )

    write_csv("difficulty_summary.csv", rows)

    write_text(
        "difficulty_summary.txt",
        display_difficulty_report,
        difficulty_summary
    )


def display_comparison_report(data):
    comparisons, comparison_summary = data

    # Display the existing comparison summaries
    display_comparisons(comparison_summary)

    print("\nDETAILED COMPARISON STATISTICS")
    print("=" * 110)

    for (reference, target), summary in comparison_summary.items():

        print(f"\n{reference} VS {target}")
        print("-" * 110)

        for metric, stats in summary["metrics"].items():
            print(f"\n{METRICS[metric]}")

            print(
                f"  Total saved: "
                f"{stats['total_reduction']:,.3f}"
            )

            print(
                f"  Median saved: "
                f"{stats['median_reduction']:,.3f}"
            )

            print(
                f"  Maximum reduction: "
                f"{stats['maximum_reduction']:,.3f}"
                f" (Puzzle {stats['max_puzzle']})"
            )

            print(
                f"  Minimum reduction: "
                f"{stats['minimum_reduction']:,.3f}"
                f" (Puzzle {stats['min_puzzle']})"
            )

    print("\nINDIVIDUAL PUZZLE COMPARISONS")
    print("=" * 110)

    for (reference, target), rows in comparisons.items():

        print(f"\n{reference} VS {target}")
        print("-" * 110)

        print(
            f"{'Puzzle':<9}"
            f"{'Difficulty':<14}"
            f"{'Solved*':>8}"
            f"{'ms Saved':>14}"
            f"{'Calls Saved':>15}"
            f"{'Assign. Saved':>15}"
            f"{'Backtracks':>15}"
            f"{'Speedup':>10}"
        )

        print("-" * 110)

        for row in rows:

            speedup = row["speedup"]

            speedup_text = (
                f"{speedup:.2f}x"
                if speedup is not None
                else "N/A"
            )

            both_solved = (
                row["reference_solved"]
                and row["target_solved"]
            )

            print(
                f"{row['puzzle_number']:<9}"
                f"{row['difficulty']:<14}"
                f"{'Yes' if both_solved else 'No':>8}"
                f"{row['execution_time_reduction']:>14,.3f}"
                f"{row['recursive_calls_reduction']:>15,}"
                f"{row['assignments_reduction']:>15,}"
                f"{row['backtracks_reduction']:>15,}"
                f"{speedup_text:>10}"
            )

        print("-" * 110)

    print("\nINTERPRETATION")
    print("Positive savings: target required less effort.")
    print("Zero savings: both recorded the same value.")
    print("Negative savings: target required more effort.")
    print("Speedup above 1x: target was faster.")
    print("Speedup below 1x: target was slower.")
    print("Solved*: both algorithms successfully solved the puzzle.")
    print("Unsolved cases are excluded from comparison summaries.")
    print("Execution times are based on single recorded runs.")


def export_comparisons(comparisons, comparison_summary):
    rows = []

    for (reference, target), puzzle_rows in comparisons.items():

        for puzzle in puzzle_rows:

            row = {
                "reference_algorithm": reference,
                "target_algorithm": target
            }

            for key, value in puzzle.items():

                # Identify milliseconds in the CSV headings
                if key.startswith("execution_time_"):
                    key = key.replace(
                        "execution_time_",
                        "execution_time_ms_",
                        1
                    )

                row[key] = value

            rows.append(row)

    write_csv("algorithm_comparison.csv", rows)

    write_text(
        "algorithm_comparison.txt",
        display_comparison_report,
        (comparisons, comparison_summary)
    )


def export_analysis(
    overall_summary,
    difficulty_summary,
    comparisons,
    comparison_summary
):
    # Create the analysis directory if necessary
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

    export_overall(overall_summary)

    export_difficulty(difficulty_summary)

    export_comparisons(
        comparisons,
        comparison_summary
    )

    print("\nANALYSIS FILES GENERATED")
    print("=" * 60)

    filenames = [
        "overall_summary.csv",
        "overall_summary.txt",
        "difficulty_summary.csv",
        "difficulty_summary.txt",
        "algorithm_comparison.csv",
        "algorithm_comparison.txt"
    ]

    for filename in filenames:
        filepath = ANALYSIS_DIR / filename

        if filepath.exists():
            print(f"[CREATED] {filename}")
        else:
            print(f"[MISSING] {filename}")

    print(f"\nOutput directory: {ANALYSIS_DIR}")


def select_representative_puzzles(indexed_results):
    selected_puzzles = []

    baseline = indexed_results["Backtracking"]

    for difficulty in DIFFICULTIES:

        # Select successfully solved baseline puzzles
        candidates = [
            result for result in baseline.values()
            if result["difficulty"] == difficulty
            and result["solved"]
        ]

        if len(candidates) < 3:
            raise ValueError(
                f"Not enough puzzles for {difficulty}"
            )

        # Sort according to baseline recursive calls
        candidates.sort(
            key=lambda result: (
                result["recursive_calls"],
                result["puzzle_number"]
            )
        )

        # Calculate the median recursive call count
        median_calls = median([
            result["recursive_calls"]
            for result in candidates
        ])

        # Select three distinct puzzles
        minimum_puzzle = candidates[0]
        maximum_puzzle = candidates[-1]

        median_puzzle = min(
            candidates[1:-1],
            key=lambda result: abs(
                result["recursive_calls"] - median_calls
            )
        )

        selections = [
            ("Minimum", minimum_puzzle),
            ("Median", median_puzzle),
            ("Maximum", maximum_puzzle)
        ]

        for selection, puzzle in selections:
            puzzle_id = puzzle["id"]

            # Retrieve the same puzzle for every algorithm
            for algorithm in ALGORITHM_FILES:

                result = indexed_results[algorithm][puzzle_id]

                selected_puzzles.append({
                    "puzzle_number": result["puzzle_number"],
                    "id": puzzle_id,
                    "difficulty": difficulty,
                    "selection": selection,
                    "algorithm": algorithm,
                    "rating": result["rating"],
                    "solved": result["solved"],
                    "execution_time_ms": (
                        result["execution_time"] * 1000
                    ),
                    "recursive_calls": result["recursive_calls"],
                    "assignments": result["assignments"],
                    "backtracks": result["backtracks"]
                })

    return selected_puzzles


def display_representative_puzzles(selected_puzzles):
    print("\nREPRESENTATIVE PUZZLE RESULTS")
    print("=" * 110)

    print("Selection is based on baseline recursive calls.")
    print("The same 12 puzzles are used for every algorithm.")
    print("Median means the puzzle closest to the median.")
    print("Execution times are measured in milliseconds.")

    for algorithm in ALGORITHM_FILES:

        print(f"\n{algorithm.upper()}")
        print("-" * 110)

        print(
            f"{'Puzzle':<8}"
            f"{'Difficulty':<14}"
            f"{'Selection':<12}"
            f"{'Solved':>8}"
            f"{'Time (ms)':>14}"
            f"{'Calls':>16}"
            f"{'Assignments':>16}"
            f"{'Backtracks':>16}"
        )

        print("-" * 110)

        for row in selected_puzzles:

            if row["algorithm"] != algorithm:
                continue

            solved = "Yes" if row["solved"] else "No"

            print(
                f"{row['puzzle_number']:<8}"
                f"{row['difficulty']:<14}"
                f"{row['selection']:<12}"
                f"{solved:>8}"
                f"{row['execution_time_ms']:>14,.3f}"
                f"{row['recursive_calls']:>16,}"
                f"{row['assignments']:>16,}"
                f"{row['backtracks']:>16,}"
            )

        print("-" * 110)


def identify_interesting_cases(indexed_results):
    interesting_cases = []

    baseline = indexed_results["Backtracking"]
    mrv = indexed_results["MRV"]
    fc = indexed_results["MRV + Forward Checking"]

    def add_case(case_name, puzzle_id):

        for algorithm in ALGORITHM_FILES:

            result = indexed_results[algorithm][puzzle_id]

            interesting_cases.append({
                "case": case_name,
                "puzzle_number": result["puzzle_number"],
                "id": puzzle_id,
                "difficulty": result["difficulty"],
                "algorithm": algorithm,
                "solved": result["solved"],
                "execution_time_ms": (
                    result["execution_time"] * 1000
                ),
                "recursive_calls": result["recursive_calls"],
                "assignments": result["assignments"],
                "backtracks": result["backtracks"]
            })

    # Compare only puzzles solved by all three algorithms
    valid_ids = [
        puzzle_id for puzzle_id in baseline
        if baseline[puzzle_id]["solved"]
        and mrv[puzzle_id]["solved"]
        and fc[puzzle_id]["solved"]
    ]

    if not valid_ids:
        return interesting_cases

    for puzzle_id in valid_ids:

        b = baseline[puzzle_id]
        m = mrv[puzzle_id]
        f = fc[puzzle_id]

        # Baseline performs fewer recursive calls than MRV
        if b["recursive_calls"] < m["recursive_calls"]:
            add_case(
                "Baseline uses fewer calls than MRV",
                puzzle_id
            )

        # Baseline performs fewer recursive calls than FC
        if b["recursive_calls"] < f["recursive_calls"]:
            add_case(
                "Baseline uses fewer calls than FC",
                puzzle_id
            )

        # Baseline executes faster than forward checking
        if b["execution_time"] < f["execution_time"]:
            add_case(
                "Baseline faster than FC",
                puzzle_id
            )

        # MRV requires fewer calls but executes slower
        if (
            m["recursive_calls"] < b["recursive_calls"]
            and m["execution_time"] > b["execution_time"]
        ):
            add_case(
                "MRV fewer calls but slower than baseline",
                puzzle_id
            )

        # FC is faster without reducing recursive calls
        if (
            m["recursive_calls"] == f["recursive_calls"]
            and f["execution_time"] < m["execution_time"]
        ):
            add_case(
                "FC faster despite identical calls",
                puzzle_id
            )

    # Puzzle benefiting most from FC in recursive calls
    largest_fc_reduction = max(
        valid_ids,
        key=lambda puzzle_id: (
            mrv[puzzle_id]["recursive_calls"]
            - fc[puzzle_id]["recursive_calls"]
        )
    )

    add_case(
        "Largest FC recursive call reduction",
        largest_fc_reduction
    )

    # Puzzle requiring the most baseline recursive calls
    highest_baseline_calls = max(
        valid_ids,
        key=lambda puzzle_id: (
            baseline[puzzle_id]["recursive_calls"]
        )
    )

    add_case(
        "Highest baseline recursive call count",
        highest_baseline_calls
    )

    return interesting_cases

def display_interesting_cases(interesting_cases):
    print("\nINTERESTING EXPERIMENTAL CASES")
    print("=" * 120)

    grouped_cases = {}

    for row in interesting_cases:
        case_name = row["case"]

        if case_name not in grouped_cases:
            grouped_cases[case_name] = []

        grouped_cases[case_name].append(row)

    print("\nCASE SUMMARY")
    print("-" * 100)

    for case_name, rows in grouped_cases.items():

        puzzle_numbers = {
            row["puzzle_number"] for row in rows
        }

        print(
            f"{case_name:<65}"
            f"{len(puzzle_numbers):>5} puzzles"
        )

    print("\nDETAILED RESULTS")

    for case_name, rows in grouped_cases.items():

        print(f"\n{case_name.upper()}")
        print("-" * 120)

        print(
            f"{'Puzzle':<8}"
            f"{'Difficulty':<14}"
            f"{'Algorithm':<28}"
            f"{'Time (ms)':>14}"
            f"{'Calls':>16}"
            f"{'Assignments':>16}"
            f"{'Backtracks':>16}"
        )

        print("-" * 120)

        previous_puzzle = None

        for row in rows:

            if (
                previous_puzzle is not None
                and row["puzzle_number"] != previous_puzzle
            ):
                print()

            print(
                f"{row['puzzle_number']:<8}"
                f"{row['difficulty']:<14}"
                f"{row['algorithm']:<28}"
                f"{row['execution_time_ms']:>14,.3f}"
                f"{row['recursive_calls']:>16,}"
                f"{row['assignments']:>16,}"
                f"{row['backtracks']:>16,}"
            )

            previous_puzzle = row["puzzle_number"]

        print("-" * 120)

    print("\nNOTE:")
    print("A puzzle may appear under multiple categories.")
    print("All listed puzzles were solved by all three algorithms.")
    print("Execution times are based on single recorded runs.")


def export_selected_cases(selected_puzzles, interesting_cases):

    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

    # Representative puzzle files
    write_csv(
        "representative_puzzles.csv",
        selected_puzzles
    )

    write_text(
        "representative_puzzles.txt",
        display_representative_puzzles,
        selected_puzzles
    )

    # Interesting case files
    write_csv(
        "interesting_cases.csv",
        interesting_cases
    )

    write_text(
        "interesting_cases.txt",
        display_interesting_cases,
        interesting_cases
    )

    print("\nADDITIONAL ANALYSIS FILES GENERATED")
    print("=" * 60)

    filenames = [
        "representative_puzzles.csv",
        "representative_puzzles.txt",
        "interesting_cases.csv",
        "interesting_cases.txt"
    ]

    for filename in filenames:

        if (ANALYSIS_DIR / filename).exists():
            print(f"[CREATED] {filename}")
        else:
            print(f"[MISSING] {filename}")

    unique_selected = {
        row["puzzle_number"] for row in selected_puzzles
    }

    unique_interesting = {
        row["puzzle_number"] for row in interesting_cases
    }

    print(
        f"\nRepresentative puzzles: "
        f"{len(unique_selected)}"
    )

    print(
        f"Representative result records: "
        f"{len(selected_puzzles)}"
    )

    print(
        f"Unique interesting puzzles: "
        f"{len(unique_interesting)}"
    )

def main():
    all_results = load_all_results()

    print("\nBENCHMARK RESULTS LOADED")
    print("-" * 50)

    for algorithm, results in all_results.items():
        print(f"{algorithm:<30} {len(results):>3} puzzles")

    total = sum(len(results) for results in all_results.values())

    print("-" * 50)
    print(f"Total solver executions: {total}")

    # Validate and match puzzle results
    indexed_results = validate_results(all_results)

    # Assign numerical puzzle IDs
    assign_puzzle_numbers(indexed_results)

    # Calculate and display overall statistics
    overall_summary = analyse_overall(all_results)
    display_overall(overall_summary)

    # Calculate and display difficulty-specific statistics
    difficulty_summary = analyse_by_difficulty(all_results)
    display_difficulty(difficulty_summary)

    # Compare algorithms on identical puzzles
    comparisons = compare_puzzles(indexed_results)
    comparison_summary = summarise_comparisons(comparisons)
    display_comparisons(comparison_summary)

    # Generate CSV and readable TXT analysis files
    export_analysis(
        overall_summary,
        difficulty_summary,
        comparisons,
        comparison_summary
    )

    # Select representative puzzles for the report
    selected_puzzles = select_representative_puzzles(
        indexed_results
    )

    # Identify interesting experimental behaviour
    interesting_cases = identify_interesting_cases(
        indexed_results
    )

    # Export additional analysis files
    export_selected_cases(
        selected_puzzles,
        interesting_cases
    )
if __name__ == "__main__":
    main()
