# Intelligent Sudoku Solver Using Constraint Satisfaction and Search Heuristics

## Project Overview

This project investigates the application of Artificial Intelligence search techniques and Constraint Satisfaction Problems (CSPs) to solving Sudoku puzzles.

The project implements and compares a baseline backtracking algorithm with heuristic search techniques to evaluate their effectiveness in reducing computational effort and improving solving efficiency.

This project is being developed as part of COMP3220: Principles of Artificial Intelligence at the University of the West Indies, Mona.

## Project Objectives

- Represent Sudoku as a Constraint Satisfaction Problem.
- Implement a baseline backtracking search algorithm.
- Implement heuristic search techniques to improve solving efficiency.
- Evaluate algorithm performance across different puzzle difficulty levels.
- Compare execution time, recursive calls, assignments and backtracks.
- Ensure that generated solutions satisfy all Sudoku constraints.

## Team Members

| Team Member | Responsibilities |
|---|---|
| Tramonique Wellington | Constraint validation, baseline backtracking, dataset integration and benchmarking framework |
| Shaun Webb | MRV heuristic, forward checking, optimised solver implementation, automated testing and comparative benchmark integration |
| David McLish | To be updated |
| Nakeeba Bowes | Graphical user interface and algorithm visualisation |

## Sudoku Problem Representation

Sudoku is represented as a Constraint Satisfaction Problem consisting of:

- **Variables:** The 81 cells of a 9 × 9 Sudoku board.
- **Domains:** Integer values from 1 to 9.
- **Constraints:** Each row, column and 3 × 3 subgrid must contain unique values.

The board is represented using a two dimensional Python list, where zero represents an empty cell.

## Repository Structure

| File or Directory | Description |
|---|---|
| `sudoku.py` | Board operations and constraint validation |
| `puzzles.py` | Test puzzles and puzzle conversion |
| `backtracking.py` | Baseline backtracking algorithm |
| `mrv.py` | Backtracking solver using the Minimum Remaining Values heuristic |
| `forward_checking.py` | Backtracking solver combining MRV and forward checking |
| `dataset_loader.py` | Experimental dataset loading |
| `benchmark.py` | Algorithm performance evaluation and CSV export |
| `test_solver.py` | Automated correctness tests |
| `gui.py` | Graphical user interface and algorithm visualisation |
| `visualiser.py` | Search tracing, pacing and step control for the visualisation |
| `test_visualiser.py` | Automated visualiser tests |
| `data/puzzle_bank/` | External Sudoku dataset managed as a Git submodule |
| `results/` | Experimental benchmark results |
| `.gitmodules` | Git submodule configuration |
| `README.md` | Project documentation |

## Requirements

- Python 3
- Git

The baseline implementation uses Python standard libraries and does not require additional packages.

The graphical user interface uses Tkinter, which is included with the standard Python installers for Windows and macOS. On some Linux distributions it must be installed separately (for example, `sudo apt install python3-tk`).

## Installation and Setup

Clone the repository and initialize the dataset submodule:

```bash
git clone --recurse-submodules https://github.com/Tramonique/sudoku-csp-solver.git
cd sudoku-csp-solver
```

If the repository has already been cloned, initialize the submodule using:

```bash
git submodule update --init --recursive
```

## Dataset

The experimental puzzles are obtained from the [Sudoku Exchange Puzzle Bank](https://github.com/grantm/sudoku-exchange-puzzle-bank).

The puzzles were generated using QQWing Sudoku and graded using Sukaku Explainer. According to the dataset documentation, each puzzle has a unique solution.

The dataset is dedicated to the public domain and is integrated into this repository using a Git submodule to support experimental reproducibility.

### Experimental Sample

The experiment uses 200 Sudoku puzzles, consisting of the first 50 records from each difficulty category.

| Difficulty | Rating Range | Number of Puzzles |
|---|---|---:|
| Easy | Below 1.5 | 50 |
| Medium | 1.5 to below 2.5 | 50 |
| Hard | 2.5 to below 5.0 | 50 |
| Diabolical | 5.0 and above | 50 |
| **Total** | | **200** |

Dataset commit:

`d8c8ebaee0c08c412cfba96af1923dfa61c83317`

## Algorithm Implementations

### Baseline Backtracking

The baseline algorithm uses recursive backtracking to solve Sudoku puzzles.

The algorithm:

1. Identifies the first empty cell in row order.
2. Attempts candidate values from 1 to 9.
3. Checks whether each candidate satisfies the Sudoku constraints.
4. Assigns a valid candidate and recursively continues solving.
5. Reverses the assignment if the current search path fails.
6. Continues until a complete solution is found or all possibilities have been exhausted.

This implementation serves as the baseline against which heuristic search techniques will be evaluated.

### Heuristic Search Implementations

### Minimum Remaining Values (MRV)

The MRV algorithm improves traditional backtracking by selecting
the empty cell with the fewest remaining valid candidate values.

The algorithm:

1. Determines the domain of each empty cell.
2. Selects the cell with the smallest domain.
3. Attempts each valid candidate value.
4. Recursively continues solving the puzzle.
5. Reverses unsuccessful assignments through backtracking.

This heuristic prioritises the most constrained variables,
allowing unsuccessful search paths to be identified earlier.

### MRV with Forward Checking

This implementation combines backtracking, MRV and forward
checking to improve search efficiency.

The algorithm:

1. Initialises the domains of all empty cells.
2. Selects the cell with the smallest remaining domain.
3. Assigns a candidate value to the selected cell.
4. Removes the assigned value from neighbouring cell domains.
5. Detects unsuccessful search paths when a domain becomes empty.
6. Continues recursively if forward checking succeeds.
7. Restores the previous search state when backtracking occurs.

Maintaining domains reduces repeated constraint validation
and allows dead ends to be detected before additional
recursive calls are made.

## Graphical User Interface and Algorithm Visualisation

The graphical user interface allows users to load or enter Sudoku puzzles, select a solving algorithm and observe the search process step by step.

### Features

- Loads the example puzzles, any of the 200 experimental puzzles or a puzzle entered by the user.
- Allows puzzles to be edited by clicking a cell and typing 1 to 9. Pressing 0, Delete or Backspace clears a cell, and conflicting values are shown in red.
- Highlights each assignment in green and each backtrack in red as the search runs.
- Provides a step delay slider and Pause, Resume, Step, Skip to end, Stop, Reset and Clear controls.
- Displays live recursive calls, assignments, backtracks, elapsed time and filled cells.
- Provides an Instant mode that runs the solver without visualisation delays.
- Verifies that each solution satisfies all Sudoku constraints and preserves the original puzzle values.

### Visualisation Approach

The visualiser observes any solver that follows the common solver interface without modifying the solver's code:

1. The solver receives a traced board, in which each row reports every cell write to a search controller.
2. Setting a cell to a value is displayed as an assignment, and resetting a cell to zero is displayed as a backtrack.
3. The search controller applies the step delay and handles Pause, Step, Skip to end and Stop requests.
4. The solver runs in a background thread, while the interface refreshes the board and statistics every 30 milliseconds.

Each board write corresponds to one visualisation step, so the number of steps equals the total number of assignments and backtracks. The visualisation does not change a solver's performance statistics.

### Adding an Algorithm to the Interface

Algorithms are listed in the `SOLVERS` dictionary in `gui.py`. The interface currently provides baseline backtracking, backtracking with MRV, and MRV with forward checking. A new algorithm is added by importing its solver function and adding one entry:

```python
SOLVERS = {
    "Baseline Backtracking": solve_backtracking,
    "Backtracking + MRV": solve_mrv,
    "MRV + Forward Checking": solve_forward_checking,
}
```

To be visualised, a solver must assign values directly to the supplied board and must not solve a copy of the board.

## Performance Metrics

| Metric | Definition |
|---|---|
| Execution Time | Time spent executing the solver, measured in seconds |
| Recursive Calls | Total number of recursive solver invocations, including the initial invocation |
| Assignments | Number of valid candidate values assigned during search |
| Backtracks | Number of assignments reversed following unsuccessful search paths |
| Success Rate | Percentage of puzzles successfully solved and validated |

## Running the Project

### Run the baseline solver

```bash
python backtracking.py
```

### Run the graphical user interface

```bash
python gui.py
```

### Run automated tests

```bash
python -m unittest test_solver.py test_visualiser.py
```

### Verify the experimental dataset

```bash
python dataset_loader.py
```

### Run the benchmark

```bash
python benchmark.py
```

Benchmark results are displayed in the terminal and exported to:

- `results/baseline_backtracking.csv`
- `results/mrv.csv`
- `results/mrv_forward_checking.csv`

Each algorithm is evaluated using the same 200 experimental
puzzles, resulting in 600 solver executions.

## Experimental Methodology

To ensure consistent algorithm comparisons:

- All algorithms must use the same 200 experimental puzzles.
- Each solver must receive an independent copy of the original puzzle.
- All algorithms must use consistent performance metric definitions.
- Final execution time comparisons should be conducted on the same computer under similar conditions.
- Solutions must satisfy all Sudoku constraints and preserve the original puzzle values.

Repeated execution time measurements are recommended for the final comparison.

### Solver Interface

Each algorithm should follow the common solver interface:

```python
def solve_algorithm(board, stats=None):
```

The solver should modify the supplied board and return `True` when a solution is found or `False` when no solution exists.

The statistics dictionary should contain:

```python
stats = {
    "recursive_calls": 0,
    "assignments": 0,
    "backtracks": 0
}
```

## Preliminary Results

## Preliminary Results

All three algorithms successfully solved and validated all
200 experimental Sudoku puzzles.

| Difficulty | Backtracking | MRV | MRV + Forward Checking |
|---|---:|---:|---:|
| Easy | 50/50 | 50/50 | 50/50 |
| Medium | 50/50 | 50/50 | 50/50 |
| Hard | 50/50 | 50/50 | 50/50 |
| Diabolical | 50/50 | 50/50 | 50/50 |
| **Overall** | **200/200** | **200/200** | **200/200** |
| **Success Rate** | **100%** | **100%** | **100%** |

Preliminary benchmarking indicates that MRV reduces the
computational effort required to solve Sudoku puzzles, while
combining MRV with forward checking further improves overall
execution efficiency.

Detailed comparative results will be presented in the final
experimental evaluation.

## Limitations

- Human difficulty ratings do not necessarily reflect computational search complexity.
- The experimental sample may not represent the entire dataset.
- Execution time may vary depending on hardware and system conditions.
- Execution times shown in the graphical user interface include visualisation and threading overhead, so reported comparisons should use `benchmark.py`.

## AI Assistance Disclosure
Ai was used to assist in structuring, debugging and developing the documentation and code.

## References

- [Sudoku Exchange Puzzle Bank](https://github.com/grantm/sudoku-exchange-puzzle-bank)
- [QQWing Sudoku](https://github.com/stephenostermiller/qqwing)
- [Sukaku Explainer](https://github.com/SudokuMonster/SukakuExplainer)