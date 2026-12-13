from sudoku import is_valid_move


# Returns all possible valid values for an empty cell
def get_domain(board, row, col):
    domain = []

    # Check which numbers satisfy the Sudoku constraints
    for num in range(1, 10):
        if is_valid_move(board, row, col, num):
            domain.append(num)

    return domain

# Selects the empty cell with the fewest remaining valid values
def find_mrv_cell(board):
    best_cell = None
    min_values = 10

    # Traverse all cells in the Sudoku board
    for row in range(9):
        for col in range(9):
            # Only consider empty cells
            if board[row][col] == 0:
                domain = get_domain(board, row, col)

                # Update the cell with the smallest domain
                if len(domain) < min_values:
                    min_values = len(domain)
                    best_cell = (row, col)

                # A domain of zero indicates a dead end
                if min_values == 0:
                    return best_cell

    # Returns None if there are no empty cells
    return best_cell

# Solves Sudoku using backtracking with the MRV heuristic
def solve_mrv(board, stats=None):

    # Initialise performance statistics on the first call
    if stats is None:
        stats = {
            "recursive_calls": 0,
            "assignments": 0,
            "backtracks": 0
        }

    stats["recursive_calls"] += 1

    # Select the empty cell with the smallest domain
    empty_cell = find_mrv_cell(board)

    # Base case: no empty cells remain
    if empty_cell is None:
        return True

    row, col = empty_cell

    # Retrieve the valid values for the selected cell
    domain = get_domain(board, row, col)

    # Attempt each possible value
    for num in domain:

        board[row][col] = num
        stats["assignments"] += 1

        # Recursively solve the remaining puzzle
        if solve_mrv(board, stats):
            return True

        # Undo the assignment if it leads to a dead end
        board[row][col] = 0
        stats["backtracks"] += 1

    # No valid assignment leads to a solution
    return False