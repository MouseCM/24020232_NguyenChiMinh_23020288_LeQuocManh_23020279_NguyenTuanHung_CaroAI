"""
Rules module - Kiểm tra luật chơi cờ Caro.

Kiểm tra thắng/thua/hòa theo 4 hướng:
  - Ngang (horizontal): (0, 1)
  - Dọc (vertical): (1, 0)
  - Chéo chính (diagonal): (1, 1)
  - Chéo phụ (anti-diagonal): (1, -1)

Luật thắng: có 4 quân liên tiếp theo bất kỳ hướng nào.
Không xét luật chặn hai đầu.
"""

from .board import EMPTY, PLAYER_X, PLAYER_O, WIN_COUNT


# 4 hướng kiểm tra: (delta_row, delta_col)
DIRECTIONS = [
    (0, 1),   # Ngang (trái → phải)
    (1, 0),   # Dọc (trên → dưới)
    (1, 1),   # Chéo chính (trái trên → phải dưới)
    (1, -1),  # Chéo phụ (phải trên → trái dưới)
]


def count_consecutive(board, row, col, dr, dc, player):
    """
    Đếm số quân liên tiếp của player theo hướng (dr, dc) từ vị trí (row, col).
    Không tính ô (row, col), chỉ đếm các ô tiếp theo.
    
    Args:
        board: đối tượng Board
        row, col: vị trí bắt đầu
        dr, dc: hướng di chuyển
        player: người chơi cần kiểm tra
        
    Returns:
        Số quân liên tiếp theo hướng đã cho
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
    Kiểm tra người chơi player có thắng tại nước đi (row, col) không.
    
    Cách hoạt động: Tại vị trí (row, col), đếm số quân liên tiếp
    theo cả 2 chiều của mỗi hướng. Nếu tổng + 1 (ô hiện tại) >= WIN_COUNT
    thì thắng.
    
    Args:
        board: đối tượng Board
        row, col: vị trí nước đi vừa đánh
        player: người chơi (PLAYER_X hoặc PLAYER_O)
        
    Returns:
        True nếu player thắng, False ngược lại
    """
    for dr, dc in DIRECTIONS:
        # Đếm theo hướng thuận
        count_forward = count_consecutive(board, row, col, dr, dc, player)
        # Đếm theo hướng ngược
        count_backward = count_consecutive(board, row, col, -dr, -dc, player)
        # Tổng = quân liên tiếp + 1 (ô hiện tại)
        total = count_forward + count_backward + 1
        if total >= WIN_COUNT:
            return True
    return False


def check_win_full(board, player):
    """
    Kiểm tra player có thắng trên toàn bàn cờ không.
    Dùng khi không biết nước đi cuối cùng (ví dụ: load trạng thái test).
    
    Args:
        board: đối tượng Board
        player: người chơi cần kiểm tra
        
    Returns:
        True nếu player thắng
    """
    for r in range(board.size):
        for c in range(board.size):
            if board.grid[r][c] == player:
                if check_win(board, r, c, player):
                    return True
    return False


def get_winning_cells(board, row, col, player):
    """
    Lấy danh sách các ô tạo thành chuỗi thắng (dùng để highlight trên GUI).
    
    Args:
        board: đối tượng Board
        row, col: vị trí nước đi thắng
        player: người chơi thắng
        
    Returns:
        List các tuple (r, c) nếu có chuỗi thắng, list rỗng nếu không
    """
    for dr, dc in DIRECTIONS:
        cells = [(row, col)]
        # Đếm hướng thuận
        r, c = row + dr, col + dc
        while (0 <= r < board.size and 
               0 <= c < board.size and 
               board.grid[r][c] == player):
            cells.append((r, c))
            r += dr
            c += dc
        # Đếm hướng ngược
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
    Kiểm tra trạng thái kết thúc của trò chơi.
    
    Args:
        board: đối tượng Board
        last_row, last_col: vị trí nước đi cuối cùng (tùy chọn)
        
    Returns:
        Tuple (game_over, winner):
          - (True, PLAYER_X): người chơi X thắng
          - (True, PLAYER_O): người chơi O thắng
          - (True, EMPTY): hòa (bàn cờ đầy)
          - (False, None): chưa kết thúc
    """
    # Nếu biết nước đi cuối, chỉ cần kiểm tra nước đó
    if last_row is not None and last_col is not None:
        player = board.grid[last_row][last_col]
        if player != EMPTY and check_win(board, last_row, last_col, player):
            return True, player
    else:
        # Kiểm tra cả hai người chơi trên toàn bàn cờ
        if check_win_full(board, PLAYER_X):
            return True, PLAYER_X
        if check_win_full(board, PLAYER_O):
            return True, PLAYER_O

    # Kiểm tra hòa
    if board.is_full():
        return True, EMPTY

    return False, None
