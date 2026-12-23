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
| David McLish | Performance testing, statistical analysis, comparative evaluation, analysis report generation, performance graphs, automated analysis testing and system integration verification |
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
| `analyse_results.py` | Statistical analysis, algorithm comparisons and analysis report generation |
| `generate_graphs.py` | Graphical representation of experimental results |
| `test_analysis.py` | Automated tests for statistical analysis and result processing |
| `data/puzzle_bank/` | External Sudoku dataset managed as a Git submodule |
| `results/` | Experimental benchmark results |
| `analysis/` | Generated CSV and readable text analysis reports |
| `analysis/graphs/` | Generated performance graphs |
| `.gitmodules` | Git submodule configuration |
| `README.md` | Project documentation |

## Requirements

- Python 3
- Git
- Matplotlib (required only for generating performance graphs)

The baseline implementation uses Python standard libraries and does not require additional packages.

The graphical user interface uses Tkinter, which is included with the standard Python installers for Windows and macOS. On some Linux distributions it must be installed separately (for example, `sudo apt install python3-tk`).

The statistical analysis component uses Python standard libraries. Matplotlib is only required when generating the graphical representations of the experimental results.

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

To enable performance graph generation, install Matplotlib:

```bash
python -m pip install matplotlib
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

Execution times are recorded in seconds by the benchmarking framework and converted to milliseconds in the analysis reports and performance graphs. Recursive calls, assignments and backtracks are not scaled.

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
python -m unittest discover -v
```

The automated test suite consists of:

- 8 solver correctness tests.
- 15 visualiser tests.
- 16 statistical analysis and result processing tests.

All 39 automated tests passed during final integration testing.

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

### Run the statistical analysis

```bash
python analyse_results.py
```

The analysis component processes the existing benchmark CSV files and generates statistical summaries, direct algorithm comparisons, representative puzzle results and interesting experimental cases.

The generated files are saved in the `analysis/` directory.

The benchmark does not need to be executed again if the existing result files are available.

### Generate performance graphs

```bash
python generate_graphs.py
```

The graph generation component uses the existing benchmark results and statistical analysis functions to generate five PNG images.

The generated graphs are saved in the `analysis/graphs/` directory.

Matplotlib must be installed before executing this component.

## Experimental Methodology

To ensure consistent algorithm comparisons:

- All algorithms must use the same 200 experimental puzzles.
- Each solver must receive an independent copy of the original puzzle.
- All algorithms must use consistent performance metric definitions.
- Final execution time comparisons should be conducted on the same computer under similar conditions.
- Solutions must satisfy all Sudoku constraints and preserve the original puzzle values.

The recorded experimental results are based on one execution of each algorithm per puzzle. Repeated execution time measurements are recommended for further evaluation.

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

## Experimental Results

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

### Overall Performance

The following table presents the mean performance metrics across all 200 experimental puzzles for each algorithm.

| Metric | Backtracking | MRV | MRV + Forward Checking |
|---|---:|---:|---:|
| Execution Time (ms) | 147.329 | 44.212 | 2.689 |
| Recursive Calls | 27,051.31 | 221.85 | 206.96 |
| Assignments | 27,050.31 | 220.85 | 220.85 |
| Backtracks | 26,997.36 | 167.90 | 167.90 |

### Comparative Performance

| Comparison | Target Faster | Equal | Target Slower | Aggregate Speedup |
|---|---:|---:|---:|---:|
| Backtracking to MRV | 98 | 0 | 102 | 3.33x |
| Backtracking to MRV + Forward Checking | 193 | 0 | 7 | 54.78x |
| MRV to MRV + Forward Checking | 200 | 0 | 0 | 16.44x |

The experimental results indicate that MRV substantially reduces the search effort required to solve Sudoku puzzles, while combining MRV with forward checking further improves overall execution efficiency.

MRV reduced the total number of recursive calls by approximately 99.18% compared with baseline backtracking. However, MRV was slower than backtracking on 102 individual puzzles, demonstrating that a reduction in recursive calls does not necessarily guarantee a reduction in execution time.

MRV with forward checking was faster than MRV on all 200 experimental puzzles and faster than baseline backtracking on 193 puzzles.

MRV and MRV with forward checking produced identical assignment and backtrack counts for all experimental puzzles. However, forward checking avoided a total of 2,980 recursive calls, representing a 6.72% reduction compared with MRV.

The results suggest that both variable selection and domain maintenance contribute to the overall effectiveness of the implemented search algorithms.

## Performance Analysis

The analysis component processes the 600 recorded solver executions without modifying the original benchmark results or solver implementations.

### Analysis Approach

The analysis component:

1. Loads the benchmark results for all three algorithms.
2. Validates puzzle IDs, difficulty classifications and ratings across the result files.
3. Assigns numerical puzzle identifiers while retaining the original dataset IDs.
4. Calculates overall and difficulty-specific performance statistics.
5. Compares algorithm performance on identical puzzles.
6. Identifies representative puzzles and interesting experimental cases.
7. Exports the results to CSV and readable text files.

### Puzzle Numbering

Numerical puzzle identifiers are assigned according to the baseline benchmark record order to simplify the comparison and presentation of results.

| Difficulty | Puzzle Numbers |
|---|---|
| Easy | 1–50 |
| Medium | 51–100 |
| Hard | 101–150 |
| Diabolical | 151–200 |

Each puzzle retains the same numerical identifier across all three algorithms for the recorded experimental dataset.

The original dataset IDs are preserved to support identification and reproducibility.

### Generated Analysis Reports

Each analysis report is available in CSV format for spreadsheet applications and TXT format for direct viewing in a text editor or the repository.

| Report | Description |
|---|---|
| `overall_summary.csv` / `.txt` | Overall mean, median, minimum, maximum and success rate statistics for each algorithm |
| `difficulty_summary.csv` / `.txt` | Performance statistics separated by puzzle difficulty |
| `algorithm_comparison.csv` / `.txt` | Direct comparisons between algorithms on identical puzzles |
| `representative_puzzles.csv` / `.txt` | Results for 12 selected puzzles across all three algorithms |
| `interesting_cases.csv` / `.txt` | Experimental cases demonstrating notable algorithm behaviour and exceptions |

All analysis reports are stored in the `analysis/` directory.

### Interpreting Algorithm Comparisons

The direct algorithm comparisons use a reference algorithm and a target algorithm.

Performance savings are calculated by subtracting the target algorithm's recorded value from the reference algorithm's recorded value.

- Positive savings indicate that the target algorithm required less computational effort or execution time.
- Zero savings indicate that both algorithms recorded the same value.
- Negative savings indicate that the target algorithm required more computational effort or execution time.

Execution time speedup is calculated by dividing the reference execution time by the target execution time.

- A speedup greater than 1 indicates that the target algorithm was faster.
- A speedup equal to 1 indicates equal execution times.
- A speedup below 1 indicates that the target algorithm was slower.

Aggregate speedup and percentage reductions are calculated using the total values for comparable puzzles rather than averaging individual puzzle speedups or percentage reductions.

Puzzles that were not successfully solved by both algorithms are excluded from the comparative performance summaries.

### Representative Puzzle Selection

Three puzzles are selected from each difficulty category according to the number of recursive calls made by baseline backtracking:

- The puzzle requiring the fewest recursive calls.
- The puzzle closest to the median recursive call count.
- The puzzle requiring the greatest number of recursive calls.

The same 12 selected puzzles are used for all three algorithms, producing 36 representative result records.

These puzzles illustrate the range of baseline search effort within each difficulty category. Overall conclusions are based on the complete experimental sample of 200 puzzles.

### Interesting Experimental Cases

The analysis component identifies experimental cases in which:

- Baseline backtracking requires fewer recursive calls than MRV.
- Baseline backtracking requires fewer recursive calls than MRV with forward checking.
- Baseline backtracking executes faster than MRV with forward checking.
- MRV requires fewer recursive calls but executes slower than baseline backtracking.
- MRV with forward checking executes faster despite having the same recursive call count as MRV.

The analysis also identifies the puzzle with the largest recursive call reduction from MRV to MRV with forward checking and the puzzle requiring the greatest number of baseline recursive calls.

These cases support the investigation of individual algorithm behaviour and exceptions to the general experimental trends.

### Performance Graphs

The graph generation component produces the following graphical representations of the experimental results.

| File | Description |
|---|---|
| `01_execution_time_by_difficulty.png` | Mean execution time for each algorithm across the four difficulty categories |
| `02_recursive_calls_by_difficulty.png` | Mean recursive calls for each algorithm across the four difficulty categories using a logarithmic scale |
| `03_mrv_vs_forward_checking.png` | Comparison of recursive calls, assignments and backtracks between MRV and MRV with forward checking |
| `04_forward_checking_call_reduction.png` | Mean recursive calls avoided by forward checking across the difficulty categories |
| `05_execution_time_comparisons.png` | Number of puzzles on which each target algorithm was faster, equal or slower than its reference algorithm |

The graphs are generated directly from the experimental results rather than using manually entered statistical values.

### Analysis Testing and Integration

The analysis component is tested independently using `test_analysis.py`.

The automated analysis tests verify:

- Statistical calculations and execution time conversion.
- Puzzle ID validation and consistent numerical puzzle numbering.
- Difficulty classification and grouping.
- Algorithm performance differences and percentage reductions.
- Handling of zero reference values and unsuccessful solutions.
- Representative puzzle selection.
- CSV result export.

The analysis and graph generation components operate independently of the graphical user interface and do not require changes to the solver implementations.

Final integration testing confirmed that all 39 automated tests passed, the graphical user interface remained functional and all 15 analysis reports and graph files were successfully generated.

## Limitations

- Human difficulty ratings do not necessarily reflect computational search complexity.
- The experimental sample may not represent the entire dataset.
- Execution time may vary depending on hardware and system conditions.
- Execution times shown in the graphical user interface include visualisation and threading overhead, so reported comparisons should use `benchmark.py`.
- Execution time measurements are based on a single execution per algorithm for each puzzle. Repeated measurements could improve the reliability of timing comparisons.

## AI Assistance Disclosure
AI was used to write all Python code.

Tramonique Wellington used OpenAI ChatGPT to assist with project planning, code development, testing, debugging and documentation. ChatGPT provided implementation guidance, generated Python code for portions of the constraint validation, baseline backtracking, dataset integration and benchmarking components, and explained the underlying logic. The code was implemented incrementally, executed and tested locally, with adjustments made based on the observed results. ChatGPT also assisted with repository documentation.

ChatGPT was used by David McLish to assist in developing, debugging and testing analyse_results.py, generate_graphs.py and test_analysis.py. It also assisted with interpreting experimental results and documenting the analysis component in README.md. The generated code was reviewed and tested to verify its functionality and correctness.

Claude was used by Nakeeba Bowes to fix errors in the GUI and suggest and implement extra features than could be added.

Shaun Webb used chatgpt to assist with code debugging, documentation and aiding in the implementation of mrv and forward checking techniques.
## References

- [Sudoku Exchange Puzzle Bank](https://github.com/grantm/sudoku-exchange-puzzle-bank)
- [QQWing Sudoku](https://github.com/stephenostermiller/qqwing)
- [Sukaku Explainer](https://github.com/SudokuMonster/SukakuExplainer)
