from sudoku import find_empty_cell, is_valid_move
from time import perf_counter


def solve_backtracking(board, stats=None):

    if stats is None:
        stats = {
            "recursive_calls": 0,
            "assignments": 0,
            "backtracks": 0
        }

    stats["recursive_calls"] += 1

    empty_cell = find_empty_cell(board)

    # Base case
    if empty_cell is None:
        return True

    row, col = empty_cell

    for num in range(1, 10):

        if is_valid_move(board, row, col, num):

            board[row][col] = num
            stats["assignments"] += 1

            if solve_backtracking(board, stats):
                return True

            board[row][col] = 0
            stats["backtracks"] += 1

    return False

if __name__ == "__main__":
    from puzzles import easy_board_1
    from sudoku import print_board, is_valid_board
    from copy import deepcopy

    board = deepcopy(easy_board_1)

    stats = {
        "recursive_calls": 0,
        "assignments": 0,
        "backtracks": 0
    }

    print("Original puzzle:")
    print_board(board)

    if not is_valid_board(board):
        print("Invalid Sudoku board.")

    else:
        start_time = perf_counter()

        solved = solve_backtracking(board, stats)

        end_time = perf_counter()
        execution_time = end_time - start_time

        if solved:
            print("\nSolved puzzle:")
            print_board(board)
        else:
            print("\nNo solution exists.")

        print("\nPerformance Statistics:")
        print(f"Execution time: {execution_time:.6f} seconds")
        print(f"Recursive calls: {stats['recursive_calls']}")
        print(f"Assignments: {stats['assignments']}")
        print(f"Backtracks: {stats['backtracks']}")
