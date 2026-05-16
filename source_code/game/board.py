"""
Board state representation for the Caro game.

The implementation keeps extra cached data so the search code can explore
positions efficiently without scanning the full board every time:
  - neighbor caches for candidate move generation
  - Zobrist hashing for transposition-table lookups
  - move history for undo-based search
"""

import random

# Cell states
EMPTY = 0
PLAYER_X = 1
PLAYER_O = 2

# Default configurations
DEFAULT_SIZE = 9
WIN_COUNT = 4

# Zobrist hashing constants
_ZOBRIST_SEED = 42
_rng = random.Random(_ZOBRIST_SEED)
MAX_BOARD_SIZE = 15

# Table format: ZOBRIST_TABLE[row][col][player]
ZOBRIST_TABLE = [
    [[_rng.getrandbits(64) for _ in range(3)] for _ in range(MAX_BOARD_SIZE)]
    for _ in range(MAX_BOARD_SIZE)
]


class Board:
    """Mutable board object shared by the game logic and AI search."""

    def __init__(self, size=DEFAULT_SIZE):
        """Initialize an empty board and all caches derived from board state."""
        self.size = size
        self.grid = [[EMPTY] * size for _ in range(size)]
        self.move_history = []
        self.move_count = 0

        # Zobrist hash of the current state.
        self.zhash = 0

        # Empty cells near existing stones become candidate moves for search.
        self._neighbors = set()
        self._neighbor_refs = {}

    def _update_neighbors_add(self, row, col, radius=2):
        """Add empty nearby cells to the smart-move cache after a move."""
        for dr in range(-radius, radius + 1):
            for dc in range(-radius, radius + 1):
                if dr == 0 and dc == 0:
                    continue

                nr, nc = row + dr, col + dc
                if 0 <= nr < self.size and 0 <= nc < self.size and self.grid[nr][nc] == EMPTY:
                    key = (nr, nc)
                    self._neighbor_refs[key] = self._neighbor_refs.get(key, 0) + 1
                    self._neighbors.add(key)

        # The played cell is no longer an available candidate move.
        key = (row, col)
        if key in self._neighbors:
            self._neighbors.discard(key)
            self._neighbor_refs.pop(key, None)

    def _update_neighbors_remove(self, row, col, radius=2):
        """Remove or rebuild cached neighbors when a move is undone."""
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

        # If the undone cell is still near other stones, it becomes a candidate again.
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
        """Place one piece if the move is valid and update all cached state."""
        if not self.is_valid_move(row, col):
            return False

        self.grid[row][col] = player
        self.move_history.append((row, col, player))
        self.move_count += 1

        self.zhash ^= ZOBRIST_TABLE[row][col][player]
        self._update_neighbors_add(row, col)
        return True

    def undo_move(self, row, col):
        """Undo a move so search can backtrack without cloning the board."""
        player = self.grid[row][col]
        if player == EMPTY:
            return

        self.grid[row][col] = EMPTY
        self.move_count -= 1

        # XORing the same Zobrist value again reverses the hash update.
        self.zhash ^= ZOBRIST_TABLE[row][col][player]
        self._update_neighbors_remove(row, col)

        if self.move_history and self.move_history[-1][:2] == (row, col):
            self.move_history.pop()

    def is_valid_move(self, row, col):
        """Return True only for empty cells that lie inside the board."""
        return 0 <= row < self.size and 0 <= col < self.size and self.grid[row][col] == EMPTY

    def get_valid_moves(self):
        """Return all empty cells as a full-board fallback generator."""
        return [(r, c) for r in range(self.size) for c in range(self.size) if self.grid[r][c] == EMPTY]

    def get_smart_moves(self, radius=2):
        """Return nearby candidate moves, sorted to prefer central play."""
        if self.move_count == 0:
            center = self.size // 2
            return [(center, center)]

        # Filter again against the board so stale cache entries cannot leak through.
        moves = [move for move in self._neighbors if self.grid[move[0]][move[1]] == EMPTY]
        if not moves:
            return self.get_valid_moves()[:20]

        center = self.size // 2
        moves.sort(key=lambda move: abs(move[0] - center) + abs(move[1] - center))
        return moves

    def is_full(self):
        """Return True when there are no empty cells left on the board."""
        return self.move_count >= self.size * self.size

    def get_cell(self, row, col):
        """Read the value stored at a single cell coordinate."""
        return self.grid[row][col]

    def display(self):
        """Print the current board using the text formatter below."""
        print(self.to_text())

    def to_text(self):
        """Build a console-friendly ASCII rendering of the board."""
        symbols = {EMPTY: '.', PLAYER_X: 'X', PLAYER_O: 'O'}
        lines = ["   " + "".join(f" {c} " for c in range(self.size))]
        lines.append("   " + "---" * self.size)
        for row in range(self.size):
            row_text = "".join(f" {symbols[self.grid[row][col]]} " for col in range(self.size))
            lines.append(f" {row} |{row_text}|")
        lines.append("   " + "---" * self.size)
        return "\n".join(lines)

    def __str__(self):
        """Return the same text layout used by the console renderer."""
        return self.to_text()

    def load_state(self, grid_data):
        """Load a prepared board position and rebuild every cached structure."""
        self.size = len(grid_data)
        self.grid = [row[:] for row in grid_data]
        self.move_count = 0
        self.move_history = []
        self.zhash = 0
        self._neighbors.clear()
        self._neighbor_refs.clear()

        # Recompute hashes and candidate caches from the loaded grid.
        for row in range(self.size):
            for col in range(self.size):
                player = self.grid[row][col]
                if player != EMPTY:
                    self.move_count += 1
                    self.zhash ^= ZOBRIST_TABLE[row][col][player]
                    self._update_neighbors_add(row, col)
