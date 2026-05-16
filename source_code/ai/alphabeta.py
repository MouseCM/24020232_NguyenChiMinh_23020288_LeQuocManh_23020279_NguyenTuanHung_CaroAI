"""
Alpha-Beta search implementations for the Caro AI project.

The module provides:
  - `standard`: baseline Alpha-Beta pruning for fair comparison
  - `optimized`: iterative deepening, move ordering, beam pruning,
    and an exact transposition table
"""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from ai.heuristic import SCORE_WIN, heuristic, quick_evaluate_move
from game.board import PLAYER_O, PLAYER_X
from game.rules import check_win

BEAM_WIDTH_BY_DEPTH = {0: 25, 1: 25, 2: 20, 3: 18, 4: 15, 5: 12, 6: 10}
DEFAULT_BEAM = 15


class TranspositionTable:
    """Store exact search results for previously visited optimized positions."""

    def __init__(self):
        """Create empty hash maps for exact scores and preferred root moves."""
        self._table = {}
        self._best_moves = {}

    def lookup(self, zhash, depth, is_maximizing):
        """Return a cached exact value for the same board state and depth."""
        return self._table.get((zhash, depth, is_maximizing))

    def store(self, zhash, depth, is_maximizing, value, best_move):
        """Save an exact value and optionally remember the best child move."""
        self._table[(zhash, depth, is_maximizing)] = value
        if best_move is not None:
            self._best_moves[zhash] = best_move

    def get_best_move(self, zhash):
        """Return a previously strong move to improve future ordering."""
        return self._best_moves.get(zhash)


def _terminal_score(board, depth_remaining):
    """Return terminal information if the current board already has a result."""
    if board.move_history:
        last_row, last_col, last_player = board.move_history[-1]
        if check_win(board, last_row, last_col, last_player):
            if last_player == PLAYER_O:
                return True, SCORE_WIN + depth_remaining
            return True, -(SCORE_WIN + depth_remaining)

    if board.is_full():
        return True, 0

    return False, None


def _touch_depth(stats, ply):
    """Record the deepest recursive ply reached by the current search."""
    stats['depth_reached'] = max(stats['depth_reached'], ply)


def _build_result(best_move, best_score, stats, elapsed_ms, depth_requested, profile):
    """Normalize the search result so all front ends consume the same schema."""
    return {
        'best_move': best_move,
        'best_score': best_score,
        'nodes_explored': stats['nodes_explored'],
        'time_ms': round(elapsed_ms, 2),
        'depth_requested': depth_requested,
        'depth_reached': stats['depth_reached'],
        'depth': depth_requested,
        'algorithm': 'Alpha-Beta',
        'profile': profile,
        'pruned': stats['pruned'],
        'tt_hits': stats['tt_hits'],
    }


def _order_moves(board, moves, is_maximizing, depth_remaining=None, tt=None):
    """Sort candidate moves so Alpha-Beta finds cutoffs earlier."""
    player = PLAYER_O if is_maximizing else PLAYER_X
    preferred_move = tt.get_best_move(board.zhash) if tt else None
    scored = []

    for row, col in moves:
        if preferred_move == (row, col):
            priority = SCORE_WIN * 2
        else:
            priority = quick_evaluate_move(board, row, col, player)
        scored.append((priority, (row, col)))

    scored.sort(key=lambda item: item[0], reverse=True)
    ordered = [move for _, move in scored]

    if depth_remaining is None:
        return ordered

    beam_width = BEAM_WIDTH_BY_DEPTH.get(depth_remaining, DEFAULT_BEAM)
    return ordered[:beam_width]


def _alphabeta_standard(board, depth_remaining, alpha, beta, is_maximizing, stats, ply):
    """Recursive Alpha-Beta search used by the baseline profile."""
    stats['nodes_explored'] += 1
    _touch_depth(stats, ply)

    is_terminal, terminal_score = _terminal_score(board, depth_remaining)
    if is_terminal:
        return terminal_score

    if depth_remaining == 0:
        return heuristic(board)

    moves = board.get_smart_moves(radius=2)
    if not moves:
        return heuristic(board)

    player = PLAYER_O if is_maximizing else PLAYER_X

    if is_maximizing:
        value = float('-inf')
        for row, col in moves:
            board.make_move(row, col, player)
            child_value = _alphabeta_standard(
                board,
                depth_remaining - 1,
                alpha,
                beta,
                False,
                stats,
                ply + 1,
            )
            board.undo_move(row, col)

            value = max(value, child_value)
            alpha = max(alpha, value)
            if beta <= alpha:
                stats['pruned'] += 1
                break
        return value

    value = float('inf')
    for row, col in moves:
        board.make_move(row, col, player)
        child_value = _alphabeta_standard(
            board,
            depth_remaining - 1,
            alpha,
            beta,
            True,
            stats,
            ply + 1,
        )
        board.undo_move(row, col)

        value = min(value, child_value)
        beta = min(beta, value)
        if beta <= alpha:
            stats['pruned'] += 1
            break
    return value


def _alphabeta_optimized(board, depth_remaining, alpha, beta, is_maximizing, stats, tt, ply):
    """Recursive optimized Alpha-Beta with caching and stronger ordering."""
    cached = tt.lookup(board.zhash, depth_remaining, is_maximizing)
    if cached is not None:
        stats['tt_hits'] += 1
        _touch_depth(stats, ply)
        return cached

    stats['nodes_explored'] += 1
    _touch_depth(stats, ply)

    is_terminal, terminal_score = _terminal_score(board, depth_remaining)
    if is_terminal:
        tt.store(board.zhash, depth_remaining, is_maximizing, terminal_score, None)
        return terminal_score

    if depth_remaining == 0:
        value = heuristic(board)
        tt.store(board.zhash, depth_remaining, is_maximizing, value, None)
        return value

    raw_moves = board.get_smart_moves(radius=2)
    if not raw_moves:
        value = heuristic(board)
        tt.store(board.zhash, depth_remaining, is_maximizing, value, None)
        return value

    moves = _order_moves(board, raw_moves, is_maximizing, depth_remaining=depth_remaining, tt=tt)
    player = PLAYER_O if is_maximizing else PLAYER_X
    best_move = moves[0]
    pruned = False

    if is_maximizing:
        value = float('-inf')
        for row, col in moves:
            board.make_move(row, col, player)
            child_value = _alphabeta_optimized(
                board,
                depth_remaining - 1,
                alpha,
                beta,
                False,
                stats,
                tt,
                ply + 1,
            )
            board.undo_move(row, col)

            if child_value > value:
                value = child_value
                best_move = (row, col)
            alpha = max(alpha, value)
            if beta <= alpha:
                stats['pruned'] += 1
                pruned = True
                break
    else:
        value = float('inf')
        for row, col in moves:
            board.make_move(row, col, player)
            child_value = _alphabeta_optimized(
                board,
                depth_remaining - 1,
                alpha,
                beta,
                True,
                stats,
                tt,
                ply + 1,
            )
            board.undo_move(row, col)

            if child_value < value:
                value = child_value
                best_move = (row, col)
            beta = min(beta, value)
            if beta <= alpha:
                stats['pruned'] += 1
                pruned = True
                break

    # Only store exact results. Pruned nodes are not guaranteed exact values.
    if not pruned:
        tt.store(board.zhash, depth_remaining, is_maximizing, value, best_move)

    return value


def _search_standard(board, max_depth, is_ai_turn):
    """Evaluate all root moves using baseline Alpha-Beta pruning."""
    start_time = time.time()
    stats = {'nodes_explored': 0, 'pruned': 0, 'tt_hits': 0, 'depth_reached': 0}

    moves = board.get_smart_moves(radius=2)
    if not moves:
        return None

    player = PLAYER_O if is_ai_turn else PLAYER_X
    best_move = moves[0]
    best_value = float('-inf') if is_ai_turn else float('inf')

    for row, col in moves:
        board.make_move(row, col, player)
        value = _alphabeta_standard(
            board,
            max_depth - 1,
            float('-inf'),
            float('inf'),
            not is_ai_turn,
            stats,
            1,
        )
        board.undo_move(row, col)

        if is_ai_turn and value > best_value:
            best_value = value
            best_move = (row, col)
        elif not is_ai_turn and value < best_value:
            best_value = value
            best_move = (row, col)

    elapsed_ms = (time.time() - start_time) * 1000
    return _build_result(best_move, best_value, stats, elapsed_ms, max_depth, 'standard')


def _search_optimized(board, max_depth, is_ai_turn):
    """Use iterative deepening so optimized Alpha-Beta improves ordering over time."""
    start_time = time.time()
    stats = {'nodes_explored': 0, 'pruned': 0, 'tt_hits': 0, 'depth_reached': 0}
    tt = TranspositionTable()

    raw_moves = board.get_smart_moves(radius=2)
    if not raw_moves:
        return None

    player = PLAYER_O if is_ai_turn else PLAYER_X
    best_move = raw_moves[0]
    best_value = 0

    for current_depth in range(1, max_depth + 1):
        moves = _order_moves(board, raw_moves, is_ai_turn, depth_remaining=current_depth, tt=tt)
        current_best_move = moves[0]
        current_best_value = float('-inf') if is_ai_turn else float('inf')
        alpha = float('-inf')
        beta = float('inf')

        for row, col in moves:
            board.make_move(row, col, player)
            value = _alphabeta_optimized(
                board,
                current_depth - 1,
                alpha,
                beta,
                not is_ai_turn,
                stats,
                tt,
                1,
            )
            board.undo_move(row, col)

            if is_ai_turn:
                if value > current_best_value:
                    current_best_value = value
                    current_best_move = (row, col)
                alpha = max(alpha, current_best_value)
            else:
                if value < current_best_value:
                    current_best_value = value
                    current_best_move = (row, col)
                beta = min(beta, current_best_value)

        best_move = current_best_move
        best_value = current_best_value

    elapsed_ms = (time.time() - start_time) * 1000
    return _build_result(best_move, best_value, stats, elapsed_ms, max_depth, 'optimized')


def alphabeta_search(board, max_depth, is_ai_turn=True, profile='standard'):
    """Public search entry point used by the GUI, console mode, and benchmark."""
    if profile == 'standard':
        return _search_standard(board, max_depth, is_ai_turn)
    if profile == 'optimized':
        return _search_optimized(board, max_depth, is_ai_turn)
    raise ValueError(f"Unsupported Alpha-Beta profile: {profile}")


def alphabeta_search_optimized(board, max_depth, is_ai_turn=True):
    """Compatibility wrapper that explicitly selects the optimized profile."""
    return alphabeta_search(board, max_depth, is_ai_turn=is_ai_turn, profile='optimized')
