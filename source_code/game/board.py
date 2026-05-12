"""
Board module - Biểu diễn trạng thái bàn cờ Caro.

Bàn cờ được biểu diễn bằng mảng 2 chiều (list of lists).
- EMPTY (0): ô trống
- PLAYER_X (1): quân người chơi (X)
- PLAYER_O (2): quân máy (O)
"""

import copy

# Hằng số biểu diễn trạng thái ô
EMPTY = 0
PLAYER_X = 1  # Người chơi
PLAYER_O = 2  # Máy (AI)

# Kích thước bàn cờ mặc định
DEFAULT_SIZE = 10

# Số quân liên tiếp để thắng
WIN_COUNT = 5


class Board:
    """
    Lớp biểu diễn bàn cờ Caro.
    
    Bàn cờ là mảng 2D kích thước size x size.
    Hỗ trợ đặt quân, hủy nước đi (undo), kiểm tra nước đi hợp lệ,
    sinh danh sách nước đi, và hiển thị bàn cờ.
    """

    def __init__(self, size=DEFAULT_SIZE):
        """Khởi tạo bàn cờ trống kích thước size x size."""
        self.size = size
        # Tạo bàn cờ trống - mảng 2D toàn số 0
        self.grid = [[EMPTY for _ in range(size)] for _ in range(size)]
        # Lưu lịch sử nước đi để hỗ trợ undo
        self.move_history = []
        # Đếm số quân trên bàn cờ
        self.move_count = 0

    def make_move(self, row, col, player):
        """
        Đặt quân player vào vị trí (row, col).
        
        Args:
            row: hàng (0-indexed)
            col: cột (0-indexed)
            player: PLAYER_X hoặc PLAYER_O
            
        Returns:
            True nếu đặt thành công, False nếu nước đi không hợp lệ
        """
        if not self.is_valid_move(row, col):
            return False
        self.grid[row][col] = player
        self.move_history.append((row, col, player))
        self.move_count += 1
        return True

    def undo_move(self, row, col):
        """
        Hủy nước đi tại vị trí (row, col) - dùng cho backtracking trong thuật toán.
        
        Args:
            row: hàng
            col: cột
        """
        self.grid[row][col] = EMPTY
        self.move_count -= 1
        # Xóa nước đi cuối cùng trong lịch sử nếu khớp
        if self.move_history and self.move_history[-1][:2] == (row, col):
            self.move_history.pop()

    def is_valid_move(self, row, col):
        """
        Kiểm tra nước đi có hợp lệ không.
        Nước đi hợp lệ khi: trong biên bàn cờ và ô đang trống.
        
        Args:
            row: hàng
            col: cột
            
        Returns:
            True nếu hợp lệ
        """
        return (0 <= row < self.size and 
                0 <= col < self.size and 
                self.grid[row][col] == EMPTY)

    def get_valid_moves(self):
        """
        Lấy danh sách tất cả nước đi hợp lệ (tất cả ô trống).
        
        Returns:
            List các tuple (row, col)
        """
        moves = []
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] == EMPTY:
                    moves.append((r, c))
        return moves

    def get_smart_moves(self, radius=2):
        """
        Sinh danh sách nước đi thông minh - chỉ xét các ô trống
        nằm trong bán kính radius từ các quân đã có trên bàn cờ.
        
        Ý tưởng: Trong cờ Caro, nước đi tốt thường nằm gần các quân
        đã đánh. Việc giới hạn này giúp giảm không gian tìm kiếm
        đáng kể so với xét toàn bộ bàn cờ.
        
        Args:
            radius: bán kính tìm kiếm quanh các quân đã có (mặc định 2)
            
        Returns:
            List các tuple (row, col) - các nước đi tiềm năng
        """
        # Nếu bàn cờ trống, đánh vào giữa
        if self.move_count == 0:
            center = self.size // 2
            return [(center, center)]

        candidates = set()
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] != EMPTY:
                    # Xét các ô xung quanh trong bán kính
                    for dr in range(-radius, radius + 1):
                        for dc in range(-radius, radius + 1):
                            nr, nc = r + dr, c + dc
                            if (0 <= nr < self.size and 
                                0 <= nc < self.size and 
                                self.grid[nr][nc] == EMPTY):
                                candidates.add((nr, nc))

        # Sắp xếp ưu tiên ô gần trung tâm hơn (move ordering cơ bản)
        center = self.size // 2
        sorted_moves = sorted(candidates, 
                             key=lambda m: abs(m[0] - center) + abs(m[1] - center))
        return sorted_moves

    def is_full(self):
        """Kiểm tra bàn cờ đã đầy chưa (hòa)."""
        return self.move_count >= self.size * self.size

    def copy(self):
        """Tạo bản sao sâu (deep copy) của bàn cờ."""
        new_board = Board(self.size)
        new_board.grid = copy.deepcopy(self.grid)
        new_board.move_history = self.move_history.copy()
        new_board.move_count = self.move_count
        return new_board

    def get_cell(self, row, col):
        """Lấy giá trị ô (row, col)."""
        return self.grid[row][col]

    def display(self):
        """
        Hiển thị bàn cờ ra console.
        X = người chơi, O = máy, . = ô trống
        """
        symbols = {EMPTY: '.', PLAYER_X: 'X', PLAYER_O: 'O'}
        
        # In header cột
        print("   ", end="")
        for c in range(self.size):
            print(f" {c} ", end="")
        print()
        
        # In đường kẻ trên
        print("   " + "---" * self.size)
        
        # In từng hàng
        for r in range(self.size):
            print(f" {r} |", end="")
            for c in range(self.size):
                print(f" {symbols[self.grid[r][c]]} ", end="")
            print("|")
        
        # In đường kẻ dưới
        print("   " + "---" * self.size)

    def load_state(self, grid_data):
        """
        Nạp trạng thái bàn cờ từ mảng 2D cho sẵn.
        Dùng cho benchmark/testing.
        
        Args:
            grid_data: mảng 2D chứa trạng thái bàn cờ
        """
        self.size = len(grid_data)
        self.grid = copy.deepcopy(grid_data)
        self.move_count = sum(
            1 for r in range(self.size) 
            for c in range(self.size) 
            if self.grid[r][c] != EMPTY
        )
        self.move_history = []

    def __str__(self):
        """Biểu diễn chuỗi của bàn cờ."""
        symbols = {EMPTY: '.', PLAYER_X: 'X', PLAYER_O: 'O'}
        lines = []
        for r in range(self.size):
            line = ' '.join(symbols[self.grid[r][c]] for c in range(self.size))
            lines.append(line)
        return '\n'.join(lines)
