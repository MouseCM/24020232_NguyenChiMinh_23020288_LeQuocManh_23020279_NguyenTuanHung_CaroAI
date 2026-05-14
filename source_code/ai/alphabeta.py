"""
Alpha-Beta Pruning module - Optimized (Level 2+).

Optimization Techniques:
  1. Transposition Table (Zobrist hashing): Caches evaluated board states.
  2. Move Ordering: Sorts moves via quick_evaluate for maximum pruning.
  3. Killer Move Heuristic: Remembers moves that caused pruning at a specific depth.
  4. Iterative Deepening: Searches progressively deeper, utilizing previous results.
  5. Forward Pruning: Limits the number of candidate moves evaluated per node (Beam Width).
"""

import sys
import os
import time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.board import PLAYER_X, PLAYER_O, EMPTY
from game.rules import check_win
from ai.heuristic import heuristic, quick_evaluate_move, SCORE_WIN

# Transposition Table entry flags
TT_EXACT = 0
TT_ALPHA = 1  # Upper bound
TT_BETA = 2   # Lower bound

# Maximum capacity for Transposition Table
TT_MAX_SIZE = 500000

# Beam width: maximum number of candidate moves evaluated at each node depth
BEAM_WIDTH_BY_DEPTH = {
    0: 25, 1: 25, 2: 20, 3: 18, 4: 15, 5: 12, 6: 10
}
DEFAULT_BEAM = 15


class TranspositionTable:
    """Cache table storing scores of previously evaluated states."""

    def __init__(self):
        self.table = {}

    def lookup(self, zhash, depth, alpha, beta):
        """
        Retrieves a state from the table.
        Returns: (found, value) - value is only valid if found=True.
        """
        entry = self.table.get(zhash)
        if entry is None:
            return False, 0

        e_depth, e_flag, e_value, e_best_move = entry

        # Use the cache only if it was evaluated to an equal or deeper level
        if e_depth >= depth:
            if e_flag == TT_EXACT:
                return True, e_value
            elif e_flag == TT_ALPHA and e_value <= alpha:
                return True, e_value
            elif e_flag == TT_BETA and e_value >= beta:
                return True, e_value

        return False, 0

    def store(self, zhash, depth, flag, value, best_move=None):
        """Stores a state evaluation in the table."""
        # Evict older entries if the table exceeds capacity
        if len(self.table) > TT_MAX_SIZE:
            # Delete roughly 25% of the oldest entries
            keys_to_delete = list(self.table.keys())[:TT_MAX_SIZE // 4]
            for k in keys_to_delete:
                del self.table[k]

        existing = self.table.get(zhash)
        # Overwrite only if the new evaluation is deeper or equivalent
        if existing is None or depth >= existing[0]:
            self.table[zhash] = (depth, flag, value, best_move)

    def get_best_move(self, zhash):
        """Retrieves the previously computed best move for a given hash."""
        entry = self.table.get(zhash)
        if entry:
            return entry[3]
        return None

    def clear(self):
        self.table.clear()


# Dictionary to store killer moves by depth
_killer_moves = {}


def _order_moves(board, moves, depth, tt, is_maximizing):
    """
    Sorts candidate moves to maximize Alpha-Beta pruning efficiency.

    Priority:
      1. Best move from Transposition Table (PV move).
      2. Killer moves (moves that caused cut-offs at this depth).
      3. Quick heuristic evaluation impact.
    """
    player = PLAYER_O if is_maximizing else PLAYER_X
    pv_move = tt.get_best_move(board.zhash) if tt else None
    killers = _killer_moves.get(depth, [])

    scored_moves = []
    for move in moves:
        r, c = move
        
        # PV move has the highest priority
        if pv_move and move == pv_move:
            priority = 10000000
        # Killer moves
        elif move in killers:
            priority = 5000000
        else:
            # Fallback to fast heuristic evaluation
            priority = quick_evaluate_move(board, r, c, player)

        scored_moves.append((priority, move))

    # Sort descending based on assigned priority
    scored_moves.sort(key=lambda x: x[0], reverse=True)

    # Beam Pruning: truncate candidate moves based on depth
    beam = BEAM_WIDTH_BY_DEPTH.get(depth, DEFAULT_BEAM)
    return [m for _, m in scored_moves[:beam]]


def _add_killer(depth, move):
    """Registers a move as a killer move for a specific depth."""
    if depth not in _killer_moves:
        _killer_moves[depth] = []
    killers = _killer_moves[depth]
    
    if move not in killers:
        killers.insert(0, move)
        # Keep maximum of 2 killer moves per depth
        if len(killers) > 2:
            killers.pop()


def alphabeta(board, depth, alpha, beta, is_maximizing, stats, tt):
    """
    Recursive Alpha-Beta Pruning algorithm with enhancements.
    """
    # 1. Transposition Table Lookup
    found, tt_value = tt.lookup(board.zhash, depth, alpha, beta)
    if found:
        stats['tt_hits'] += 1
        return tt_value

    stats['nodes_explored'] += 1

    # 2. Check for Terminal States (Win)
    if board.move_history:
        last_row, last_col, last_player = board.move_history[-1]
        if check_win(board, last_row, last_col, last_player):
            # Prefer shorter paths to victory
            val = (SCORE_WIN + depth) if last_player == PLAYER_O else -(SCORE_WIN + depth)
            return val

    # Check for Terminal States (Draw)
    if board.is_full():
        return 0

    # 3. Depth Limit Reached -> Static Evaluation
    if depth == 0:
        val = heuristic(board)
        tt.store(board.zhash, 0, TT_EXACT, val)
        return val

    # 4. Generate & Sort Candidate Moves
    raw_moves = board.get_smart_moves(radius=2)
    if not raw_moves:
        val = heuristic(board)
        return val

    moves = _order_moves(board, raw_moves, depth, tt, is_maximizing)

    best_move = moves[0]
    tt_flag = TT_ALPHA if is_maximizing else TT_BETA

    # 5. Tree Traversal & Pruning
    if is_maximizing:
        best_value = float('-inf')
        for row, col in moves:
            board.make_move(row, col, PLAYER_O)
            value = alphabeta(board, depth - 1, alpha, beta, False, stats, tt)
            board.undo_move(row, col)
            
            if value > best_value:
                best_value = value
                best_move = (row, col)
                
            alpha = max(alpha, best_value)
            if beta <= alpha:
                stats['pruned'] += 1
                _add_killer(depth, (row, col))
                break
                
        tt_flag = TT_EXACT if best_value > alpha else TT_BETA
        
    else:
        best_value = float('inf')
        for row, col in moves:
            board.make_move(row, col, PLAYER_X)
            value = alphabeta(board, depth - 1, alpha, beta, True, stats, tt)
            board.undo_move(row, col)
            
            if value < best_value:
                best_value = value
                best_move = (row, col)
                
            beta = min(beta, best_value)
            if beta <= alpha:
                stats['pruned'] += 1
                _add_killer(depth, (row, col))
                break
                
        tt_flag = TT_EXACT if best_value < beta else TT_ALPHA

    # Store evaluation in Transposition Table
    tt.store(board.zhash, depth, tt_flag, best_value, best_move)
    return best_value


def alphabeta_search(board, max_depth, is_ai_turn=True):
    """
    Entry point for Alpha-Beta search incorporating Iterative Deepening.
    Searches depth 1, 2, ... up to max_depth. Results from shallower searches
    guide move ordering for deeper searches via the Transposition Table.
    """
    global _killer_moves
    _killer_moves = {}

    stats = {'nodes_explored': 0, 'pruned': 0, 'tt_hits': 0}
    start_time = time.time()

    raw_moves = board.get_smart_moves(radius=2)
    if not raw_moves:
        return None

    tt = TranspositionTable()
    best_move = raw_moves[0]
    best_value = 0

    # Iterative Deepening Loop
    for current_depth in range(1, max_depth + 1):
        alpha = float('-inf')
        beta = float('inf')
        current_best_move = raw_moves[0]
        current_best_value = float('-inf') if is_ai_turn else float('inf')

        # Obtain sorted moves leveraging the TT from depth-1
        moves = _order_moves(board, raw_moves, current_depth, tt, is_ai_turn)

        if is_ai_turn:
            for row, col in moves:
                board.make_move(row, col, PLAYER_O)
                stats['nodes_explored'] += 1
                value = alphabeta(board, current_depth - 1, alpha, beta, False, stats, tt)
                board.undo_move(row, col)
                
                if value > current_best_value:
                    current_best_value = value
                    current_best_move = (row, col)
                alpha = max(alpha, current_best_value)
        else:
            for row, col in moves:
                board.make_move(row, col, PLAYER_X)
                stats['nodes_explored'] += 1
                value = alphabeta(board, current_depth - 1, alpha, beta, True, stats, tt)
                board.undo_move(row, col)
                
                if value < current_best_value:
                    current_best_value = value
                    current_best_move = (row, col)
                beta = min(beta, current_best_value)

        best_move = current_best_move
        best_value = current_best_value

        # Early termination: If a guaranteed win/loss is detected, stop deepening.
        if abs(best_value) >= SCORE_WIN:
            break

    elapsed_ms = (time.time() - start_time) * 1000

    return {
        'best_move': best_move,
        'best_score': best_value,
        'nodes_explored': stats['nodes_explored'],
        'pruned': stats['pruned'],
        'tt_hits': stats['tt_hits'],
        'depth': max_depth,
        'time_ms': round(elapsed_ms, 2),
        'algorithm': 'Alpha-Beta'
    }
