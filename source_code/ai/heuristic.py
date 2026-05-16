"""
Heuristic evaluation for Caro board states.

The evaluator scores every 4-cell window because the win condition is also
4 in a row. This keeps the heuristic easy to explain while still capturing:
  - immediate wins
  - one-move threats
  - partially built lines
  - a mild preference for central control
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.board import EMPTY, PLAYER_X, PLAYER_O

SCORE_WIN = 10_000_000
SCORE_3_IN_A_ROW = 10_000
SCORE_2_IN_A_ROW = 100
SCORE_1_IN_A_ROW = 1
MAX_HEURISTIC_SCORE = SCORE_WIN - 1
SCORE_BY_COUNT = {
    1: SCORE_1_IN_A_ROW,
    2: SCORE_2_IN_A_ROW,
    3: SCORE_3_IN_A_ROW,
    4: SCORE_WIN,
}

# Windows are dynamically initialized based on the current board size.
_CACHE_BOARD_SIZE = None
WINDOWS = []
CELL_WINDOWS = {}

def _init_windows(board_size):
    global _CACHE_BOARD_SIZE, WINDOWS, CELL_WINDOWS
    if _CACHE_BOARD_SIZE == board_size:
        return
    _CACHE_BOARD_SIZE = board_size
    WINDOWS = []
    CELL_WINDOWS = {}

    for row in range(board_size):
        for col in range(board_size):
            CELL_WINDOWS[(row, col)] = []

    for row in range(board_size):
        for col in range(board_size - 3):
            window = ((row, col), (row, col + 1), (row, col + 2), (row, col + 3))
            WINDOWS.append(window)
            for cell in window:
                CELL_WINDOWS[cell].append(window)

    for col in range(board_size):
        for row in range(board_size - 3):
            window = ((row, col), (row + 1, col), (row + 2, col), (row + 3, col))
            WINDOWS.append(window)
            for cell in window:
                CELL_WINDOWS[cell].append(window)

    for row in range(board_size - 3):
        for col in range(board_size - 3):
            main_diag = ((row, col), (row + 1, col + 1), (row + 2, col + 2), (row + 3, col + 3))
            WINDOWS.append(main_diag)
            for cell in main_diag:
                CELL_WINDOWS[cell].append(main_diag)

            anti_diag = ((row, col + 3), (row + 1, col + 2), (row + 2, col + 1), (row + 3, col))
            WINDOWS.append(anti_diag)
            for cell in anti_diag:
                CELL_WINDOWS[cell].append(anti_diag)

def heuristic(board):
    """Return a static score where positive values favor the AI player ``O``."""
    _init_windows(board.size)
    score = 0
    grid = board.grid

    for window in WINDOWS:
        x_count = 0
        o_count = 0

        # The loop is unrolled to keep the hottest evaluation path lightweight.
        v0 = grid[window[0][0]][window[0][1]]
        if v0 == PLAYER_X:
            x_count += 1
        elif v0 == PLAYER_O:
            o_count += 1

        v1 = grid[window[1][0]][window[1][1]]
        if v1 == PLAYER_X:
            x_count += 1
        elif v1 == PLAYER_O:
            o_count += 1

        v2 = grid[window[2][0]][window[2][1]]
        if v2 == PLAYER_X:
            x_count += 1
        elif v2 == PLAYER_O:
            o_count += 1

        v3 = grid[window[3][0]][window[3][1]]
        if v3 == PLAYER_X:
            x_count += 1
        elif v3 == PLAYER_O:
            o_count += 1

        # Mixed windows are ignored because neither side owns that line cleanly.
        if x_count > 0 and o_count == 0:
            score -= SCORE_BY_COUNT[x_count]
        elif o_count > 0 and x_count == 0:
            score += SCORE_BY_COUNT[o_count]

    center = board.size // 2
    for row in range(board.size):
        for col in range(board.size):
            cell = grid[row][col]
            if cell == EMPTY:
                continue

            distance = abs(row - center) + abs(col - center)
            bonus = max(0, board.size - distance)
            if cell == PLAYER_O:
                score += bonus
            elif cell == PLAYER_X:
                score -= bonus

    return max(-MAX_HEURISTIC_SCORE, min(MAX_HEURISTIC_SCORE, score))


def quick_evaluate_move(board, row, col, player):
    """Estimate a move quickly so optimized search can order branches well."""
    _init_windows(board.size)
    grid = board.grid

    # Score only the windows touching the target cell instead of the entire board.
    score_before = 0
    for window in CELL_WINDOWS[(row, col)]:
        x_count = 0
        o_count = 0
        for cell_row, cell_col in window:
            value = grid[cell_row][cell_col]
            if value == PLAYER_X:
                x_count += 1
            elif value == PLAYER_O:
                o_count += 1

        if x_count > 0 and o_count == 0:
            score_before -= SCORE_BY_COUNT[x_count]
        elif o_count > 0 and x_count == 0:
            score_before += SCORE_BY_COUNT[o_count]

    # Apply the move temporarily, evaluate local impact, then restore the board.
    grid[row][col] = player

    score_after = 0
    for window in CELL_WINDOWS[(row, col)]:
        x_count = 0
        o_count = 0
        for cell_row, cell_col in window:
            value = grid[cell_row][cell_col]
            if value == PLAYER_X:
                x_count += 1
            elif value == PLAYER_O:
                o_count += 1

        if x_count > 0 and o_count == 0:
            score_after -= SCORE_BY_COUNT[x_count]
        elif o_count > 0 and x_count == 0:
            score_after += SCORE_BY_COUNT[o_count]

    grid[row][col] = EMPTY

    # The sign is flipped depending on whose move we are ranking.
    impact = score_after - score_before if player == PLAYER_O else score_before - score_after

    center = board.size // 2
    distance = abs(row - center) + abs(col - center)
    impact += max(0, board.size - distance)
    return impact
