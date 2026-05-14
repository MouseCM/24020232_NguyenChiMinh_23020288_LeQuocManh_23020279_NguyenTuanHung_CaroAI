"""
Minimax module - Standard Minimax Algorithm for Gomoku (Level 1).

Enhancements:
Includes basic move ordering and beam pruning to allow depth 4-5 searches.
This version intentionally omits Alpha-Beta pruning to serve as a baseline for comparison.
"""

import sys
import os
import time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.board import PLAYER_X, PLAYER_O, EMPTY
from game.rules import check_win
from ai.heuristic import heuristic, quick_evaluate_move, SCORE_WIN

# Beam width limits for Minimax to keep runtime manageable at higher depths
MM_BEAM_WIDTH = {0: 20, 1: 20, 2: 18, 3: 15, 4: 12, 5: 10, 6: 8}
MM_DEFAULT_BEAM = 15


def _order_moves_simple(board, moves, is_maximizing):
    """Sorts candidate moves based strictly on the fast heuristic (no TT, no Killers)."""
    player = PLAYER_O if is_maximizing else PLAYER_X
    scored = []
    
    for r, c in moves:
        score = quick_evaluate_move(board, r, c, player)
        scored.append((score, (r, c)))
        
    # Sort descending
    scored.sort(key=lambda x: x[0], reverse=True)
    return [m for _, m in scored]


def minimax(board, depth, is_maximizing, stats):
    """Recursive Minimax algorithm implementation (with basic beam pruning)."""
    stats['nodes_explored'] += 1

    # Check terminal state (win condition)
    if board.move_history:
        last_row, last_col, last_player = board.move_history[-1]
        if check_win(board, last_row, last_col, last_player):
            if last_player == PLAYER_O:
                return SCORE_WIN + depth
            else:
                return -(SCORE_WIN + depth)

    # Check terminal state (draw condition)
    if board.is_full():
        return 0

    # Depth limit reached -> Evaluate static board state
    if depth == 0:
        return heuristic(board)

    raw_moves = board.get_smart_moves(radius=2)
    if not raw_moves:
        return heuristic(board)

    # Apply Move Ordering + Beam Pruning
    moves = _order_moves_simple(board, raw_moves, is_maximizing)
    beam = MM_BEAM_WIDTH.get(depth, MM_DEFAULT_BEAM)
    moves = moves[:beam]

    if is_maximizing:
        best_value = float('-inf')
        for row, col in moves:
            board.make_move(row, col, PLAYER_O)
            value = minimax(board, depth - 1, False, stats)
            board.undo_move(row, col)
            best_value = max(best_value, value)
        return best_value
    else:
        best_value = float('inf')
        for row, col in moves:
            board.make_move(row, col, PLAYER_X)
            value = minimax(board, depth - 1, True, stats)
            board.undo_move(row, col)
            best_value = min(best_value, value)
        return best_value


def minimax_search(board, max_depth, is_ai_turn=True):
    """Entry point for the baseline Minimax Search algorithm."""
    stats = {'nodes_explored': 0}
    start_time = time.time()

    raw_moves = board.get_smart_moves(radius=2)
    if not raw_moves:
        return None

    moves = _order_moves_simple(board, raw_moves, is_ai_turn)
    best_move = moves[0]

    if is_ai_turn:
        best_value = float('-inf')
        for row, col in moves:
            board.make_move(row, col, PLAYER_O)
            stats['nodes_explored'] += 1
            value = minimax(board, max_depth - 1, False, stats)
            board.undo_move(row, col)
            
            if value > best_value:
                best_value = value
                best_move = (row, col)
    else:
        best_value = float('inf')
        for row, col in moves:
            board.make_move(row, col, PLAYER_X)
            stats['nodes_explored'] += 1
            value = minimax(board, max_depth - 1, True, stats)
            board.undo_move(row, col)
            
            if value < best_value:
                best_value = value
                best_move = (row, col)

    elapsed_ms = (time.time() - start_time) * 1000

    return {
        'best_move': best_move,
        'best_score': best_value,
        'nodes_explored': stats['nodes_explored'],
        'depth': max_depth,
        'time_ms': round(elapsed_ms, 2),
        'algorithm': 'Minimax'
    }
