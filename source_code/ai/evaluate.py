"""
Evaluate module - Hàm đánh giá trạng thái bàn cờ Caro.

Hàm đánh giá quét toàn bộ bàn cờ theo 4 hướng và cho điểm
dựa trên các mẫu (patterns) quân liên tiếp.

Quy ước điểm:
  - Điểm dương: có lợi cho AI (PLAYER_O - MAX)
  - Điểm âm: có lợi cho người chơi (PLAYER_X - MIN)

Bảng điểm các mẫu:
  | Mẫu                          | Điểm      |
  |-------------------------------|-----------|
  | 4 quân liên tiếp (thắng)      | ±100,000  |
  | 3 quân, 2 đầu mở (open-3)    | ±10,000   |
  | 3 quân, 1 đầu mở (half-open) | ±1,000    |
  | 2 quân, 2 đầu mở (open-2)    | ±500      |
  | 2 quân, 1 đầu mở (half-open) | ±100      |
  | 1 quân, 2 đầu mở             | ±10       |
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.board import EMPTY, PLAYER_X, PLAYER_O, WIN_COUNT


# Điểm cho các mẫu
SCORE_WIN = 100000       # 4 quân liên tiếp (thắng)
SCORE_OPEN_3 = 10000     # 3 quân, cả 2 đầu mở
SCORE_HALF_3 = 1000      # 3 quân, 1 đầu mở
SCORE_OPEN_2 = 500       # 2 quân, cả 2 đầu mở
SCORE_HALF_2 = 100       # 2 quân, 1 đầu mở
SCORE_OPEN_1 = 10        # 1 quân, cả 2 đầu mở

# 4 hướng quét
DIRECTIONS = [
    (0, 1),   # Ngang
    (1, 0),   # Dọc
    (1, 1),   # Chéo chính
    (1, -1),  # Chéo phụ
]


def evaluate_line(board, row, col, dr, dc, player):
    """
    Đánh giá một đường (line) từ vị trí (row, col) theo hướng (dr, dc)
    cho người chơi player.
    
    Cách hoạt động:
    1. Đếm số quân liên tiếp của player từ (row, col) theo hướng (dr, dc)
    2. Kiểm tra 2 đầu có mở (trống) hay bị chặn
    3. Cho điểm dựa trên số quân liên tiếp và số đầu mở
    
    Args:
        board: đối tượng Board
        row, col: vị trí bắt đầu
        dr, dc: hướng quét
        player: người chơi cần đánh giá
        
    Returns:
        Điểm đánh giá cho đường này
    """
    size = board.size
    grid = board.grid
    
    # Đếm số quân liên tiếp theo hướng (dr, dc)
    count = 0
    r, c = row, col
    while (0 <= r < size and 0 <= c < size and grid[r][c] == player):
        count += 1
        r += dr
        c += dc
    
    if count == 0:
        return 0
    
    # Kiểm tra đầu cuối (phía trước)
    open_ends = 0
    # Đầu trước vị trí bắt đầu
    br, bc = row - dr, col - dc
    if 0 <= br < size and 0 <= bc < size and grid[br][bc] == EMPTY:
        open_ends += 1
    # Đầu sau chuỗi liên tiếp
    if 0 <= r < size and 0 <= c < size and grid[r][c] == EMPTY:
        open_ends += 1
    
    # Nếu cả 2 đầu đều bị chặn, không có giá trị
    if open_ends == 0:
        return 0
    
    # Cho điểm dựa trên số quân và số đầu mở
    if count >= WIN_COUNT:
        return SCORE_WIN
    elif count == 3:
        if open_ends == 2:
            return SCORE_OPEN_3
        else:
            return SCORE_HALF_3
    elif count == 2:
        if open_ends == 2:
            return SCORE_OPEN_2
        else:
            return SCORE_HALF_2
    elif count == 1:
        if open_ends == 2:
            return SCORE_OPEN_1
        else:
            return 0  # 1 quân bị chặn 1 đầu - không đáng kể
    
    return 0


def evaluate(board):
    """
    Hàm đánh giá trạng thái bàn cờ.
    
    Quét toàn bộ bàn cờ theo 4 hướng, đánh giá các mẫu quân liên tiếp
    cho cả 2 người chơi.
    
    Điểm dương = có lợi cho AI (PLAYER_O - MAX)
    Điểm âm = có lợi cho người chơi (PLAYER_X - MIN)
    
    Cách hoạt động:
    - Duyệt qua từng ô trên bàn cờ
    - Với mỗi ô, quét theo 4 hướng
    - Chỉ quét từ ô đầu tiên của mỗi chuỗi (tránh đếm trùng)
    - Cộng điểm cho AI, trừ điểm cho người chơi
    
    Args:
        board: đối tượng Board
        
    Returns:
        Điểm đánh giá (int): dương = AI có lợi, âm = người chơi có lợi
    """
    score = 0
    size = board.size
    grid = board.grid
    
    for r in range(size):
        for c in range(size):
            for dr, dc in DIRECTIONS:
                # Chỉ xét nếu ô trước đó (theo hướng ngược) không cùng player
                # để tránh đếm trùng cùng một chuỗi
                prev_r, prev_c = r - dr, c - dc
                
                # Đánh giá cho AI (PLAYER_O)
                if grid[r][c] == PLAYER_O:
                    # Kiểm tra ô trước không phải PLAYER_O (bắt đầu chuỗi mới)
                    if (prev_r < 0 or prev_c < 0 or 
                        prev_r >= size or prev_c >= size or 
                        grid[prev_r][prev_c] != PLAYER_O):
                        score += evaluate_line(board, r, c, dr, dc, PLAYER_O)
                
                # Đánh giá cho người chơi (PLAYER_X)
                if grid[r][c] == PLAYER_X:
                    if (prev_r < 0 or prev_c < 0 or 
                        prev_r >= size or prev_c >= size or 
                        grid[prev_r][prev_c] != PLAYER_X):
                        score -= evaluate_line(board, r, c, dr, dc, PLAYER_X)
    
    # Bonus cho quân ở gần trung tâm
    center = size // 2
    for r in range(size):
        for c in range(size):
            if grid[r][c] == PLAYER_O:
                # Khoảng cách Manhattan đến trung tâm
                dist = abs(r - center) + abs(c - center)
                score += max(0, (size - dist))  # Gần trung tâm = điểm cao hơn
            elif grid[r][c] == PLAYER_X:
                dist = abs(r - center) + abs(c - center)
                score -= max(0, (size - dist))
    
    return score
