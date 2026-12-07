from puzzles import easy_board_1
from copy import deepcopy

def print_board(board):
    for row in board:
        for cell in row:
            print(cell if cell != 0 else ".", end=" ")
        print()

#Row constraints
def is_valid_row(board, row, num):
    for col in range(9):
        if board[row][col] == num:
            return False

    return True

#Column constraints
def is_valid_column(board, col, num):
    for row in range(9):
        if board[row][col] == num:
            return False

    return True

# 3x3 Subgrid constraints
def is_valid_subgrid(board, row, col, num):
    start_row = (row // 3) * 3
    start_col = (col // 3) * 3

    for r in range(start_row, start_row + 3):
        for c in range(start_col, start_col + 3):
            if board[r][c] == num:
                return False
    return True

def is_valid_move(board, row, col, num):
    return (
            is_valid_row(board, row, num) and
            is_valid_column(board, col, num) and
            is_valid_subgrid(board, row, col, num)
            )

def is_valid_board(board):
    # Check board dimensions
    if len(board) != 9:
        return False

    for row in board:
        if len(row) != 9:
            return False

    # Check cell values
    for row in board:
        for num in row:
            if type(num) is not int or not 0 <= num <= 9:
                return False

    # Check Sudoku constraints
    for row in range(9):
        for col in range(9):
            num = board[row][col]

            if num != 0:
                board[row][col] = 0
                valid = is_valid_move(board, row, col, num)
                board[row][col] = num

                if not valid:
                    return False
    return True

def find_empty_cell(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                return (row, col)
    return None

if __name__ == "__main__":
    board = deepcopy(easy_board_1)

    print("First empty cell:", find_empty_cell(board))

    board[0][2] = 4
    print("Next empty cell:", find_empty_cell(board))

    board[0][3] = 6
    print("Next empty cell:", find_empty_cell(board))