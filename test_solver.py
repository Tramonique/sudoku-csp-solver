import unittest
from copy import deepcopy

from sudoku import is_valid_board, find_empty_cell
from backtracking import solve_backtracking

from puzzles import (
    easy_board_1,
    solved_board,
    invalid_board,
    unsolvable_board,
    incorrect_board
)

class TestBacktracking(unittest.TestCase):

    def test_valid_puzzle(self):
        board = deepcopy(easy_board_1)

        self.assertTrue(is_valid_board(board))
        self.assertTrue(solve_backtracking(board))
        self.assertTrue(is_valid_board(board))
        self.assertIsNone(find_empty_cell(board))
        self.assertEqual(board, solved_board)

    def test_already_solved(self):
        board = deepcopy(solved_board)

        self.assertTrue(is_valid_board(board))
        self.assertTrue(solve_backtracking(board))
        self.assertEqual(board, solved_board)

    def test_invalid_board(self):
        board = deepcopy(invalid_board)

        self.assertFalse(is_valid_board(board))

    def test_unsolvable_board(self):
        board = deepcopy(unsolvable_board)

        self.assertTrue(is_valid_board(board))
        self.assertFalse(solve_backtracking(board))
        self.assertEqual(board, unsolvable_board)

    def test_incorrect_dimensions(self):
        board = deepcopy(incorrect_board)

        self.assertFalse(is_valid_board(board))

if __name__ == "__main__":
    unittest.main(verbosity=2)
