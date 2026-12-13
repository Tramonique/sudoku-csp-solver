from mrv import get_domain


# Initialise the domains of all empty cells
def initialise_domains(board):
    domains = {}

    # Traverse the Sudoku board
    for row in range(9):
        for col in range(9):

            # Store the valid values for each empty cell
            if board[row][col] == 0:
                domains[(row, col)] = get_domain(board, row, col)

    return domains

# Identifies all neighbouring cells affected by an assignment
def get_peers(row, col):
    peers = set()

    # Add cells in the same row
    for c in range(9):
        peers.add((row, c))

    # Add cells in the same column
    for r in range(9):
        peers.add((r, col))

    # Determine the starting position of the 3x3 subgrid
    start_row = (row // 3) * 3
    start_col = (col // 3) * 3

    # Add cells in the same subgrid
    for r in range(start_row, start_row + 3):
        for c in range(start_col, start_col + 3):
            peers.add((r, c))

    # Remove the selected cell from its own peers
    peers.discard((row, col))

    return peers

# Removes the assigned value from the domains of neighbouring cells
def forward_check(domains, row, col, num):

    # Identify all cells affected by the assignment
    peers = get_peers(row, col)

    for peer in peers:

        # Only consider unassigned cells
        if peer in domains:

            # Remove the assigned value from the peer's domain
            if num in domains[peer]:
                domains[peer].remove(num)

                # An empty domain indicates a dead end
                if len(domains[peer]) == 0:
                    return False

    # All affected cells still have valid values
    return True

# Selects the unassigned cell with the smallest remaining domain
def select_mrv_cell(domains):
    best_cell = None
    min_values = 10

    # Examine the remaining unassigned cells
    for cell in domains:

        # Update the cell with the smallest domain
        if len(domains[cell]) < min_values:
            min_values = len(domains[cell])
            best_cell = cell

        # An empty domain indicates a dead end
        if min_values == 0:
            return best_cell

    # Returns None if all cells have been assigned
    return best_cell

# Solves Sudoku using backtracking, MRV and forward checking
def solve_forward_checking(board, stats=None, domains=None):

    # Initialise performance statistics on the first call
    if stats is None:
        stats = {
            "recursive_calls": 0,
            "assignments": 0,
            "backtracks": 0
        }

    # Initialise domains on the first call
    if domains is None:
        domains = initialise_domains(board)

    stats["recursive_calls"] += 1

    # Select the cell with the smallest remaining domain
    empty_cell = select_mrv_cell(domains)

    # Base case: all cells have been assigned
    if empty_cell is None:
        return True

    row, col = empty_cell

    # Attempt each remaining valid value
    for num in domains[empty_cell]:

        board[row][col] = num
        stats["assignments"] += 1

        # Copy domains to preserve the original search state
        new_domains = {
            cell: values.copy()
            for cell, values in domains.items()
        }

        # Remove the assigned cell from the unassigned domains
        del new_domains[empty_cell]

        # Continue searching only if forward checking succeeds
        if forward_check(new_domains, row, col, num):
            if solve_forward_checking(board, stats, new_domains):
                return True

        # Undo the assignment if it leads to a dead end
        board[row][col] = 0
        stats["backtracks"] += 1

    # No valid assignment leads to a solution
    return False