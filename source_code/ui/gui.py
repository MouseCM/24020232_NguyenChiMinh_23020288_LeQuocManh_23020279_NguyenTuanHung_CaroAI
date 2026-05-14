"""
GUI module - Premium graphical interface for Gomoku (Pygame).

Design:
  - Dark theme with gradient background
  - Dark wood board with bright borders
  - X/O pieces with glow and shadow effects
  - Rounded information panel with glassmorphism feel
  - Animated thinking indicator
  - Supports search depth 1-6
  - Buttons with hover and active states
"""

import pygame
import sys
import os
import time
import math

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.board import Board, EMPTY, PLAYER_X, PLAYER_O, WIN_COUNT
from game.rules import check_win, check_game_over, get_winning_cells
from ai.minimax import minimax_search
from ai.alphabeta import alphabeta_search

# ========== COLORS ==========
BG_TOP = (15, 20, 30)
BG_BOT = (25, 32, 45)
BOARD_BG = (30, 60, 30)
BOARD_DARK = (25, 50, 25)
BOARD_LINE = (65, 110, 55)
BOARD_DOT = (80, 130, 70)
BOARD_BORDER = (90, 150, 80)

X_COLOR = (80, 160, 255)
X_GLOW = (40, 100, 200, 60)
O_COLOR = (255, 90, 80)
O_GLOW = (200, 50, 40, 60)

HIGHLIGHT_WIN = (255, 220, 50, 120)
HIGHLIGHT_LAST = (255, 180, 30)
HOVER_COLOR = (255, 255, 255, 30)

PANEL_BG = (28, 35, 48, 230)
PANEL_BORDER = (55, 70, 95)
TEXT_PRIMARY = (230, 235, 245)
TEXT_SECONDARY = (160, 170, 190)
TEXT_DIM = (100, 110, 130)

BTN_NORMAL = (45, 55, 75)
BTN_HOVER = (60, 72, 95)
BTN_ACTIVE = (70, 130, 230)
BTN_ACTIVE2 = (230, 80, 70)
BTN_TEXT = (220, 225, 235)

WIN_GREEN = (76, 200, 100)
LOSE_RED = (255, 80, 70)
DRAW_YELLOW = (255, 200, 60)

ACCENT_BLUE = (70, 140, 255)
ACCENT_RED = (255, 85, 75)

# ========== SIZES ==========
CELL_SIZE = 58
BOARD_SIZE = 9
BOARD_PX = CELL_SIZE * BOARD_SIZE
MARGIN = 25
PANEL_W = 310
WINDOW_W = MARGIN + BOARD_PX + MARGIN + PANEL_W + MARGIN
WINDOW_H = MARGIN + BOARD_PX + MARGIN + 45
BOARD_X = MARGIN
BOARD_Y = MARGIN
FPS = 60


class Button:
    """Interactive Button with hover/active effects."""
    def __init__(self, rect, text, font, active=False, color_active=BTN_ACTIVE):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.active = active
        self.hovered = False
        self.color_active = color_active

    def draw(self, surface):
        if self.active:
            color = self.color_active
        elif self.hovered:
            color = BTN_HOVER
        else:
            color = BTN_NORMAL
            
        pygame.draw.rect(surface, color, self.rect, border_radius=6)
        
        # Subtle border
        border_color = (min(color[0]+30, 255), min(color[1]+30, 255), min(color[2]+30, 255))
        pygame.draw.rect(surface, border_color, self.rect, 1, border_radius=6)
        
        txt = self.font.render(self.text, True, BTN_TEXT)
        txt_rect = txt.get_rect(center=self.rect.center)
        surface.blit(txt, txt_rect)

    def check_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)

    def check_click(self, pos):
        return self.rect.collidepoint(pos)


class CaroGUI:
    """Premium Graphical Interface for Caro AI."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.display.set_caption("✦ Caro AI — Minimax & Alpha-Beta Pruning")
        self.clock = pygame.time.Clock()

        # Fonts
        self.font_title = pygame.font.SysFont("Arial", 24, bold=True)
        self.font_section = pygame.font.SysFont("Arial", 16, bold=True)
        self.font_body = pygame.font.SysFont("Arial", 14)
        self.font_small = pygame.font.SysFont("Arial", 12)
        self.font_btn = pygame.font.SysFont("Arial", 13, bold=True)
        self.font_status = pygame.font.SysFont("Arial", 13)

        # State
        self.board = Board(BOARD_SIZE)
        self.current_player = PLAYER_X
        self.game_over = False
        self.winner = None
        self.winning_cells = []
        self.last_move = None
        self.ai_algorithm = 'alphabeta'
        self.search_depth = 4
        self.ai_stats = None
        self.hover_cell = None
        self.ai_thinking = False
        self.think_anim = 0.0
        self.move_log = []
        self.last_move_time = 0

        # Buttons setup
        px = MARGIN + BOARD_PX + MARGIN
        bw = 130
        by_algo = BOARD_Y + 85
        self.btn_minimax = Button((px, by_algo, bw, 30), "Minimax", self.font_btn)
        self.btn_alphabeta = Button((px + bw + 8, by_algo, bw, 30), "Alpha-Beta", self.font_btn, True)

        by_depth = by_algo + 60
        dw = 40
        dg = 5
        self.depth_buttons = []
        for i, d in enumerate(range(1, 7)):
            btn = Button((px + i * (dw + dg), by_depth, dw, 28), str(d), self.font_btn,
                         active=(d == self.search_depth))
            self.depth_buttons.append((d, btn))

        # Restart button
        self.btn_restart = Button(
            (px, BOARD_Y + BOARD_PX - 38, PANEL_W - MARGIN, 34),
            "↻ Restart Game  [R]", self.font_btn, color_active=BTN_ACTIVE2
        )

    def reset_game(self):
        self.board = Board(BOARD_SIZE)
        self.current_player = PLAYER_X
        self.game_over = False
        self.winner = None
        self.winning_cells = []
        self.last_move = None
        self.ai_stats = None
        self.ai_thinking = False
        self.move_log = []
        self.last_move_time = 0

    def get_cell_from_mouse(self, pos):
        x, y = pos
        x -= BOARD_X
        y -= BOARD_Y
        if 0 <= x < BOARD_PX and 0 <= y < BOARD_PX:
            return y // CELL_SIZE, x // CELL_SIZE
        return None

    # ========== DRAWING ==========

    def _draw_bg(self):
        """Gradient background."""
        for y in range(WINDOW_H):
            t = y / WINDOW_H
            r = int(BG_TOP[0] * (1-t) + BG_BOT[0] * t)
            g = int(BG_TOP[1] * (1-t) + BG_BOT[1] * t)
            b = int(BG_TOP[2] * (1-t) + BG_BOT[2] * t)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (WINDOW_W, y))

    def _draw_board(self):
        """Draws the wooden board grid."""
        # Board shadow
        shadow = pygame.Rect(BOARD_X + 4, BOARD_Y + 4, BOARD_PX, BOARD_PX)
        shadow_surf = pygame.Surface((BOARD_PX, BOARD_PX), pygame.SRCALPHA)
        shadow_surf.fill((0, 0, 0, 50))
        self.screen.blit(shadow_surf, shadow)

        # Board body
        board_rect = pygame.Rect(BOARD_X, BOARD_Y, BOARD_PX, BOARD_PX)
        pygame.draw.rect(self.screen, BOARD_BG, board_rect)

        # Inner cells - alternating shade
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                cx = BOARD_X + c * CELL_SIZE
                cy = BOARD_Y + r * CELL_SIZE
                if (r + c) % 2 == 0:
                    pygame.draw.rect(self.screen, BOARD_DARK,
                                     (cx, cy, CELL_SIZE, CELL_SIZE))

        # Grid lines
        for i in range(BOARD_SIZE + 1):
            x = BOARD_X + i * CELL_SIZE
            y = BOARD_Y + i * CELL_SIZE
            pygame.draw.line(self.screen, BOARD_LINE, (x, BOARD_Y), (x, BOARD_Y + BOARD_PX), 1)
            pygame.draw.line(self.screen, BOARD_LINE, (BOARD_X, y), (BOARD_X + BOARD_PX, y), 1)

        # Star points (decorative dots)
        for sr, sc in [(2, 2), (2, 6), (6, 2), (6, 6), (4, 4)]:
            px = BOARD_X + sc * CELL_SIZE + CELL_SIZE // 2
            py = BOARD_Y + sr * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(self.screen, BOARD_DOT, (px, py), 4)

        # Border
        pygame.draw.rect(self.screen, BOARD_BORDER, board_rect, 2)

    def _draw_pieces(self):
        """Draws the pieces with glow and drop-in animations."""
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                cell = self.board.get_cell(r, c)
                if cell == EMPTY:
                    continue

                cx = BOARD_X + c * CELL_SIZE + CELL_SIZE // 2
                cy = BOARD_Y + r * CELL_SIZE + CELL_SIZE // 2

                # Highlight winning cells
                if (r, c) in self.winning_cells:
                    glow = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                    glow.fill(HIGHLIGHT_WIN)
                    self.screen.blit(glow, (BOARD_X + c * CELL_SIZE, BOARD_Y + r * CELL_SIZE))

                # Highlight last played move
                elif self.last_move and (r, c) == self.last_move:
                    pygame.draw.rect(self.screen, HIGHLIGHT_LAST,
                                     (BOARD_X + c * CELL_SIZE + 1,
                                      BOARD_Y + r * CELL_SIZE + 1,
                                      CELL_SIZE - 2, CELL_SIZE - 2), 2, border_radius=3)

                # Scaling animation for piece drop-in
                scale = 1.0
                if self.last_move and (r, c) == self.last_move:
                    elapsed = time.time() - self.last_move_time
                    anim_dur = 0.25
                    if elapsed < anim_dur:
                        t = elapsed / anim_dur
                        scale = 1.0 - math.pow(1.0 - t, 3) # Cubic ease out

                if cell == PLAYER_X:
                    # Glow
                    glow_surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                    pygame.draw.circle(glow_surf, X_GLOW, (CELL_SIZE//2, CELL_SIZE//2), 22 * scale)
                    self.screen.blit(glow_surf, (BOARD_X + c * CELL_SIZE, BOARD_Y + r * CELL_SIZE))
                    
                    # X shape
                    off = (CELL_SIZE // 4) * scale
                    pygame.draw.line(self.screen, X_COLOR, (cx-off, cy-off), (cx+off, cy+off), 3)
                    pygame.draw.line(self.screen, X_COLOR, (cx+off, cy-off), (cx-off, cy+off), 3)

                elif cell == PLAYER_O:
                    # Glow
                    glow_surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                    pygame.draw.circle(glow_surf, O_GLOW, (CELL_SIZE//2, CELL_SIZE//2), 22 * scale)
                    self.screen.blit(glow_surf, (BOARD_X + c * CELL_SIZE, BOARD_Y + r * CELL_SIZE))
                    
                    # Circle shape
                    pygame.draw.circle(self.screen, O_COLOR, (cx, cy), max(2, int((CELL_SIZE // 3) * scale)), 3)

    def _draw_hover(self):
        """Hover effect for empty cells."""
        if (self.hover_cell and not self.game_over
                and self.current_player == PLAYER_X and not self.ai_thinking):
            r, c = self.hover_cell
            if self.board.is_valid_move(r, c):
                surf = pygame.Surface((CELL_SIZE - 2, CELL_SIZE - 2), pygame.SRCALPHA)
                surf.fill(HOVER_COLOR)
                self.screen.blit(surf, (BOARD_X + c * CELL_SIZE + 1,
                                        BOARD_Y + r * CELL_SIZE + 1))
                
                # Ghost X
                cx = BOARD_X + c * CELL_SIZE + CELL_SIZE // 2
                cy = BOARD_Y + r * CELL_SIZE + CELL_SIZE // 2
                off = CELL_SIZE // 4
                ghost_color = (X_COLOR[0], X_COLOR[1], X_COLOR[2], 80)
                
                gs = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                cc = CELL_SIZE // 2
                pygame.draw.line(gs, ghost_color, (cc-off, cc-off), (cc+off, cc+off), 2)
                pygame.draw.line(gs, ghost_color, (cc+off, cc-off), (cc-off, cc+off), 2)
                self.screen.blit(gs, (BOARD_X + c * CELL_SIZE, BOARD_Y + r * CELL_SIZE))

    def _draw_panel(self):
        """Draws the right-side information panel."""
        px = MARGIN + BOARD_PX + MARGIN
        py = BOARD_Y
        pw = PANEL_W - MARGIN
        ph = BOARD_PX

        # Panel background
        panel_surf = pygame.Surface((pw, ph), pygame.SRCALPHA)
        panel_surf.fill(PANEL_BG)
        self.screen.blit(panel_surf, (px, py))
        pygame.draw.rect(self.screen, PANEL_BORDER, (px, py, pw, ph), 1, border_radius=8)

        x = px + 14
        y = py + 14

        # Title
        title = self.font_title.render("CARO AI", True, TEXT_PRIMARY)
        self.screen.blit(title, (x, y))
        
        # Version tag
        ver = self.font_small.render("v2.0 — Optimized", True, ACCENT_BLUE)
        self.screen.blit(ver, (x + 105, y + 8))
        y += 36

        # Divider
        pygame.draw.line(self.screen, PANEL_BORDER, (x, y), (x + pw - 28, y), 1)
        y += 10

        # Turn indicator
        if not self.game_over:
            if self.current_player == PLAYER_X:
                turn_text = "▶ Turn: Player (X)"
                turn_color = X_COLOR
            else:
                turn_text = "▶ Turn: AI is thinking..."
                turn_color = O_COLOR
        else:
            if self.winner == PLAYER_X:
                turn_text = "★ PLAYER WINS!"
                turn_color = WIN_GREEN
            elif self.winner == PLAYER_O:
                turn_text = "★ AI WINS!"
                turn_color = LOSE_RED
            else:
                turn_text = "★ DRAW!"
                turn_color = DRAW_YELLOW

        txt = self.font_section.render(turn_text, True, turn_color)
        self.screen.blit(txt, (x, y))
        y += 28

        # Algorithm section
        pygame.draw.line(self.screen, PANEL_BORDER, (x, y), (x + pw - 28, y), 1)
        y += 8
        self.screen.blit(self.font_small.render("ALGORITHM", True, TEXT_DIM), (x, y))
        y += 18

        self.btn_minimax.rect.topleft = (px + 14, y)
        self.btn_alphabeta.rect.topleft = (px + 14 + 138, y)
        self.btn_minimax.active = (self.ai_algorithm == 'minimax')
        self.btn_alphabeta.active = (self.ai_algorithm == 'alphabeta')
        self.btn_minimax.draw(self.screen)
        self.btn_alphabeta.draw(self.screen)
        y += 38

        # Depth section
        self.screen.blit(self.font_small.render("SEARCH DEPTH", True, TEXT_DIM), (x, y))
        y += 18
        for i, (d, btn) in enumerate(self.depth_buttons):
            btn.rect.topleft = (px + 14 + i * 45, y)
            btn.active = (d == self.search_depth)
            btn.draw(self.screen)
        y += 38

        # Stats section
        pygame.draw.line(self.screen, PANEL_BORDER, (x, y), (x + pw - 28, y), 1)
        y += 8
        self.screen.blit(self.font_small.render("AI STATISTICS", True, TEXT_DIM), (x, y))
        y += 20

        if self.ai_stats:
            stats_lines = [
                ("Last Move", f"({self.ai_stats['best_move'][0]}, {self.ai_stats['best_move'][1]})"),
                ("Eval Score", f"{self.ai_stats['best_score']:,}"),
                ("Nodes Explored", f"{self.ai_stats['nodes_explored']:,}"),
                ("Compute Time", f"{self.ai_stats['time_ms']:.0f} ms"),
                ("Depth Reached", f"{self.ai_stats['depth']}"),
            ]
            if 'pruned' in self.ai_stats:
                stats_lines.append(("Branches Pruned", f"{self.ai_stats['pruned']:,}"))
            if 'tt_hits' in self.ai_stats and self.ai_stats['tt_hits'] > 0:
                stats_lines.append(("Cache Hits", f"{self.ai_stats['tt_hits']:,}"))

            for label, value in stats_lines:
                lbl = self.font_small.render(label + ":", True, TEXT_SECONDARY)
                val = self.font_small.render(value, True, TEXT_PRIMARY)
                self.screen.blit(lbl, (x + 4, y))
                self.screen.blit(val, (x + 120, y))
                y += 18
        else:
            self.screen.blit(self.font_small.render("Awaiting data...", True, TEXT_DIM), (x + 4, y))
            y += 18

        # Restart button
        self.btn_restart.rect.topleft = (px + 14, py + ph - 42)
        self.btn_restart.active = True
        self.btn_restart.draw(self.screen)

    def _draw_thinking_anim(self):
        """Animated dots while the AI computes."""
        if self.ai_thinking:
            self.think_anim += 0.05
            dots = "." * (int(self.think_anim) % 4)
            txt = self.font_status.render(f"AI is analyzing{dots}", True, O_COLOR)
            rect = txt.get_rect(center=(BOARD_X + BOARD_PX // 2, WINDOW_H - 22))
            self.screen.blit(txt, rect)

    def _draw_status_bar(self):
        """Bottom status bar with shortcuts."""
        bar_y = WINDOW_H - 45
        pygame.draw.rect(self.screen, (20, 25, 35), (0, bar_y, WINDOW_W, 45))
        pygame.draw.line(self.screen, PANEL_BORDER, (0, bar_y), (WINDOW_W, bar_y), 1)

        algo_name = "Alpha-Beta" if self.ai_algorithm == 'alphabeta' else "Minimax"
        status = (f"Board {BOARD_SIZE}×{BOARD_SIZE} │ Win Con: {WIN_COUNT} │ "
                  f"{algo_name} D={self.search_depth} │ Moves: {self.board.move_count}")
        txt = self.font_small.render(status, True, TEXT_DIM)
        self.screen.blit(txt, (12, bar_y + 6))

        # Keyboard Shortcuts
        keys = "[1] MM  [2] AB │ [3-8] Depth │ [R] Reset │ [Q] Quit"
        ktxt = self.font_small.render(keys, True, (70, 80, 95))
        self.screen.blit(ktxt, (12, bar_y + 24))

    # ========== LOGIC ==========

    def handle_player_move(self, row, col):
        if (self.game_over or self.current_player != PLAYER_X
                or not self.board.is_valid_move(row, col)):
            return
            
        self.board.make_move(row, col, PLAYER_X)
        self.last_move = (row, col)
        self.last_move_time = time.time()
        self.move_log.append(('X', row, col))

        game_over, winner = check_game_over(self.board, row, col)
        if game_over:
            self.game_over = True
            self.winner = winner
            if winner == PLAYER_X:
                self.winning_cells = get_winning_cells(self.board, row, col, PLAYER_X)
            return
            
        self.current_player = PLAYER_O

    def handle_ai_move(self):
        if self.game_over or self.current_player != PLAYER_O:
            return
            
        self.ai_thinking = True
        self.draw_all()
        pygame.display.flip()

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
        self.last_move_time = time.time()
        self.move_log.append(('O', row, col))

        print(f"\n--- AI ({result['algorithm']} D={result['depth']}) ---")
        print(f"  Move: ({row},{col})  Score: {result['best_score']}")
        print(f"  Nodes: {result['nodes_explored']:,}  Time: {result['time_ms']:.0f}ms")
        if 'pruned' in result:
            print(f"  Pruned: {result['pruned']:,}  TT hits: {result.get('tt_hits', 0):,}")

        game_over, winner = check_game_over(self.board, row, col)
        if game_over:
            self.game_over = True
            self.winner = winner
            if winner == PLAYER_O:
                self.winning_cells = get_winning_cells(self.board, row, col, PLAYER_O)
            return
            
        self.current_player = PLAYER_X

    def draw_all(self):
        self._draw_bg()
        self._draw_board()
        self._draw_pieces()
        self._draw_hover()
        self._draw_panel()
        self._draw_thinking_anim()
        self._draw_status_bar()

    def _update_button_hovers(self, pos):
        self.btn_minimax.check_hover(pos)
        self.btn_alphabeta.check_hover(pos)
        self.btn_restart.check_hover(pos)
        for _, btn in self.depth_buttons:
            btn.check_hover(pos)

    def _handle_button_clicks(self, pos):
        if self.btn_minimax.check_click(pos):
            self.ai_algorithm = 'minimax'
        elif self.btn_alphabeta.check_click(pos):
            self.ai_algorithm = 'alphabeta'
        elif self.btn_restart.check_click(pos):
            self.reset_game()
            
        for d, btn in self.depth_buttons:
            if btn.check_click(pos):
                self.search_depth = d

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEMOTION:
                    self.hover_cell = self.get_cell_from_mouse(event.pos)
                    self._update_button_hovers(event.pos)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    cell = self.get_cell_from_mouse(event.pos)
                    if cell:
                        self.handle_player_move(cell[0], cell[1])
                    self._handle_button_clicks(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        self.ai_algorithm = 'minimax'
                    elif event.key == pygame.K_2:
                        self.ai_algorithm = 'alphabeta'
                    elif event.key in (pygame.K_3, pygame.K_4, pygame.K_5,
                                       pygame.K_6, pygame.K_7, pygame.K_8):
                        self.search_depth = event.key - pygame.K_3 + 1
                    elif event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_q:
                        running = False

            if self.current_player == PLAYER_O and not self.game_over:
                self.handle_ai_move()

            self.draw_all()
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()


def run_gui():
    gui = CaroGUI()
    gui.run()

if __name__ == '__main__':
    run_gui()
