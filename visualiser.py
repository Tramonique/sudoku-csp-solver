"""
provides search visualisation support for the Sudoku solvers.

this module lets the GUI watch ANY solver that follows the common
solver interface described in the README:

    def solve_algorithm(board, stats=None) -> bool

without changing the solver's code. it works by handing the solver a
"traced" board: each row is a list subclass that reports every cell
write (assignment or backtrack) to a SearchController. the controller
slows the search down, pauses it, single-steps it, or stops it.

the solver runs in a background thread; the GUI only reads the board
and the controller's state, so the worker thread never touches Tkinter.

this file contains no Tkinter code, so it runs in unit tests without a
display.
"""

import threading
from copy import deepcopy
from time import perf_counter


# signals a stop inside the solver thread when the user presses Stop
class SolverStopped(Exception):
    pass


# coordinates pacing (speed / pause / step / stop) of a traced solver
class SearchController:
    def __init__(self, delay=0.0):
        self._cond = threading.Condition()
        self.delay = delay  # sets the seconds to wait after each write
        self.paused = False
        self.stopped = False
        self.skipping = False  # set by skip_to_end(); bypasses all pacing
        self._pending_steps = 0

        # tracks time spent paused so the GUI timer can leave it out
        self._paused_since = None
        self._paused_total = 0.0

        # stores the information the GUI reads to draw highlights
        self.last_write = None  # holds (row, col, old_value, new_value)
        self.write_count = 0

    # ----- called from the GUI thread ----

    def pause(self):
        with self._cond:
            if not self.paused:
                self.paused = True
                self._paused_since = perf_counter()

    def resume(self):
        with self._cond:
            self._end_pause()
            self.paused = False
            self._cond.notify_all()

    # allows exactly one more board write while paused
    def step(self):
        with self._cond:
            self._pending_steps += 1
            self._cond.notify_all()

    def stop(self):
        with self._cond:
            self._end_pause()
            self.stopped = True
            self._cond.notify_all()

    def set_delay(self, seconds):
        self.delay = max(0.0, seconds)

    # lets the solver run at full speed until it finishes
    def skip_to_end(self):
        with self._cond:
            self._end_pause()
            self.skipping = True
            self.paused = False
            self._cond.notify_all()

    # returns the total seconds spent paused, including a pause still in progress
    def paused_time(self):
        with self._cond:
            total = self._paused_total
            if self._paused_since is not None:
                total += perf_counter() - self._paused_since
            return total

    # adds the current pause to the total; callers hold the lock
    def _end_pause(self):
        if self._paused_since is not None:
            self._paused_total += perf_counter() - self._paused_since
            self._paused_since = None

    # ----- called from the solver thread -----

    def on_write(self, row, col, old, new):
        self.last_write = (row, col, old, new)
        self.write_count += 1

        if self.skipping:
            if (
                self.stopped
            ):  # skips the lock and the delay so the search runs at full speed
                raise SolverStopped()
            return

        with self._cond:
            if self.stopped:
                raise SolverStopped()

            if self.paused:
                while self.paused and self._pending_steps == 0 and not self.stopped:
                    self._cond.wait()
                if self.stopped:
                    raise SolverStopped()
                if self.paused:
                    self._pending_steps -= 1
                return

            if self.delay > 0:
                self._cond.wait(
                    timeout=self.delay
                )  # sleeps interruptibly and wakes early on stop, pause or resume

                if self.stopped:
                    raise SolverStopped()


# reports every cell write in a board row to a SearchController
class TracingRow(list):
    def __init__(self, values, row_index, controller):
        super().__init__(values)
        self.row_index = row_index
        self.controller = controller

    def __setitem__(self, col, value):
        old = self[col]
        super().__setitem__(col, value)
        if isinstance(col, int):
            self.controller.on_write(self.row_index, col, old, value)

    # returns plain lists so copies made by a solver stay untraced
    def __deepcopy__(self, memo):
        return [deepcopy(v, memo) for v in self]


# wraps a 9x9 board so every write reaches the controller
def make_traced_board(board, controller):
    return [TracingRow(row, r, controller) for r, row in enumerate(board)]


# returns a snapshot of the board's values as ordinary lists
def to_plain_board(board):
    return [list(row) for row in board]


# runs a solver and reports the outcome:
#
# returns a dict with:
#   status: "solved", "no_solution", "stopped" or "error"
#   time:   seconds spent inside the solver
#   error:  error message (only when status is "error")
def run_solver(solver, board, stats):
    start = perf_counter()

    try:
        solved = solver(board, stats)
        status = "solved" if solved else "no_solution"
        error = None
    except SolverStopped:
        status, error = "stopped", None
    except RecursionError:
        status, error = "error", "Maximum recursion depth exceeded."
    except Exception as exc:  # reports solver bugs instead of crashing the GUI
        status, error = "error", f"{type(exc).__name__}: {exc}"

    return {"status": status, "time": perf_counter() - start, "error": error}


# runs a solver in a background thread
class SolverRun:
    def __init__(self, solver, board, visualise=True, delay=0.0):
        self.original = to_plain_board(board)
        self.stats = {"recursive_calls": 0, "assignments": 0, "backtracks": 0}
        self.controller = SearchController(delay) if visualise else None

        if visualise:
            self.board = make_traced_board(self.original, self.controller)
        else:
            self.board = to_plain_board(self.original)

        self.result = None
        self._solver = solver
        self._thread = threading.Thread(target=self._run, daemon=True)

    def _run(self):
        self.result = run_solver(self._solver, self.board, self.stats)

    def start(self):
        self.start_time = perf_counter()
        self._thread.start()

    # returns the seconds spent paused (always 0 in instant mode)
    def paused_time(self):
        return self.controller.paused_time() if self.controller else 0.0

    def is_running(self):
        return self._thread.is_alive()

    def join(self, timeout=None):
        self._thread.join(timeout)

    def stop(self):
        if self.controller:
            self.controller.stop()
