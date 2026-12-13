import time
import unittest
from copy import deepcopy

from backtracking import solve_backtracking
from mrv import solve_mrv
from forward_checking import solve_forward_checking
from puzzles import easy_board_1, solved_board, unsolvable_board
from visualiser import (
    SearchController,
    SolverRun,
    SolverStopped,
    make_traced_board,
    run_solver,
    to_plain_board,
)


def new_stats():
    return {"recursive_calls": 0, "assignments": 0, "backtracks": 0}


class TestVisualiser(unittest.TestCase):
    def test_traced_board_gives_same_result_and_stats(self):
        plain = deepcopy(easy_board_1)
        plain_stats = new_stats()
        solve_backtracking(plain, plain_stats)

        controller = SearchController()
        traced = make_traced_board(easy_board_1, controller)
        traced_stats = new_stats()
        self.assertTrue(solve_backtracking(traced, traced_stats))

        self.assertEqual(to_plain_board(traced), solved_board)
        self.assertEqual(traced_stats, plain_stats)

        # counts every assignment and every backtrack as one board write
        self.assertEqual(
            controller.write_count,
            plain_stats["assignments"] + plain_stats["backtracks"],
        )

    def test_all_solvers_work_when_visualised(self):
        # checks that every GUI solver gives the same result and stats when traced
        for solver in (solve_backtracking, solve_mrv, solve_forward_checking):
            with self.subTest(solver=solver.__name__):
                plain = deepcopy(easy_board_1)
                plain_stats = new_stats()
                solver(plain, plain_stats)

                controller = SearchController()
                traced = make_traced_board(easy_board_1, controller)
                traced_stats = new_stats()
                self.assertTrue(solver(traced, traced_stats))

                self.assertEqual(to_plain_board(traced), solved_board)
                self.assertEqual(traced_stats, plain_stats)
                self.assertEqual(
                    controller.write_count,
                    plain_stats["assignments"] + plain_stats["backtracks"],
                )

    def test_original_puzzle_is_not_modified(self):
        original = deepcopy(easy_board_1)
        run = SolverRun(solve_backtracking, easy_board_1, visualise=True)
        run.start()
        run.join(10)
        self.assertEqual(easy_board_1, original)

    def test_deepcopy_of_traced_board_is_plain(self):
        traced = make_traced_board(easy_board_1, SearchController())
        copy = deepcopy(traced)
        self.assertIs(type(copy[0]), list)
        self.assertEqual(copy, easy_board_1)

    def test_no_solution_reported(self):
        traced = make_traced_board(unsolvable_board, SearchController())
        result = run_solver(solve_backtracking, traced, new_stats())
        self.assertEqual(result["status"], "no_solution")

    def test_stop_interrupts_search(self):
        run = SolverRun(solve_backtracking, easy_board_1, visualise=True, delay=0.05)
        run.start()
        time.sleep(0.2)
        run.stop()
        run.join(2)
        self.assertFalse(run.is_running())
        self.assertEqual(run.result["status"], "stopped")

    def test_pause_and_step(self):
        run = SolverRun(solve_backtracking, easy_board_1, visualise=True)
        run.controller.pause()
        run.start()
        time.sleep(0.1)
        ctrl = run.controller
        self.assertEqual(ctrl.write_count, 1)  # blocks after the first write

        for expected in (2, 3, 4):
            ctrl.step()
            time.sleep(0.05)
            self.assertEqual(ctrl.write_count, expected)

        ctrl.resume()
        run.join(10)
        self.assertEqual(run.result["status"], "solved")
        self.assertEqual(to_plain_board(run.board), solved_board)

    def test_instant_mode(self):
        run = SolverRun(solve_backtracking, easy_board_1, visualise=False)
        run.start()
        run.join(10)
        self.assertIsNone(run.controller)
        self.assertEqual(run.result["status"], "solved")
        self.assertEqual(run.board, solved_board)

    def test_solver_exception_is_reported(self):
        def broken_solver(board, stats=None):
            raise ValueError("boom")

        result = run_solver(broken_solver, deepcopy(easy_board_1), new_stats())
        self.assertEqual(result["status"], "error")
        self.assertIn("boom", result["error"])

    def test_skip_to_end_finishes_slow_search(self):
        # a 1s delay per write would take over an hour without skipping
        run = SolverRun(solve_backtracking, easy_board_1, visualise=True, delay=1.0)
        run.start()
        time.sleep(0.1)
        run.controller.skip_to_end()
        run.join(5)
        self.assertFalse(run.is_running())
        self.assertEqual(run.result["status"], "solved")
        self.assertEqual(to_plain_board(run.board), solved_board)

    def test_skip_to_end_releases_pause(self):
        run = SolverRun(solve_backtracking, easy_board_1, visualise=True)
        run.controller.pause()
        run.start()
        time.sleep(0.1)
        run.controller.skip_to_end()
        run.join(5)
        self.assertEqual(run.result["status"], "solved")

    def test_paused_time_is_tracked(self):
        run = SolverRun(solve_backtracking, easy_board_1, visualise=True)
        run.controller.pause()
        run.start()
        time.sleep(0.3)
        self.assertGreaterEqual(run.paused_time(), 0.29)  # counts a pause in progress
        run.controller.resume()
        run.join(10)

        paused = run.paused_time()
        self.assertGreaterEqual(paused, 0.29)
        # the solving time without the pause is far below the 0.3 s paused
        self.assertLess(run.result["time"] - paused, 0.25)

    def test_paused_time_stops_growing_after_resume(self):
        ctrl = SearchController()
        ctrl.pause()
        time.sleep(0.1)
        ctrl.resume()
        first = ctrl.paused_time()
        time.sleep(0.1)
        self.assertEqual(ctrl.paused_time(), first)

    def test_instant_mode_has_no_paused_time(self):
        run = SolverRun(solve_backtracking, easy_board_1, visualise=False)
        self.assertEqual(run.paused_time(), 0.0)

    def test_stop_while_paused(self):
        ctrl = SearchController()
        ctrl.pause()
        ctrl.stop()
        with self.assertRaises(SolverStopped):
            ctrl.on_write(0, 0, 0, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
