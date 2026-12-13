import csv
from pathlib import Path
from copy import deepcopy
from time import perf_counter

from dataset_loader import load_all_puzzles
from backtracking import solve_backtracking
from mrv import solve_mrv
from forward_checking import solve_forward_checking
from sudoku import is_valid_board, find_empty_cell


def benchmark_solver(solver, puzzles):
    results = []

    for puzzle in puzzles:
        board = deepcopy(puzzle["board"])

        stats = {
            "recursive_calls": 0,
            "assignments": 0,
            "backtracks": 0
        }

        start_time = perf_counter()

        solved = solver(board, stats)

        execution_time = perf_counter() - start_time

        valid_solution = (
            solved
            and is_valid_board(board)
            and find_empty_cell(board) is None
            and all(
                puzzle["board"][r][c] == 0
                or board[r][c] == puzzle["board"][r][c]
                for r in range(9)
                for c in range(9)
            )
        )

        results.append({
            "id": puzzle["id"],
            "difficulty": puzzle["difficulty"],
            "rating": puzzle["rating"],
            "solved": valid_solution,
            "execution_time": execution_time,
            **stats
        })

    return results

def print_results(results):

    print(
        f"{'Puzzle ID':<14}"
        f"{'Difficulty':<14}"
        f"{'Rating':<8}"
        f"{'Solved':<8}"
        f"{'Time (s)':<12}"
        f"{'Calls':<12}"
        f"{'Assignments':<14}"
        f"{'Backtracks':<12}"
    )

    print("=" * 94)

    for result in results:
        print(
            f"{result['id']:<14}"
            f"{result['difficulty']:<14}"
            f"{result['rating']:<8.1f}"
            f"{str(result['solved']):<8}"
            f"{result['execution_time']:<12.6f}"
            f"{result['recursive_calls']:<12}"
            f"{result['assignments']:<14}"
            f"{result['backtracks']:<12}"
        )

def export_results(results, filename):

    results_dir = Path(__file__).resolve().parent / "results"
    results_dir.mkdir(exist_ok=True)

    file_path = results_dir / filename

    with open(file_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "id",
                "difficulty",
                "rating",
                "solved",
                "execution_time",
                "recursive_calls",
                "assignments",
                "backtracks"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults saved to: {file_path}")

if __name__ == "__main__":
    puzzles = load_all_puzzles(50)

    # Benchmark traditional backtracking
    print("Baseline Backtracking Benchmark\n")

    results = benchmark_solver(solve_backtracking, puzzles)

    print_results(results)
    export_results(results, "baseline_backtracking.csv")

    # Benchmark backtracking with MRV
    print("\nMRV Benchmark\n")

    results = benchmark_solver(solve_mrv, puzzles)

    print_results(results)
    export_results(results, "mrv.csv")

    # Benchmark backtracking with MRV and forward checking
    print("\nMRV + Forward Checking Benchmark\n")

    results = benchmark_solver(solve_forward_checking, puzzles)

    print_results(results)
    export_results(results, "mrv_forward_checking.csv")