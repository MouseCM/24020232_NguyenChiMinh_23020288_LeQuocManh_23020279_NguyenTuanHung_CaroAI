"""
Rule helpers for deciding wins, draws, and highlight information.

The game uses a simple 4-in-a-row rule set on a 9x9 board and does not
apply any special blocking constraints.
"""

from .board import EMPTY, PLAYER_X, PLAYER_O, WIN_COUNT

DIRECTIONS = [
    (0, 1),
    (1, 0),
    (1, 1),
    (1, -1),
]


def count_consecutive(board, row, col, dr, dc, player):
    """Count matching stones from a start cell while walking in one direction."""
    count = 0
    r, c = row + dr, col + dc
    while 0 <= r < board.size and 0 <= c < board.size and board.grid[r][c] == player:
        count += 1
        r += dr
        c += dc
    return count


def check_win(board, row, col, player):
    """Check whether the stone at ``(row, col)`` completes a winning line."""
    for dr, dc in DIRECTIONS:
        count_forward = count_consecutive(board, row, col, dr, dc, player)
        count_backward = count_consecutive(board, row, col, -dr, -dc, player)

        # Add the played stone itself to the total line length.
        if count_forward + count_backward + 1 >= WIN_COUNT:
            return True
    return False


def check_win_full(board, player):
    """Scan the whole board for a winner when no last move is available."""
    for row in range(board.size):
        for col in range(board.size):
            if board.grid[row][col] == player and check_win(board, row, col, player):
                return True
    return False


def get_winning_cells(board, row, col, player):
    """Return the coordinates of the winning line for GUI highlighting."""
    for dr, dc in DIRECTIONS:
        cells = [(row, col)]

        r, c = row + dr, col + dc
        while 0 <= r < board.size and 0 <= c < board.size and board.grid[r][c] == player:
            cells.append((r, c))
            r += dr
            c += dc

        r, c = row - dr, col - dc
        while 0 <= r < board.size and 0 <= c < board.size and board.grid[r][c] == player:
            cells.append((r, c))
            r -= dr
            c -= dc

        if len(cells) >= WIN_COUNT:
            return cells

    return []


def check_game_over(board, last_row=None, last_col=None):
    """Return ``(is_game_over, winner)`` using fast last-move checks when possible."""
    if last_row is not None and last_col is not None:
        player = board.grid[last_row][last_col]
        if player != EMPTY and check_win(board, last_row, last_col, player):
            return True, player
    else:
        # This slower path is mainly used when validating loaded test states.
        if check_win_full(board, PLAYER_X):
            return True, PLAYER_X
        if check_win_full(board, PLAYER_O):
            return True, PLAYER_O

    if board.is_full():
        return True, EMPTY

    return False, None
