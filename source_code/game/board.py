"""
Board module - Represents the Gomoku (Caro) board state.

Optimizations:
  - Tracks neighbor cells dynamically to avoid full board scans.
  - Zobrist hashing for efficient transposition table support.
  - O(1) smart move generation using cached neighbors.
"""

import random

# Cell states
EMPTY = 0
PLAYER_X = 1  # Human Player
PLAYER_O = 2  # AI Player

# Default configurations
DEFAULT_SIZE = 9
WIN_COUNT = 4

# ========== Zobrist Hashing ==========
_ZOBRIST_SEED = 42
_rng = random.Random(_ZOBRIST_SEED)
MAX_BOARD_SIZE = 15

# Table format: ZOBRIST_TABLE[row][col][player]
ZOBRIST_TABLE = [
    [[_rng.getrandbits(64) for _ in range(3)] for _ in range(MAX_BOARD_SIZE)]
    for _ in range(MAX_BOARD_SIZE)
]


class Board:
    """
    Represents the Gomoku board.
    Maintains the board state, move history, and Zobrist hash.
    """

    def __init__(self, size=DEFAULT_SIZE):
        self.size = size
        self.grid = [[EMPTY] * size for _ in range(size)]
        self.move_history = []
        self.move_count = 0

        # Zobrist hash of the current state
        self.zhash = 0

        # Set of empty cells adjacent to played pieces (for smart moves)
        self._neighbors = set()
        # Counts how many played pieces are adjacent to an empty cell
        self._neighbor_refs = {}

    def _update_neighbors_add(self, row, col, radius=2):
        """Adds empty neighboring cells when a piece is placed."""
        for dr in range(-radius, radius + 1):
            for dc in range(-radius, radius + 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.size and 0 <= nc < self.size:
                    if self.grid[nr][nc] == EMPTY:
                        key = (nr, nc)
                        self._neighbor_refs[key] = self._neighbor_refs.get(key, 0) + 1
                        self._neighbors.add(key)
        
        # Remove the placed cell from neighbors
        key = (row, col)
        if key in self._neighbors:
            self._neighbors.discard(key)
            self._neighbor_refs.pop(key, None)

    def _update_neighbors_remove(self, row, col, radius=2):
        """Removes references to neighbors when a move is undone."""
        for dr in range(-radius, radius + 1):
            for dc in range(-radius, radius + 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.size and 0 <= nc < self.size:
                    key = (nr, nc)
                    if key in self._neighbor_refs:
                        self._neighbor_refs[key] -= 1
                        if self._neighbor_refs[key] <= 0:
                            self._neighbors.discard(key)
                            del self._neighbor_refs[key]
        
        # Re-add the undone cell if it is still adjacent to other pieces
        key = (row, col)
        ref = 0
        for dr in range(-radius, radius + 1):
            for dc in range(-radius, radius + 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.size and 0 <= nc < self.size and self.grid[nr][nc] != EMPTY:
                    ref += 1
        if ref > 0:
            self._neighbor_refs[key] = ref
            self._neighbors.add(key)

    def make_move(self, row, col, player):
        """Places a piece for the given player."""
        if not self.is_valid_move(row, col):
            return False
        
        self.grid[row][col] = player
        self.move_history.append((row, col, player))
        self.move_count += 1
        
        # Update Zobrist hash
        self.zhash ^= ZOBRIST_TABLE[row][col][player]
        # Update cached neighbors
        self._update_neighbors_add(row, col)
        
        return True

    def undo_move(self, row, col):
        """Reverts the move at the given position."""
        player = self.grid[row][col]
        if player == EMPTY:
            return
            
        self.grid[row][col] = EMPTY
        self.move_count -= 1
        
        # Revert Zobrist hash using XOR
        self.zhash ^= ZOBRIST_TABLE[row][col][player]
        # Revert neighbors
        self._update_neighbors_remove(row, col)
        
        if self.move_history and self.move_history[-1][:2] == (row, col):
            self.move_history.pop()

    def is_valid_move(self, row, col):
        """Checks if a position is within bounds and empty."""
        return (0 <= row < self.size and 
                0 <= col < self.size and 
                self.grid[row][col] == EMPTY)

    def get_valid_moves(self):
        """Returns all empty cells (fallback)."""
        return [(r, c) for r in range(self.size) for c in range(self.size) if self.grid[r][c] == EMPTY]

    def get_smart_moves(self, radius=2):
        """
        Generates candidate moves using cached neighbors.
        Significantly faster than scanning the entire board.
        """
        if self.move_count == 0:
            center = self.size // 2
            return [(center, center)]

        # Filter strictly empty cells to prevent desync bugs
        moves = [m for m in self._neighbors if self.grid[m[0]][m[1]] == EMPTY]

        if not moves:
            return self.get_valid_moves()[:20]

        # Prioritize moves closer to the center
        center = self.size // 2
        moves.sort(key=lambda m: abs(m[0] - center) + abs(m[1] - center))
        return moves

    def is_full(self):
        """Checks if the board has no empty cells left."""
        return self.move_count >= self.size * self.size

    def get_cell(self, row, col):
        """Gets the value at a specific cell."""
        return self.grid[row][col]

    def display(self):
        """Prints the board state to the console."""
        symbols = {EMPTY: '.', PLAYER_X: 'X', PLAYER_O: 'O'}
        print("   ", end="")
        for c in range(self.size):
            print(f" {c} ", end="")
        print("\n   " + "---" * self.size)
        for r in range(self.size):
            print(f" {r} |", end="")
            for c in range(self.size):
                print(f" {symbols[self.grid[r][c]]} ", end="")
            print("|")
        print("   " + "---" * self.size)

    def load_state(self, grid_data):
        """Loads a board state from a 2D array."""
        self.size = len(grid_data)
        self.grid = [row[:] for row in grid_data]
        self.move_count = 0
        self.move_history = []
        self.zhash = 0
        self._neighbors.clear()
        self._neighbor_refs.clear()
        
        # Rebuild state and neighbors
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] != EMPTY:
                    self.move_count += 1
                    self.zhash ^= ZOBRIST_TABLE[r][c][self.grid[r][c]]
                    self._update_neighbors_add(r, c)


print(ZOBRIST_TABLE )