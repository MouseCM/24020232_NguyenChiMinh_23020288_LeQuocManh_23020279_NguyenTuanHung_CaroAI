"""
Alpha-Beta Pruning module - Cải tiến Minimax cho cờ Caro (Level 2).

Alpha-Beta pruning là kỹ thuật cắt tỉa cây tìm kiếm Minimax,
giúp giảm số trạng thái cần xét mà vẫn đảm bảo kết quả chính xác.

Nguyên lý:
  - alpha: giá trị tốt nhất hiện tại mà MAX đã tìm thấy (cận dưới)
  - beta: giá trị tốt nhất hiện tại mà MIN đã tìm thấy (cận trên)
  - Nếu beta <= alpha → cắt nhánh (không cần xét thêm)

Điều kiện cắt:
  - Tại nút MAX: nếu tìm thấy giá trị >= beta → cắt (MIN sẽ không chọn nhánh này)
  - Tại nút MIN: nếu tìm thấy giá trị <= alpha → cắt (MAX sẽ không chọn nhánh này)

Alpha-Beta sử dụng cùng hàm đánh giá (evaluate) và cùng độ sâu
với Minimax để đảm bảo so sánh công bằng.
"""

import sys
import os
import time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.board import PLAYER_X, PLAYER_O, EMPTY
from game.rules import check_win
from ai.evaluate import evaluate, SCORE_WIN


def alphabeta(board, depth, alpha, beta, is_maximizing, stats):
    """
    Thuật toán Alpha-Beta Pruning đệ quy.
    
    Args:
        board: đối tượng Board - trạng thái bàn cờ hiện tại
        depth: độ sâu còn lại
        alpha: giá trị tốt nhất của MAX (cận dưới)
        beta: giá trị tốt nhất của MIN (cận trên)
        is_maximizing: True nếu lượt MAX (AI)
        stats: dict thống kê {'nodes_explored': int, 'pruned': int}
        
    Returns:
        Giá trị đánh giá tốt nhất (int)
    """
    stats['nodes_explored'] += 1
    
    # Kiểm tra nước đi cuối có thắng không
    if board.move_history:
        last_row, last_col, last_player = board.move_history[-1]
        if check_win(board, last_row, last_col, last_player):
            if last_player == PLAYER_O:
                return SCORE_WIN + depth
            else:
                return -(SCORE_WIN + depth)
    
    # Kiểm tra hòa
    if board.is_full():
        return 0
    
    # Đạt giới hạn độ sâu → dùng hàm đánh giá
    if depth == 0:
        return evaluate(board)
    
    # Sinh danh sách nước đi thông minh
    moves = board.get_smart_moves(radius=2)
    if not moves:
        return evaluate(board)
    
    if is_maximizing:
        # Lượt AI (MAX)
        best_value = float('-inf')
        for row, col in moves:
            board.make_move(row, col, PLAYER_O)
            value = alphabeta(board, depth - 1, alpha, beta, False, stats)
            board.undo_move(row, col)
            best_value = max(best_value, value)
            # Cập nhật alpha
            alpha = max(alpha, best_value)
            # Cắt tỉa: nếu beta <= alpha, MIN sẽ không chọn nhánh này
            if beta <= alpha:
                stats['pruned'] += 1
                break
        return best_value
    else:
        # Lượt người chơi (MIN)
        best_value = float('inf')
        for row, col in moves:
            board.make_move(row, col, PLAYER_X)
            value = alphabeta(board, depth - 1, alpha, beta, True, stats)
            board.undo_move(row, col)
            best_value = min(best_value, value)
            # Cập nhật beta
            beta = min(beta, best_value)
            # Cắt tỉa: nếu beta <= alpha, MAX sẽ không chọn nhánh này
            if beta <= alpha:
                stats['pruned'] += 1
                break
        return best_value


def alphabeta_search(board, max_depth, is_ai_turn=True):
    """
    Hàm chính để AI tìm nước đi tốt nhất bằng Alpha-Beta Pruning.
    
    Sử dụng cùng hàm đánh giá (evaluate) và cùng độ sâu tìm kiếm
    với Minimax để đảm bảo so sánh công bằng trong benchmark.
    
    Args:
        board: đối tượng Board - trạng thái hiện tại
        max_depth: độ sâu tìm kiếm tối đa
        is_ai_turn: True nếu đang là lượt AI
        
    Returns:
        Dict chứa kết quả:
        {
            'best_move': (row, col),
            'best_score': int,
            'nodes_explored': int,
            'pruned': int,
            'depth': int,
            'time_ms': float,
            'algorithm': 'Alpha-Beta'
        }
    """
    stats = {'nodes_explored': 0, 'pruned': 0}
    start_time = time.time()
    
    moves = board.get_smart_moves(radius=2)
    if not moves:
        return None
    
    best_move = moves[0]
    alpha = float('-inf')
    beta = float('inf')
    
    if is_ai_turn:
        # AI là MAX
        best_value = float('-inf')
        for row, col in moves:
            board.make_move(row, col, PLAYER_O)
            stats['nodes_explored'] += 1
            value = alphabeta(board, max_depth - 1, alpha, beta, False, stats)
            board.undo_move(row, col)
            if value > best_value:
                best_value = value
                best_move = (row, col)
            alpha = max(alpha, best_value)
    else:
        # Người chơi là MIN
        best_value = float('inf')
        for row, col in moves:
            board.make_move(row, col, PLAYER_X)
            stats['nodes_explored'] += 1
            value = alphabeta(board, max_depth - 1, alpha, beta, True, stats)
            board.undo_move(row, col)
            if value < best_value:
                best_value = value
                best_move = (row, col)
            beta = min(beta, best_value)
    
    elapsed_ms = (time.time() - start_time) * 1000
    
    return {
        'best_move': best_move,
        'best_score': best_value,
        'nodes_explored': stats['nodes_explored'],
        'pruned': stats['pruned'],
        'depth': max_depth,
        'time_ms': round(elapsed_ms, 2),
        'algorithm': 'Alpha-Beta'
    }
