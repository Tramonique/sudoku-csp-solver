
# AI-assisted analysis testing using ChatGPT.

import unittest
import csv

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

from analyse_results import (
    ALGORITHM_FILES,
    DIFFICULTIES,
    calculate_statistics,
    validate_results,
    assign_puzzle_numbers,
    analyse_overall,
    analyse_by_difficulty,
    compare_puzzles,
    summarise_comparisons,
    select_representative_puzzles,
    write_csv
)


def create_test_result(
    number,
    difficulty="easy",
    calls=100,
    time=0.01,
    assignments=99,
    backtracks=50,
    solved=True
):
    return {
        "id": f"test_{number}",
        "difficulty": difficulty,
        "rating": 1.0,
        "solved": solved,
        "execution_time": time,
        "recursive_calls": calls,
        "assignments": assignments,
        "backtracks": backtracks,
        "puzzle_number": number
    }


def create_test_dataset():
    results = [
        create_test_result(1, calls=100),
        create_test_result(2, calls=200),
        create_test_result(3, calls=300)
    ]

    return {
        algorithm: deepcopy(results)
        for algorithm in ALGORITHM_FILES
    }


class TestStatistics(unittest.TestCase):

    def test_recursive_call_statistics(self):
        results = [
            create_test_result(1, calls=100),
            create_test_result(2, calls=200),
            create_test_result(3, calls=300)
        ]

        stats = calculate_statistics(
            results,
            "recursive_calls"
        )

        self.assertEqual(stats["mean"], 200)
        self.assertEqual(stats["median"], 200)
        self.assertEqual(stats["minimum"], 100)
        self.assertEqual(stats["maximum"], 300)
        self.assertEqual(stats["min_puzzle"], 1)
        self.assertEqual(stats["max_puzzle"], 3)


    def test_execution_time_conversion(self):
        results = [
            create_test_result(1, time=0.01),
            create_test_result(2, time=0.02),
            create_test_result(3, time=0.03)
        ]

        stats = calculate_statistics(
            results,
            "execution_time"
        )

        self.assertAlmostEqual(stats["mean"], 20)
        self.assertAlmostEqual(stats["median"], 20)
        self.assertAlmostEqual(stats["minimum"], 10)
        self.assertAlmostEqual(stats["maximum"], 30)


    def test_success_rate(self):
        results = create_test_dataset()

        results["Backtracking"][0]["solved"] = False

        summary = analyse_overall(results)

        self.assertEqual(
            summary["Backtracking"]["total_puzzles"], 3
        )

        self.assertEqual(
            summary["Backtracking"]["solved"], 2
        )

        self.assertEqual(
            summary["Backtracking"]["failed"], 1
        )

        self.assertAlmostEqual(
            summary["Backtracking"]["success_rate"],
            (2 / 3) * 100
        )


class TestDataValidation(unittest.TestCase):

    def test_matching_puzzle_ids(self):
        results = create_test_dataset()

        with redirect_stdout(StringIO()):
            indexed = validate_results(results)

        self.assertEqual(
            len(indexed["Backtracking"]), 3
        )

        self.assertEqual(
            set(indexed["Backtracking"]),
            set(indexed["MRV"])
        )


    def test_duplicate_puzzle_ids(self):
        results = create_test_dataset()

        results["MRV"].append(
            deepcopy(results["MRV"][0])
        )

        with self.assertRaises(ValueError):
            validate_results(results)


    def test_mismatched_puzzle_ids(self):
        results = create_test_dataset()

        results["MRV"][0]["id"] = "different_id"

        with self.assertRaises(ValueError):
            validate_results(results)


    def test_mismatched_difficulty(self):
        results = create_test_dataset()

        results["MRV"][0]["difficulty"] = "hard"

        with self.assertRaises(ValueError):
            validate_results(results)


    def test_mismatched_rating(self):
        results = create_test_dataset()

        results["MRV"][0]["rating"] = 5.0

        with self.assertRaises(ValueError):
            validate_results(results)


    def test_consistent_puzzle_numbering(self):
        results = create_test_dataset()

        # Deliberately reverse MRV's record order
        results["MRV"].reverse()

        with redirect_stdout(StringIO()):
            indexed = validate_results(results)
            assign_puzzle_numbers(indexed)

        for algorithm in ALGORITHM_FILES:

            for number in range(1, 4):

                puzzle_id = f"test_{number}"

                self.assertEqual(
                    indexed[algorithm][puzzle_id]
                    ["puzzle_number"],
                    number
                )


class TestDifficultyAnalysis(unittest.TestCase):

    def test_difficulty_grouping(self):
        results = {
            algorithm: []
            for algorithm in ALGORITHM_FILES
        }

        for number, difficulty in enumerate(
            DIFFICULTIES,
            start=1
        ):

            for algorithm in ALGORITHM_FILES:

                results[algorithm].append(
                    create_test_result(
                        number,
                        difficulty=difficulty,
                        calls=number * 100
                    )
                )

        summary = analyse_by_difficulty(results)

        self.assertEqual(len(summary), 4)

        for number, difficulty in enumerate(
            DIFFICULTIES,
            start=1
        ):

            for algorithm in ALGORITHM_FILES:

                self.assertEqual(
                    summary[difficulty][algorithm]
                    ["total_puzzles"],
                    1
                )

                self.assertEqual(
                    summary[difficulty][algorithm]
                    ["statistics"]["recursive_calls"]["mean"],
                    number * 100
                )


class TestAlgorithmComparisons(unittest.TestCase):

    def test_comparison_reduction(self):
        results = create_test_dataset()

        results["Backtracking"][0]["recursive_calls"] = 100
        results["MRV"][0]["recursive_calls"] = 50

        results["Backtracking"][0]["execution_time"] = 0.02
        results["MRV"][0]["execution_time"] = 0.01

        with redirect_stdout(StringIO()):
            indexed = validate_results(results)

        comparisons = compare_puzzles(indexed)

        row = comparisons[("Backtracking", "MRV")][0]

        self.assertEqual(
            row["recursive_calls_reduction"], 50
        )

        self.assertAlmostEqual(
            row["recursive_calls_percentage"], 50
        )

        self.assertAlmostEqual(
            row["execution_time_reduction"], 10
        )

        self.assertAlmostEqual(row["speedup"], 2)


    def test_zero_reference_value(self):
        results = create_test_dataset()

        results["MRV"][0]["backtracks"] = 0
        results["MRV + Forward Checking"][0]["backtracks"] = 0

        with redirect_stdout(StringIO()):
            indexed = validate_results(results)

        comparisons = compare_puzzles(indexed)

        row = comparisons[
            ("MRV", "MRV + Forward Checking")
        ][0]

        self.assertEqual(
            row["backtracks_reduction"], 0
        )

        self.assertIsNone(
            row["backtracks_percentage"]
        )


    def test_improved_equal_worse_counts(self):
        results = create_test_dataset()

        results["MRV"][0]["recursive_calls"] = 50
        results["MRV"][1]["recursive_calls"] = 200
        results["MRV"][2]["recursive_calls"] = 350

        with redirect_stdout(StringIO()):
            indexed = validate_results(results)

        comparisons = compare_puzzles(indexed)
        summary = summarise_comparisons(comparisons)

        stats = summary[
            ("Backtracking", "MRV")
        ]["metrics"]["recursive_calls"]

        self.assertEqual(stats["improved"], 1)
        self.assertEqual(stats["equal"], 1)
        self.assertEqual(stats["worse"], 1)

        self.assertEqual(stats["total_reduction"], 0)


    def test_failed_solution_exclusion(self):
        results = create_test_dataset()

        results["MRV"][0]["solved"] = False

        with redirect_stdout(StringIO()):
            indexed = validate_results(results)

        comparisons = compare_puzzles(indexed)
        summary = summarise_comparisons(comparisons)

        comparison = summary[("Backtracking", "MRV")]

        self.assertEqual(
            comparison["comparable_puzzles"], 2
        )

        self.assertEqual(
            comparison["excluded_puzzles"], 1
        )


class TestRepresentativeSelection(unittest.TestCase):

    def test_representative_selection(self):
        results = {
            algorithm: []
            for algorithm in ALGORITHM_FILES
        }

        number = 1

        for difficulty in DIFFICULTIES:

            for calls in [100, 200, 300, 400, 500]:

                for algorithm in ALGORITHM_FILES:

                    results[algorithm].append(
                        create_test_result(
                            number,
                            difficulty=difficulty,
                            calls=calls
                        )
                    )

                number += 1

        with redirect_stdout(StringIO()):
            indexed = validate_results(results)
            assign_puzzle_numbers(indexed)

        selected = select_representative_puzzles(indexed)

        self.assertEqual(len(selected), 36)

        unique_puzzles = {
            row["puzzle_number"]
            for row in selected
        }

        self.assertEqual(len(unique_puzzles), 12)

        for difficulty in DIFFICULTIES:

            for algorithm in ALGORITHM_FILES:

                rows = [
                    row for row in selected
                    if row["difficulty"] == difficulty
                    and row["algorithm"] == algorithm
                ]

                self.assertEqual(len(rows), 3)

                self.assertEqual(
                    [row["recursive_calls"] for row in rows],
                    [100, 300, 500]
                )

        for algorithm in ALGORITHM_FILES:

            algorithm_puzzles = {
                row["puzzle_number"]
                for row in selected
                if row["algorithm"] == algorithm
            }

            self.assertEqual(
                algorithm_puzzles,
                unique_puzzles
            )


class TestFileExport(unittest.TestCase):

    def test_csv_export(self):
        rows = [
            {"puzzle": 1, "calls": 100},
            {"puzzle": 2, "calls": 200}
        ]

        with TemporaryDirectory() as directory:

            temporary_path = Path(directory)

            with patch(
                "analyse_results.ANALYSIS_DIR",
                temporary_path
            ):

                write_csv("test_results.csv", rows)

            filepath = temporary_path / "test_results.csv"

            self.assertTrue(filepath.exists())

            with open(
                filepath,
                "r",
                newline="",
                encoding="utf-8"
            ) as file:

                reader = csv.DictReader(file)
                saved_rows = list(reader)

            self.assertEqual(len(saved_rows), 2)

            self.assertEqual(
                saved_rows[0]["puzzle"], "1"
            )

            self.assertEqual(
                saved_rows[0]["calls"], "100"
            )

            self.assertEqual(
                saved_rows[1]["calls"], "200"
            )

if __name__ == "__main__":
    unittest.main()