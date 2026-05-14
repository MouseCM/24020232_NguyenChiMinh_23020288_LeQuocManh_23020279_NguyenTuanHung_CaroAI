"""
Rules module - Gomoku rule validation logic.

Checks for win conditions across 4 directions:
  - Horizontal: (0, 1)
  - Vertical: (1, 0)
  - Main Diagonal: (1, 1)
  - Anti-Diagonal: (1, -1)

Win condition: 4 consecutive pieces in any direction.
No double-open-ended strict rules apply.
"""

from .board import EMPTY, PLAYER_X, PLAYER_O, WIN_COUNT

# 4 directional vectors: (delta_row, delta_col)
DIRECTIONS = [
    (0, 1),   # Horizontal
    (1, 0),   # Vertical
    (1, 1),   # Main Diagonal
    (1, -1),  # Anti-Diagonal
]


def count_consecutive(board, row, col, dr, dc, player):
    """
    Counts consecutive pieces of a specific player in a given direction.
    Does not include the starting cell (row, col).
    """
    count = 0
    r, c = row + dr, col + dc
    while (0 <= r < board.size and 
           0 <= c < board.size and 
           board.grid[r][c] == player):
        count += 1
        r += dr
        c += dc
    return count


def check_win(board, row, col, player):
    """
    Checks if placing a piece at (row, col) results in a win.
    Counts pieces in both the forward and backward directions.
    """
    for dr, dc in DIRECTIONS:
        count_forward = count_consecutive(board, row, col, dr, dc, player)
        count_backward = count_consecutive(board, row, col, -dr, -dc, player)
        
        # Total pieces = forward + backward + 1 (the placed piece)
        if count_forward + count_backward + 1 >= WIN_COUNT:
            return True
    return False


def check_win_full(board, player):
    """
    Scans the entire board to check if the specified player has won.
    Useful for validating loaded test states.
    """
    for r in range(board.size):
        for c in range(board.size):
            if board.grid[r][c] == player:
                if check_win(board, r, c, player):
                    return True
    return False


def get_winning_cells(board, row, col, player):
    """
    Returns a list of cell coordinates that make up the winning line.
    Used for UI highlighting.
    """
    for dr, dc in DIRECTIONS:
        cells = [(row, col)]
        
        # Forward count
        r, c = row + dr, col + dc
        while (0 <= r < board.size and 
               0 <= c < board.size and 
               board.grid[r][c] == player):
            cells.append((r, c))
            r += dr
            c += dc
            
        # Backward count
        r, c = row - dr, col - dc
        while (0 <= r < board.size and 
               0 <= c < board.size and 
               board.grid[r][c] == player):
            cells.append((r, c))
            r -= dr
            c -= dc
            
        if len(cells) >= WIN_COUNT:
            return cells
            
    return []


def check_game_over(board, last_row=None, last_col=None):
    """
    Checks the termination state of the game.
    
    Returns:
        Tuple (is_game_over, winner):
          - (True, PLAYER_X): X wins
          - (True, PLAYER_O): O wins
          - (True, EMPTY): Draw (board is full)
          - (False, None): Game continues
    """
    # Optimized check using the last played move
    if last_row is not None and last_col is not None:
        player = board.grid[last_row][last_col]
        if player != EMPTY and check_win(board, last_row, last_col, player):
            return True, player
    else:
        # Full board scan fallback
        if check_win_full(board, PLAYER_X):
            return True, PLAYER_X
        if check_win_full(board, PLAYER_O):
            return True, PLAYER_O

    # Check for draw
    if board.is_full():
        return True, EMPTY

    return False, None
