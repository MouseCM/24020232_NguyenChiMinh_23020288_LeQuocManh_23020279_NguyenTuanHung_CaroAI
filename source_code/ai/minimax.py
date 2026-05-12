"""
Minimax module - Thuật toán Minimax cho cờ Caro (Level 1).

Thuật toán Minimax là thuật toán tìm kiếm có đối thủ cho trò chơi
hai người, tổng bằng không. Thuật toán giả định:
  - MAX (AI - PLAYER_O): cố gắng tối đa hóa điểm
  - MIN (Người chơi - PLAYER_X): cố gắng tối thiểu hóa điểm

Thuật toán có giới hạn độ sâu tìm kiếm. Khi đạt giới hạn, sử dụng
hàm đánh giá trạng thái (evaluate) để ước lượng giá trị.

Quy trình:
  1. Nếu trạng thái kết thúc (thắng/thua/hòa) → trả về điểm kết thúc
  2. Nếu đạt độ sâu giới hạn → trả về evaluate(board)
  3. Sinh danh sách nước đi hợp lệ (smart moves)
  4. Nếu lượt MAX → chọn nước đi có giá trị lớn nhất
  5. Nếu lượt MIN → chọn nước đi có giá trị nhỏ nhất
  6. Trả về nước đi tốt nhất và giá trị đánh giá
"""

import sys
import os
import time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.board import PLAYER_X, PLAYER_O, EMPTY
from game.rules import check_win
from ai.evaluate import evaluate, SCORE_WIN


def minimax(board, depth, is_maximizing, stats):
    """
    Thuật toán Minimax đệ quy.
    
    Args:
        board: đối tượng Board - trạng thái bàn cờ hiện tại
        depth: độ sâu còn lại (giảm dần về 0)
        is_maximizing: True nếu lượt MAX (AI), False nếu lượt MIN (người)
        stats: dict theo dõi thống kê {'nodes_explored': int}
        
    Returns:
        Giá trị đánh giá tốt nhất (int)
    """
    stats['nodes_explored'] += 1
    
    # Kiểm tra nước đi cuối có thắng không
    if board.move_history:
        last_row, last_col, last_player = board.move_history[-1]
        if check_win(board, last_row, last_col, last_player):
            if last_player == PLAYER_O:
                # AI thắng - điểm dương lớn, cộng depth để ưu tiên thắng nhanh
                return SCORE_WIN + depth
            else:
                # Người chơi thắng - điểm âm lớn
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
        # Lượt AI (MAX) - chọn giá trị lớn nhất
        best_value = float('-inf')
        for row, col in moves:
            board.make_move(row, col, PLAYER_O)
            value = minimax(board, depth - 1, False, stats)
            board.undo_move(row, col)
            best_value = max(best_value, value)
        return best_value
    else:
        # Lượt người chơi (MIN) - chọn giá trị nhỏ nhất
        best_value = float('inf')
        for row, col in moves:
            board.make_move(row, col, PLAYER_X)
            value = minimax(board, depth - 1, True, stats)
            board.undo_move(row, col)
            best_value = min(best_value, value)
        return best_value


def minimax_search(board, max_depth, is_ai_turn=True):
    """
    Hàm chính để AI tìm nước đi tốt nhất bằng Minimax.
    
    Args:
        board: đối tượng Board - trạng thái hiện tại
        max_depth: độ sâu tìm kiếm tối đa
        is_ai_turn: True nếu đang là lượt AI (mặc định True)
        
    Returns:
        Dict chứa kết quả:
        {
            'best_move': (row, col),
            'best_score': int,
            'nodes_explored': int,
            'depth': int,
            'time_ms': float,
            'algorithm': 'Minimax'
        }
    """
    stats = {'nodes_explored': 0}
    start_time = time.time()
    
    moves = board.get_smart_moves(radius=2)
    if not moves:
        return None
    
    best_move = moves[0]
    
    if is_ai_turn:
        # AI là MAX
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
        # Người chơi là MIN (dùng cho testing)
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
