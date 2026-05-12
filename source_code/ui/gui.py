"""
GUI module - Giao diện đồ họa cho trò chơi Caro sử dụng Pygame.

Giao diện bao gồm:
  - Bàn cờ 9x9 với lưới ô vuông
  - Quân X (màu xanh dương) cho người chơi
  - Quân O (màu đỏ) cho AI
  - Panel thông tin hiển thị thuật toán, thống kê
  - Chọn thuật toán: Minimax (phím 1) hoặc Alpha-Beta (phím 2)
  - Chọn độ sâu: phím 3/4/5 cho depth 1/2/3
  - Highlight ô thắng khi kết thúc
  - Phím R để chơi lại
"""

import pygame
import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.board import Board, EMPTY, PLAYER_X, PLAYER_O
from game.rules import check_win, check_game_over, get_winning_cells
from ai.minimax import minimax_search
from ai.alphabeta import alphabeta_search

# ========== MÀUX SẮC ==========
COLOR_BG = (34, 40, 49)           # Nền tối
COLOR_BOARD = (46, 125, 50)       # Xanh lá đậm - bàn cờ
COLOR_GRID = (200, 200, 180)      # Đường kẻ ô
COLOR_X = (66, 133, 244)          # Xanh dương - quân X
COLOR_O = (234, 67, 53)           # Đỏ - quân O
COLOR_HIGHLIGHT = (255, 235, 59)  # Vàng - highlight ô thắng
COLOR_LAST_MOVE = (255, 193, 7)   # Cam vàng - nước đi cuối
COLOR_TEXT = (236, 239, 241)      # Trắng nhạt - chữ
COLOR_PANEL = (55, 63, 73)        # Nền panel
COLOR_BUTTON_BG = (76, 86, 98)    # Nền nút
COLOR_HOVER = (100, 110, 125)     # Hover nút
COLOR_WIN_TEXT = (76, 175, 80)    # Xanh lá - text thắng
COLOR_LOSE_TEXT = (244, 67, 54)   # Đỏ - text thua
COLOR_DRAW_TEXT = (255, 193, 7)   # Vàng - text hòa

# ========== KÍCH THƯỚC ==========
CELL_SIZE = 60
BOARD_SIZE = 9
BOARD_PX = CELL_SIZE * BOARD_SIZE
PANEL_WIDTH = 320
WINDOW_WIDTH = BOARD_PX + PANEL_WIDTH + 40
WINDOW_HEIGHT = BOARD_PX + 80
BOARD_OFFSET_X = 20
BOARD_OFFSET_Y = 20
FPS = 60


class CaroGUI:
    """
    Lớp giao diện đồ họa cho trò chơi Caro.
    """

    def __init__(self):
        """Khởi tạo Pygame và các biến trạng thái."""
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Caro AI - Minimax & Alpha-Beta Pruning")
        self.clock = pygame.time.Clock()

        # Font
        self.font_large = pygame.font.SysFont("Arial", 28, bold=True)
        self.font_medium = pygame.font.SysFont("Arial", 18)
        self.font_small = pygame.font.SysFont("Arial", 14)
        self.font_symbol = pygame.font.SysFont("Arial", 36, bold=True)

        # Trạng thái game
        self.board = Board(BOARD_SIZE)
        self.current_player = PLAYER_X  # Người chơi đi trước
        self.game_over = False
        self.winner = None
        self.winning_cells = []
        self.last_move = None

        # Cài đặt AI
        self.ai_algorithm = 'alphabeta'  # 'minimax' hoặc 'alphabeta'
        self.search_depth = 3
        self.ai_stats = None

        # Animation
        self.hover_cell = None
        self.ai_thinking = False

    def reset_game(self):
        """Reset trò chơi về trạng thái ban đầu."""
        self.board = Board(BOARD_SIZE)
        self.current_player = PLAYER_X
        self.game_over = False
        self.winner = None
        self.winning_cells = []
        self.last_move = None
        self.ai_stats = None
        self.ai_thinking = False

    def get_cell_from_mouse(self, pos):
        """
        Chuyển đổi tọa độ chuột sang tọa độ ô trên bàn cờ.
        
        Returns:
            (row, col) hoặc None nếu ngoài bàn cờ
        """
        x, y = pos
        x -= BOARD_OFFSET_X
        y -= BOARD_OFFSET_Y
        if 0 <= x < BOARD_PX and 0 <= y < BOARD_PX:
            col = x // CELL_SIZE
            row = y // CELL_SIZE
            return row, col
        return None

    def draw_board(self):
        """Vẽ bàn cờ và các đường kẻ."""
        # Nền bàn cờ
        board_rect = pygame.Rect(BOARD_OFFSET_X, BOARD_OFFSET_Y, 
                                  BOARD_PX, BOARD_PX)
        pygame.draw.rect(self.screen, COLOR_BOARD, board_rect)
        pygame.draw.rect(self.screen, COLOR_GRID, board_rect, 2)

        # Vẽ đường kẻ
        for i in range(1, BOARD_SIZE):
            # Dọc
            x = BOARD_OFFSET_X + i * CELL_SIZE
            pygame.draw.line(self.screen, COLOR_GRID, 
                           (x, BOARD_OFFSET_Y), 
                           (x, BOARD_OFFSET_Y + BOARD_PX), 1)
            # Ngang
            y = BOARD_OFFSET_Y + i * CELL_SIZE
            pygame.draw.line(self.screen, COLOR_GRID, 
                           (BOARD_OFFSET_X, y), 
                           (BOARD_OFFSET_X + BOARD_PX, y), 1)

    def draw_pieces(self):
        """Vẽ các quân cờ trên bàn."""
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                cell = self.board.get_cell(r, c)
                if cell == EMPTY:
                    continue

                cx = BOARD_OFFSET_X + c * CELL_SIZE + CELL_SIZE // 2
                cy = BOARD_OFFSET_Y + r * CELL_SIZE + CELL_SIZE // 2

                # Highlight ô thắng
                if (r, c) in self.winning_cells:
                    highlight_rect = pygame.Rect(
                        BOARD_OFFSET_X + c * CELL_SIZE + 2,
                        BOARD_OFFSET_Y + r * CELL_SIZE + 2,
                        CELL_SIZE - 4, CELL_SIZE - 4
                    )
                    pygame.draw.rect(self.screen, COLOR_HIGHLIGHT, highlight_rect, 
                                    border_radius=4)

                # Highlight nước đi cuối
                if self.last_move and (r, c) == self.last_move:
                    dot_rect = pygame.Rect(
                        BOARD_OFFSET_X + c * CELL_SIZE + 2,
                        BOARD_OFFSET_Y + r * CELL_SIZE + 2,
                        CELL_SIZE - 4, CELL_SIZE - 4
                    )
                    pygame.draw.rect(self.screen, COLOR_LAST_MOVE, dot_rect, 2,
                                    border_radius=4)

                if cell == PLAYER_X:
                    # Vẽ X
                    offset = CELL_SIZE // 4
                    pygame.draw.line(self.screen, COLOR_X, 
                                   (cx - offset, cy - offset),
                                   (cx + offset, cy + offset), 4)
                    pygame.draw.line(self.screen, COLOR_X, 
                                   (cx + offset, cy - offset),
                                   (cx - offset, cy + offset), 4)
                elif cell == PLAYER_O:
                    # Vẽ O
                    pygame.draw.circle(self.screen, COLOR_O, (cx, cy), 
                                      CELL_SIZE // 3, 4)

    def draw_hover(self):
        """Vẽ hiệu ứng hover khi di chuột qua ô trống."""
        if (self.hover_cell and not self.game_over and 
            self.current_player == PLAYER_X and not self.ai_thinking):
            r, c = self.hover_cell
            if self.board.is_valid_move(r, c):
                hover_rect = pygame.Rect(
                    BOARD_OFFSET_X + c * CELL_SIZE + 2,
                    BOARD_OFFSET_Y + r * CELL_SIZE + 2,
                    CELL_SIZE - 4, CELL_SIZE - 4
                )
                hover_surface = pygame.Surface((CELL_SIZE - 4, CELL_SIZE - 4), 
                                               pygame.SRCALPHA)
                hover_surface.fill((255, 255, 255, 40))
                self.screen.blit(hover_surface, hover_rect)

    def draw_panel(self):
        """Vẽ panel thông tin bên phải."""
        panel_x = BOARD_OFFSET_X + BOARD_PX + 20
        panel_y = BOARD_OFFSET_Y
        panel_w = PANEL_WIDTH - 20
        panel_h = BOARD_PX

        # Nền panel
        panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)
        pygame.draw.rect(self.screen, COLOR_PANEL, panel_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLOR_GRID, panel_rect, 1, border_radius=10)

        y = panel_y + 15
        x = panel_x + 15

        # Tiêu đề
        title = self.font_large.render("CARO AI", True, COLOR_TEXT)
        self.screen.blit(title, (x, y))
        y += 40

        # Đường kẻ phân cách
        pygame.draw.line(self.screen, COLOR_GRID, (x, y), (x + panel_w - 30, y), 1)
        y += 15

        # Lượt chơi
        if not self.game_over:
            turn_text = "Lượt: Người chơi (X)" if self.current_player == PLAYER_X else "Lượt: AI (O)"
            turn_color = COLOR_X if self.current_player == PLAYER_X else COLOR_O
        else:
            if self.winner == PLAYER_X:
                turn_text = "🎉 NGƯỜI CHƠI THẮNG!"
                turn_color = COLOR_WIN_TEXT
            elif self.winner == PLAYER_O:
                turn_text = "🤖 AI THẮNG!"
                turn_color = COLOR_LOSE_TEXT
            else:
                turn_text = "🤝 HÒA!"
                turn_color = COLOR_DRAW_TEXT
        
        text_surface = self.font_medium.render(turn_text, True, turn_color)
        self.screen.blit(text_surface, (x, y))
        y += 35

        # Thông tin AI
        pygame.draw.line(self.screen, COLOR_GRID, (x, y), (x + panel_w - 30, y), 1)
        y += 15

        algo_label = self.font_medium.render("Thuật toán:", True, COLOR_TEXT)
        self.screen.blit(algo_label, (x, y))
        y += 25

        # Nút Minimax
        mm_rect = pygame.Rect(x, y, 120, 30)
        mm_color = COLOR_X if self.ai_algorithm == 'minimax' else COLOR_BUTTON_BG
        pygame.draw.rect(self.screen, mm_color, mm_rect, border_radius=5)
        mm_text = self.font_small.render("Minimax [1]", True, COLOR_TEXT)
        self.screen.blit(mm_text, (x + 10, y + 7))

        # Nút Alpha-Beta
        ab_rect = pygame.Rect(x + 130, y, 130, 30)
        ab_color = COLOR_X if self.ai_algorithm == 'alphabeta' else COLOR_BUTTON_BG
        pygame.draw.rect(self.screen, ab_color, ab_rect, border_radius=5)
        ab_text = self.font_small.render("Alpha-Beta [2]", True, COLOR_TEXT)
        self.screen.blit(ab_text, (x + 140, y + 7))
        y += 45

        # Độ sâu
        depth_label = self.font_medium.render(f"Độ sâu tìm kiếm: {self.search_depth}", 
                                               True, COLOR_TEXT)
        self.screen.blit(depth_label, (x, y))
        y += 25

        for d in range(1, 5):
            d_rect = pygame.Rect(x + (d - 1) * 55, y, 45, 28)
            d_color = COLOR_O if self.search_depth == d else COLOR_BUTTON_BG
            pygame.draw.rect(self.screen, d_color, d_rect, border_radius=5)
            d_text = self.font_small.render(f"D={d}", True, COLOR_TEXT)
            self.screen.blit(d_text, (x + (d - 1) * 55 + 8, y + 6))
        y += 45

        # Thống kê AI
        pygame.draw.line(self.screen, COLOR_GRID, (x, y), (x + panel_w - 30, y), 1)
        y += 15

        stats_title = self.font_medium.render("Thống kê nước đi AI:", True, COLOR_TEXT)
        self.screen.blit(stats_title, (x, y))
        y += 28

        if self.ai_stats:
            stats_data = [
                f"Nước đi: ({self.ai_stats['best_move'][0]}, {self.ai_stats['best_move'][1]})",
                f"Điểm đánh giá: {self.ai_stats['best_score']}",
                f"Số trạng thái xét: {self.ai_stats['nodes_explored']:,}",
                f"Thời gian: {self.ai_stats['time_ms']:.1f} ms",
                f"Thuật toán: {self.ai_stats['algorithm']}",
                f"Độ sâu: {self.ai_stats['depth']}",
            ]
            if 'pruned' in self.ai_stats:
                stats_data.append(f"Số lần cắt nhánh: {self.ai_stats['pruned']:,}")
            
            for stat in stats_data:
                stat_text = self.font_small.render(stat, True, COLOR_TEXT)
                self.screen.blit(stat_text, (x + 5, y))
                y += 22
        else:
            no_stats = self.font_small.render("Chưa có dữ liệu", True, 
                                               (150, 150, 150))
            self.screen.blit(no_stats, (x + 5, y))
            y += 22

        # Hướng dẫn
        y = panel_y + panel_h - 110
        pygame.draw.line(self.screen, COLOR_GRID, (x, y), (x + panel_w - 30, y), 1)
        y += 10

        instructions = [
            "Click: Đánh quân",
            "[1] Minimax  [2] Alpha-Beta",
            "[3][4][5][6] Độ sâu 1/2/3/4",
            "[R] Chơi lại",
            "[Q] Thoát"
        ]
        for instr in instructions:
            instr_text = self.font_small.render(instr, True, (180, 180, 180))
            self.screen.blit(instr_text, (x, y))
            y += 18

    def draw_thinking(self):
        """Hiển thị thông báo AI đang suy nghĩ."""
        if self.ai_thinking:
            text = self.font_medium.render("AI đang suy nghĩ...", True, COLOR_O)
            text_rect = text.get_rect(center=(BOARD_OFFSET_X + BOARD_PX // 2, 
                                               WINDOW_HEIGHT - 25))
            self.screen.blit(text, text_rect)

    def draw_status_bar(self):
        """Vẽ thanh trạng thái dưới cùng."""
        bar_rect = pygame.Rect(0, WINDOW_HEIGHT - 40, WINDOW_WIDTH, 40)
        pygame.draw.rect(self.screen, COLOR_PANEL, bar_rect)
        
        moves = self.board.move_count
        status = f"Số nước đã đi: {moves} | Bàn cờ: {BOARD_SIZE}x{BOARD_SIZE} | Thắng: {WIN_COUNT} quân liên tiếp"
        text = self.font_small.render(status, True, (150, 150, 150))
        self.screen.blit(text, (10, WINDOW_HEIGHT - 30))

    def handle_player_move(self, row, col):
        """Xử lý nước đi của người chơi."""
        if (self.game_over or self.current_player != PLAYER_X or 
            not self.board.is_valid_move(row, col)):
            return

        self.board.make_move(row, col, PLAYER_X)
        self.last_move = (row, col)

        # Kiểm tra kết thúc
        game_over, winner = check_game_over(self.board, row, col)
        if game_over:
            self.game_over = True
            self.winner = winner
            if winner == PLAYER_X:
                self.winning_cells = get_winning_cells(self.board, row, col, PLAYER_X)
            return

        # Chuyển lượt cho AI
        self.current_player = PLAYER_O

    def handle_ai_move(self):
        """Xử lý nước đi của AI."""
        if self.game_over or self.current_player != PLAYER_O:
            return

        self.ai_thinking = True
        # Vẽ lại màn hình để hiện thông báo "đang suy nghĩ"
        self.draw_all()
        pygame.display.flip()

        # Chọn thuật toán
        if self.ai_algorithm == 'minimax':
            result = minimax_search(self.board, self.search_depth, is_ai_turn=True)
        else:
            result = alphabeta_search(self.board, self.search_depth, is_ai_turn=True)

        self.ai_thinking = False

        if result is None:
            return

        self.ai_stats = result
        row, col = result['best_move']
        self.board.make_move(row, col, PLAYER_O)
        self.last_move = (row, col)

        # In thống kê ra console
        print(f"\n--- AI Move ({result['algorithm']}) ---")
        print(f"  Nước đi: ({row}, {col})")
        print(f"  Điểm: {result['best_score']}")
        print(f"  Nodes: {result['nodes_explored']:,}")
        print(f"  Thời gian: {result['time_ms']:.1f} ms")
        if 'pruned' in result:
            print(f"  Cắt nhánh: {result['pruned']:,}")
        print(f"  Độ sâu: {result['depth']}")

        # Kiểm tra kết thúc
        game_over, winner = check_game_over(self.board, row, col)
        if game_over:
            self.game_over = True
            self.winner = winner
            if winner == PLAYER_O:
                self.winning_cells = get_winning_cells(self.board, row, col, PLAYER_O)
            return

        self.current_player = PLAYER_X

    def draw_all(self):
        """Vẽ toàn bộ giao diện."""
        self.screen.fill(COLOR_BG)
        self.draw_board()
        self.draw_pieces()
        self.draw_hover()
        self.draw_panel()
        self.draw_thinking()
        self.draw_status_bar()

    def handle_click_buttons(self, pos):
        """Xử lý click vào các nút trên panel."""
        panel_x = BOARD_OFFSET_X + BOARD_PX + 20
        x = panel_x + 15
        
        # Nút thuật toán (ước lượng vị trí y)
        # Minimax button: khoảng y = panel_y + 15 + 40 + 15 + 35 + 15 + 25 = ~145
        mm_y = BOARD_OFFSET_Y + 145
        if pygame.Rect(x, mm_y, 120, 30).collidepoint(pos):
            self.ai_algorithm = 'minimax'
        elif pygame.Rect(x + 130, mm_y, 130, 30).collidepoint(pos):
            self.ai_algorithm = 'alphabeta'
        
        # Nút độ sâu: y = mm_y + 45 + 25 = ~215
        depth_y = mm_y + 70
        for d in range(1, 5):
            if pygame.Rect(x + (d - 1) * 55, depth_y, 45, 28).collidepoint(pos):
                self.search_depth = d

    def run(self):
        """Vòng lặp chính của trò chơi."""
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    
                elif event.type == pygame.MOUSEMOTION:
                    cell = self.get_cell_from_mouse(event.pos)
                    self.hover_cell = cell
                    
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        # Kiểm tra click trên bàn cờ
                        cell = self.get_cell_from_mouse(event.pos)
                        if cell:
                            self.handle_player_move(cell[0], cell[1])
                        # Kiểm tra click nút panel
                        self.handle_click_buttons(event.pos)
                        
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        self.ai_algorithm = 'minimax'
                    elif event.key == pygame.K_2:
                        self.ai_algorithm = 'alphabeta'
                    elif event.key == pygame.K_3:
                        self.search_depth = 1
                    elif event.key == pygame.K_4:
                        self.search_depth = 2
                    elif event.key == pygame.K_5:
                        self.search_depth = 3
                    elif event.key == pygame.K_6:
                        self.search_depth = 4
                    elif event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_q:
                        running = False

            # AI tự động đi khi đến lượt
            if self.current_player == PLAYER_O and not self.game_over:
                self.handle_ai_move()

            self.draw_all()
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()


# Import WIN_COUNT cho status bar
from game.board import WIN_COUNT


def run_gui():
    """Hàm khởi chạy giao diện GUI."""
    gui = CaroGUI()
    gui.run()


if __name__ == '__main__':
    run_gui()
