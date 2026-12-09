"""
provides the graphical user interface and algorithm visualisation for the
Sudoku solver.

starts with:
    python gui.py

Features:
- loads the example puzzles or any puzzle from the experimental dataset.
- lets the user enter or edit a puzzle by clicking a cell and typing 1-9
  (0 / Delete clears).
- offers a choice of solving algorithm (any solver that follows the common
  interface).
- shows the search live: assignments in green, backtracks in red.
- controls the speed and lets the user pause, single-step, stop and reset
  the search.
- displays live statistics: recursive calls, assignments, backtracks and time.
- uses only the Python standard library (Tkinter).
"""

import tkinter as tk
from tkinter import ttk, messagebox
from time import perf_counter

from sudoku import is_valid_board, is_valid_move, find_empty_cell
from puzzles import easy_board_1, unsolvable_board
from backtracking import solve_backtracking
from visualiser import SolverRun, to_plain_board

# ---------------------------------------------------------------------------
# SOLVER REGISTRY
# ---------------------------------------------------------------------------
# every solver follows the common interface:
#     def solve_algorithm(board, stats=None) -> bool
#
# adding a new algorithm to the GUI takes an import and one line here, e.g.
#     from mrv_forward_checking import solve_mrv_forward_checking
#
#     SOLVERS["MRV + Forward Checking"] = solve_mrv_forward_checking
SOLVERS = {
    "Baseline Backtracking": solve_backtracking,
}

# ---------------------------------------------------------------------------
# PUZZLE SOURCES
# ---------------------------------------------------------------------------
EXAMPLE_PUZZLES = {
    "Example: Easy board": easy_board_1,
    "Example: Unsolvable board": unsolvable_board,
}
DATASET_DIFFICULTIES = ("easy", "medium", "hard", "diabolical")
EMPTY_SOURCE = "Empty board (enter your own)"

PUZZLE_SOURCES = (
    list(EXAMPLE_PUZZLES)
    + [f"Dataset: {d}" for d in DATASET_DIFFICULTIES]
    + [EMPTY_SOURCE]
)
DATASET_SIZE = 50

# ---------------------------------------------------------------------------
# APPEARANCE
# ---------------------------------------------------------------------------
CELL = 54
MARGIN = 12
GRID_SIZE = CELL * 9

COLOURS = {
    "bg": "#ffffff",
    "box_alt": "#f3f5f9",
    "thin_line": "#b8bfcc",
    "thick_line": "#1f2937",
    "given": "#111827",
    "filled": "#1d4ed8",
    "conflict": "#dc2626",
    "selected": "#fde68a",
    "assign": "#bbf7d0",
    "backtrack": "#fecaca",
}

POLL_MS = 30  # sets how often the GUI refreshes while solving
DEFAULT_DELAY_MS = 40  # sets the default pause after each assignment/backtrack


class SudokuApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku CSP Solver - Algorithm Visualiser")
        self.root.resizable(False, False)

        self.puzzle = to_plain_board(easy_board_1)  # holds the unsolved puzzle
        self.display = to_plain_board(self.puzzle)  # holds what the canvas draws
        self.selected = None  # stores the selected (row, col) or None
        self.run = None  # tracks the active SolverRun
        self.highlight = None  # stores the highlighted (row, col, kind)

        self._build_layout()
        self._draw_grid()
        self.refresh_board()
        self._update_controls()

        self.root.bind("<Key>", self.on_key)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ------------------------------------------------------------------
    # LAYOUT
    # ------------------------------------------------------------------
    def _build_layout(self):
        outer = ttk.Frame(self.root, padding=12)
        outer.grid()

        # BOARD
        size = GRID_SIZE + 2 * MARGIN
        self.canvas = tk.Canvas(
            outer, width=size, height=size, bg=COLOURS["bg"], highlightthickness=0
        )
        self.canvas.grid(row=0, column=0, rowspan=2, sticky="n")
        self.canvas.bind("<Button-1>", self.on_click)

        panel = ttk.Frame(outer, padding=(16, 0, 0, 0))
        panel.grid(row=0, column=1, sticky="n")

        # PUZZLE SELECTION
        puzzle_box = ttk.LabelFrame(panel, text="Puzzle", padding=8)
        puzzle_box.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        self.source_var = tk.StringVar(value=PUZZLE_SOURCES[0])
        self.source_menu = ttk.Combobox(
            puzzle_box,
            textvariable=self.source_var,
            values=PUZZLE_SOURCES,
            state="readonly",
            width=30,
        )
        self.source_menu.grid(row=0, column=0, columnspan=3, sticky="ew")
        self.source_menu.bind("<<ComboboxSelected>>", lambda e: self._update_controls())

        ttk.Label(puzzle_box, text="Dataset puzzle #").grid(
            row=1, column=0, sticky="w", pady=(6, 0)
        )
        self.index_var = tk.IntVar(value=1)
        self.index_spin = ttk.Spinbox(
            puzzle_box, from_=1, to=DATASET_SIZE, textvariable=self.index_var, width=5
        )
        self.index_spin.grid(row=1, column=1, sticky="w", pady=(6, 0))
        self.load_btn = ttk.Button(puzzle_box, text="Load", command=self.load_puzzle)
        self.load_btn.grid(row=1, column=2, sticky="e", pady=(6, 0))

        self.puzzle_info = ttk.Label(puzzle_box, text="", foreground="#4b5563")
        self.puzzle_info.grid(row=2, column=0, columnspan=3, sticky="w", pady=(6, 0))

        # ALGORITHM & MODE
        algo_box = ttk.LabelFrame(panel, text="Algorithm", padding=8)
        algo_box.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        self.algo_var = tk.StringVar(value=next(iter(SOLVERS)))
        self.algo_menu = ttk.Combobox(
            algo_box,
            textvariable=self.algo_var,
            values=list(SOLVERS),
            state="readonly",
            width=30,
        )
        self.algo_menu.grid(row=0, column=0, columnspan=2, sticky="ew")

        self.mode_var = tk.StringVar(value="visualise")
        self.mode_vis = ttk.Radiobutton(
            algo_box, text="Visualise search", value="visualise", variable=self.mode_var
        )
        self.mode_vis.grid(row=1, column=0, sticky="w", pady=(6, 0))
        self.mode_fast = ttk.Radiobutton(
            algo_box, text="Instant (timed)", value="instant", variable=self.mode_var
        )
        self.mode_fast.grid(row=1, column=1, sticky="w", pady=(6, 0))

        ttk.Label(algo_box, text="Delay per step (ms)").grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(6, 0)
        )
        self.delay_var = tk.IntVar(value=DEFAULT_DELAY_MS)
        self.delay_scale = tk.Scale(
            algo_box,
            from_=0,
            to=500,
            orient="horizontal",
            variable=self.delay_var,
            length=230,
            showvalue=True,
            command=self.on_delay_change,
        )
        self.delay_scale.grid(row=3, column=0, columnspan=2, sticky="ew")

        # CONTROLS
        ctrl = ttk.LabelFrame(panel, text="Controls", padding=8)
        ctrl.grid(row=2, column=0, sticky="ew", pady=(0, 8))

        self.solve_btn = ttk.Button(ctrl, text="Solve", command=self.solve)
        self.pause_btn = ttk.Button(ctrl, text="Pause", command=self.toggle_pause)
        self.step_btn = ttk.Button(ctrl, text="Step", command=self.step)
        self.stop_btn = ttk.Button(ctrl, text="Stop", command=self.stop)
        self.reset_btn = ttk.Button(ctrl, text="Reset", command=self.reset)
        self.clear_btn = ttk.Button(ctrl, text="Clear", command=self.clear)
        self.skip_btn = ttk.Button(ctrl, text="Skip to end", command=self.skip_to_end)

        buttons = [
            self.solve_btn,
            self.pause_btn,
            self.step_btn,
            self.stop_btn,
            self.reset_btn,
            self.clear_btn,
        ]

        for i, btn in enumerate(buttons):
            btn.grid(row=i // 3, column=i % 3, padx=2, pady=2, sticky="ew")

        self.skip_btn.grid(row=2, column=0, columnspan=3, padx=2, pady=2, sticky="ew")

        # STATISTICS
        stats_box = ttk.LabelFrame(panel, text="Statistics", padding=8)
        stats_box.grid(row=3, column=0, sticky="ew", pady=(0, 8))

        self.stat_vars = {}
        rows = [
            ("recursive_calls", "Recursive calls"),
            ("assignments", "Assignments"),
            ("backtracks", "Backtracks"),
            ("time", "Time (s)"),
            ("filled", "Cells filled"),
        ]

        for i, (key, label) in enumerate(rows):
            ttk.Label(stats_box, text=label + ":").grid(row=i, column=0, sticky="w")
            var = tk.StringVar(value="-")
            ttk.Label(stats_box, textvariable=var, width=14, anchor="e").grid(
                row=i, column=1, sticky="e"
            )
            self.stat_vars[key] = var

        # LEGEND
        legend = ttk.LabelFrame(panel, text="Legend", padding=8)
        legend.grid(row=4, column=0, sticky="ew", pady=(0, 8))
        items = [
            (COLOURS["assign"], "Value assigned"),
            (COLOURS["backtrack"], "Assignment undone (backtrack)"),
            (COLOURS["selected"], "Selected cell (editing)"),
        ]

        for i, (colour, text) in enumerate(items):
            swatch = tk.Canvas(
                legend,
                width=14,
                height=14,
                highlightthickness=1,
                highlightbackground="#9ca3af",
                bg=colour,
            )
            swatch.grid(row=i, column=0, padx=(0, 6), pady=1)
            ttk.Label(legend, text=text).grid(row=i, column=1, sticky="w")
        ttk.Label(
            legend,
            text="Black = given   Blue = solver   Red = conflict",
            foreground="#4b5563",
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(4, 0))

        # STATUS BAR
        self.status_var = tk.StringVar(
            value="Load a puzzle or click a cell to edit, then press Solve."
        )
        ttk.Label(
            outer,
            textvariable=self.status_var,
            wraplength=GRID_SIZE,
            foreground="#374151",
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))

    # ------------------------------------------------------------------
    # BOARD DRAWING
    # ------------------------------------------------------------------
    def _draw_grid(self):
        # creates the canvas items once; later updates use itemconfig
        self.cell_rects = {}
        self.cell_texts = {}

        for r in range(9):
            for c in range(9):
                x0 = MARGIN + c * CELL
                y0 = MARGIN + r * CELL
                self.cell_rects[r, c] = self.canvas.create_rectangle(
                    x0,
                    y0,
                    x0 + CELL,
                    y0 + CELL,
                    fill=self._base_colour(r, c),
                    outline="",
                )
                self.cell_texts[r, c] = self.canvas.create_text(
                    x0 + CELL / 2, y0 + CELL / 2, text="", font=("Helvetica", 20)
                )

        for i in range(10):
            thick = i % 3 == 0
            colour = COLOURS["thick_line"] if thick else COLOURS["thin_line"]
            width = 3 if thick else 1
            p = MARGIN + i * CELL
            self.canvas.create_line(
                MARGIN, p, MARGIN + GRID_SIZE, p, fill=colour, width=width
            )
            self.canvas.create_line(
                p, MARGIN, p, MARGIN + GRID_SIZE, fill=colour, width=width
            )

    @staticmethod
    def _base_colour(r, c):
        box = (r // 3 + c // 3) % 2
        return COLOURS["box_alt"] if box else COLOURS["bg"]

    def refresh_board(self):
        editing = self.run is None

        for r in range(9):
            for c in range(9):
                value = self.display[r][c]
                given = self.puzzle[r][c] != 0

                fill = self._base_colour(r, c)
                if self.highlight and self.highlight[:2] == (r, c):
                    fill = COLOURS[self.highlight[2]]
                elif editing and self.selected == (r, c):
                    fill = COLOURS["selected"]
                self.canvas.itemconfig(self.cell_rects[r, c], fill=fill)

                if value == 0:
                    text, colour, weight = "", COLOURS["given"], "normal"
                elif given:
                    text, colour, weight = str(value), COLOURS["given"], "bold"
                    if editing and not self._cell_is_consistent(r, c):
                        colour = COLOURS["conflict"]
                else:
                    text, colour, weight = str(value), COLOURS["filled"], "normal"

                self.canvas.itemconfig(
                    self.cell_texts[r, c],
                    text=text,
                    fill=colour,
                    font=("Helvetica", 20, weight),
                )

    # returns True if the given at (r, c) does not clash with another given
    def _cell_is_consistent(self, r, c):

        num = self.puzzle[r][c]
        self.puzzle[r][c] = 0
        ok = is_valid_move(self.puzzle, r, c, num)
        self.puzzle[r][c] = num
        return ok

    # ------------------------------------------------------------------
    # PUZZLE LOADING & EDITING
    # ------------------------------------------------------------------
    def load_puzzle(self):
        if self.run:
            return

        source = self.source_var.get()

        if source in EXAMPLE_PUZZLES:
            board = EXAMPLE_PUZZLES[source]
            info = source.replace("Example: ", "")
        elif source == EMPTY_SOURCE:
            board = [[0] * 9 for _ in range(9)]
            info = "Empty board - click a cell and type 1-9."
        else:
            difficulty = source.replace("Dataset: ", "")
            try:
                index = int(self.index_var.get())
            except (tk.TclError, ValueError):
                messagebox.showerror(
                    "Invalid number", f"Enter a puzzle number from 1 to {DATASET_SIZE}."
                )
                return
            if not 1 <= index <= DATASET_SIZE:
                messagebox.showerror(
                    "Invalid number", f"Enter a puzzle number from 1 to {DATASET_SIZE}."
                )
                return
            try:
                from dataset_loader import load_puzzles

                puzzle = load_puzzles(difficulty, index)[index - 1]
            except (OSError, IndexError) as exc:
                messagebox.showerror(
                    "Dataset not available",
                    "Could not load the puzzle bank.\n\n"
                    "Make sure the dataset submodule is initialised:\n"
                    "git submodule update --init --recursive\n\n"
                    f"Details: {exc}",
                )
                return
            board = puzzle["board"]
            info = (
                f"{puzzle['id']}  |  {difficulty}  |  " f"rating {puzzle['rating']:.1f}"
            )

        self.puzzle = to_plain_board(board)
        self.puzzle_info.config(text=info)
        self.reset()
        self.status_var.set("Puzzle loaded. Press Solve to start.")

    def on_click(self, event):
        if self.run:
            return

        c = int((event.x - MARGIN) // CELL)
        r = int((event.y - MARGIN) // CELL)

        if 0 <= r < 9 and 0 <= c < 9:
            self.selected = None if self.selected == (r, c) else (r, c)
            self.refresh_board()

    def on_key(self, event):
        if self.run or self.selected is None:
            return

        r, c = self.selected
        moves = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}

        if event.keysym in moves:
            dr, dc = moves[event.keysym]
            self.selected = ((r + dr) % 9, (c + dc) % 9)
        elif event.char and event.char in "123456789":
            self._set_given(r, c, int(event.char))
        elif event.char == "0" or event.keysym in ("BackSpace", "Delete"):
            self._set_given(r, c, 0)
        elif event.keysym == "Escape":
            self.selected = None
        else:
            return

        self.refresh_board()

    def _set_given(self, r, c, value):
        self.puzzle[r][c] = value
        self.display = to_plain_board(self.puzzle)
        self.highlight = None
        self.puzzle_info.config(text="Custom puzzle")
        self._clear_stats()

    # ------------------------------------------------------------------
    # SOLVING
    # ------------------------------------------------------------------
    def solve(self):
        if self.run:
            return

        if not is_valid_board(to_plain_board(self.puzzle)):
            messagebox.showerror(
                "Invalid puzzle",
                "The puzzle breaks a Sudoku rule (conflicting numbers are "
                "shown in red). Fix it before solving.",
            )
            return

        solver = SOLVERS[self.algo_var.get()]
        visualise = self.mode_var.get() == "visualise"

        self.selected = None
        self.highlight = None
        self.run = SolverRun(
            solver, self.puzzle, visualise=visualise, delay=self.delay_var.get() / 1000
        )
        self.run.start()

        if visualise:
            self.status_var.set(f"Visualising {self.algo_var.get()}...")
        else:
            self.status_var.set(
                f"Solving with {self.algo_var.get()} "
                "(board updates live, no step delay)..."
            )

        self._update_controls()
        self._poll()

    def _poll(self):
        run = self.run

        if run is None:
            return

        self.display = to_plain_board(run.board)

        if run.controller and run.controller.last_write:
            r, c, _old, new = run.controller.last_write
            self.highlight = (r, c, "assign" if new else "backtrack")

        self._show_stats(run, perf_counter() - run.start_time)
        self.refresh_board()

        if run.is_running():
            self.root.after(POLL_MS, self._poll)
        else:
            self._finish()

    def _finish(self):
        run = self.run
        result = run.result
        self.display = to_plain_board(run.board)
        self.highlight = None
        self._show_stats(run, result["time"])

        name = self.algo_var.get()
        status = result["status"]

        if status == "solved":
            if self._solution_is_correct(run.original, self.display):
                msg = f"Solved with {name} - solution verified."
            else:
                msg = f"{name} reported success but the solution is INVALID."
        elif status == "no_solution":
            msg = f"{name}: no solution exists for this puzzle."
        elif status == "stopped":
            msg = "Search stopped. Press Reset to restore the puzzle."
        else:
            msg = f"Solver error: {result['error']}"

        if run.controller and status != "stopped":
            msg += (
                "  (Time includes visualisation delays; use Instant mode for timing.)"
            )

        self.status_var.set(msg)
        self.run = None
        self._update_controls()
        self.refresh_board()

    @staticmethod
    def _solution_is_correct(original, board):
        return (
            find_empty_cell(board) is None
            and is_valid_board(to_plain_board(board))
            and all(
                original[r][c] in (0, board[r][c]) for r in range(9) for c in range(9)
            )
        )

    def _show_stats(self, run, elapsed):
        for key in ("recursive_calls", "assignments", "backtracks"):
            self.stat_vars[key].set(f"{run.stats.get(key, 0):,}")

        self.stat_vars["time"].set(f"{elapsed:.4f}")
        filled = sum(1 for row in run.board for v in row if v)
        self.stat_vars["filled"].set(f"{filled} / 81")

    def _clear_stats(self):
        for var in self.stat_vars.values():
            var.set("-")

    # ------------------------------------------------------------------
    # CONTROL BUTTONS
    # ------------------------------------------------------------------
    def toggle_pause(self):
        if not (self.run and self.run.controller):
            return

        ctrl = self.run.controller

        if ctrl.paused:
            ctrl.resume()
            self.status_var.set("Resumed.")
        else:
            ctrl.pause()
            self.status_var.set(
                "Paused. Press Step to advance one move, " "or Resume to continue."
            )

        self._update_controls()

    def step(self):
        if self.run and self.run.controller and self.run.controller.paused:
            self.run.controller.step()

    def stop(self):
        if self.run:
            self.run.stop()

    # finishes the visualised search at full speed
    def skip_to_end(self):
        if self.run and self.run.controller:
            self.run.controller.skip_to_end()
            self.status_var.set("Skipping to the end of the search...")
            self._update_controls()

    # restores the current puzzle to its unsolved state
    def reset(self):
        if self.run:
            return

        self.display = to_plain_board(self.puzzle)
        self.highlight = None
        self.selected = None
        self._clear_stats()
        self.refresh_board()
        self._update_controls()

    # starts from an empty board
    def clear(self):
        if self.run:
            return

        self.puzzle = [[0] * 9 for _ in range(9)]
        self.puzzle_info.config(text="Empty board - click a cell and type 1-9.")
        self.status_var.set("Board cleared. Click a cell and type 1-9.")
        self.reset()

    def on_delay_change(self, _value):
        if self.run and self.run.controller:
            self.run.controller.set_delay(self.delay_var.get() / 1000)

    def _update_controls(self):
        running = self.run is not None
        visual = running and self.run.controller is not None
        paused = visual and self.run.controller.paused
        skipping = visual and self.run.controller.skipping

        def state(enabled):
            return "normal" if enabled else "disabled"

        self.solve_btn.config(state=state(not running))
        self.pause_btn.config(
            state=state(visual and not skipping), text="Resume" if paused else "Pause"
        )
        self.step_btn.config(state=state(paused))
        self.skip_btn.config(state=state(visual and not skipping))
        self.stop_btn.config(state=state(visual))
        self.reset_btn.config(state=state(not running))
        self.clear_btn.config(state=state(not running))
        self.load_btn.config(state=state(not running))

        idle = "disabled" if running else "readonly"
        self.source_menu.config(state=idle)
        self.algo_menu.config(state=idle)
        for widget in (self.mode_vis, self.mode_fast):
            widget.config(state=state(not running))

        is_dataset = self.source_var.get().startswith("Dataset:")
        self.index_spin.config(state=state(is_dataset and not running))

    def on_close(self):
        if self.run:
            self.run.stop()

        self.root.destroy()


def main():
    root = tk.Tk()
    SudokuApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
