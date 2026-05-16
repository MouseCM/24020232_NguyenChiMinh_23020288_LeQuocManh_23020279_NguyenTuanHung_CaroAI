"""
Minimax search implementations used by the Caro AI project.

Two profiles are exposed:
  - `standard`: plain depth-limited Minimax for baseline comparison
  - `optimized`: Minimax with move ordering and beam pruning
"""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from ai.heuristic import SCORE_WIN, heuristic, quick_evaluate_move
from game.board import PLAYER_O, PLAYER_X
from game.rules import check_win

MM_BEAM_WIDTH = {0: 20, 1: 20, 2: 18, 3: 15, 4: 12, 5: 10, 6: 8}
MM_DEFAULT_BEAM = 15


def _terminal_score(board, depth_remaining):
    """Return terminal information if the current position is already decided."""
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
    """Track the deepest recursion level that this search actually reached."""
    stats['depth_reached'] = max(stats['depth_reached'], ply)


def _build_result(best_move, best_score, stats, elapsed_ms, depth_requested, profile):
    """Package raw search data into the common result structure used by the UI."""
    return {
        'best_move': best_move,
        'best_score': best_score,
        'nodes_explored': stats['nodes_explored'],
        'time_ms': round(elapsed_ms, 2),
        'depth_requested': depth_requested,
        'depth_reached': stats['depth_reached'],
        'depth': depth_requested,
        'algorithm': 'Minimax',
        'profile': profile,
    }


def _order_moves_simple(board, moves, is_maximizing):
    """Sort moves by a cheap local estimate before deeper search begins."""
    player = PLAYER_O if is_maximizing else PLAYER_X
    scored = []

    for row, col in moves:
        score = quick_evaluate_move(board, row, col, player)
        scored.append((score, (row, col)))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [move for _, move in scored]


def _minimax_standard(board, depth_remaining, is_maximizing, stats, ply):
    """Recursive baseline Minimax with no pruning or branch ordering tricks."""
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
    best_value = float('-inf') if is_maximizing else float('inf')

    for row, col in moves:
        board.make_move(row, col, player)
        value = _minimax_standard(board, depth_remaining - 1, not is_maximizing, stats, ply + 1)
        board.undo_move(row, col)

        if is_maximizing:
            best_value = max(best_value, value)
        else:
            best_value = min(best_value, value)

    return best_value


def _minimax_optimized(board, depth_remaining, is_maximizing, stats, ply):
    """Recursive Minimax that reduces branching with ordering and beam limits."""
    stats['nodes_explored'] += 1
    _touch_depth(stats, ply)

    is_terminal, terminal_score = _terminal_score(board, depth_remaining)
    if is_terminal:
        return terminal_score

    if depth_remaining == 0:
        return heuristic(board)

    raw_moves = board.get_smart_moves(radius=2)
    if not raw_moves:
        return heuristic(board)

    moves = _order_moves_simple(board, raw_moves, is_maximizing)
    beam_width = MM_BEAM_WIDTH.get(depth_remaining, MM_DEFAULT_BEAM)
    moves = moves[:beam_width]

    player = PLAYER_O if is_maximizing else PLAYER_X
    best_value = float('-inf') if is_maximizing else float('inf')

    for row, col in moves:
        board.make_move(row, col, player)
        value = _minimax_optimized(board, depth_remaining - 1, not is_maximizing, stats, ply + 1)
        board.undo_move(row, col)

        if is_maximizing:
            best_value = max(best_value, value)
        else:
            best_value = min(best_value, value)

    return best_value


def _search(board, max_depth, is_ai_turn, profile):
    """Run the selected Minimax profile from the root and choose the best move."""
    start_time = time.time()
    stats = {'nodes_explored': 0, 'depth_reached': 0}

    moves = board.get_smart_moves(radius=2)
    if not moves:
        return None

    if profile == 'optimized':
        ordered_moves = _order_moves_simple(board, moves, is_ai_turn)
        search_fn = _minimax_optimized
    else:
        ordered_moves = moves
        search_fn = _minimax_standard

    player = PLAYER_O if is_ai_turn else PLAYER_X
    best_move = ordered_moves[0]
    best_value = float('-inf') if is_ai_turn else float('inf')

    for row, col in ordered_moves:
        board.make_move(row, col, player)
        value = search_fn(board, max_depth - 1, not is_ai_turn, stats, 1)
        board.undo_move(row, col)

        if is_ai_turn and value > best_value:
            best_value = value
            best_move = (row, col)
        elif not is_ai_turn and value < best_value:
            best_value = value
            best_move = (row, col)

    elapsed_ms = (time.time() - start_time) * 1000
    return _build_result(best_move, best_value, stats, elapsed_ms, max_depth, profile)


def minimax_search(board, max_depth, is_ai_turn=True, profile='standard'):
    """Public entry point for Minimax search used by the UI and benchmark code."""
    if profile not in {'standard', 'optimized'}:
        raise ValueError(f"Unsupported Minimax profile: {profile}")

    return _search(board, max_depth, is_ai_turn, profile)


def minimax_search_optimized(board, max_depth, is_ai_turn=True):
    """Compatibility wrapper that explicitly requests the optimized profile."""
    return minimax_search(board, max_depth, is_ai_turn=is_ai_turn, profile='optimized')
