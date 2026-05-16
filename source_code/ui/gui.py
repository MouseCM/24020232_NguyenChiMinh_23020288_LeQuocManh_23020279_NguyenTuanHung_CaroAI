"""
Pygame GUI for the Caro AI project.

Changes from original:
  - Cell size is computed dynamically so every board size (9/11/13/15) occupies
    the same ~670-pixel footprint on screen.
  - Window is resizable; dragging a corner scales the board to fill available space.
  - A "BOARD SIZE" row in the control panel lets users switch without the CLI.
  - Status-bar text is split across two lines and truncated when the window is
    narrower than the text, so nothing ever overflows off-screen.
"""

import math
import os
import sys
import time

import pygame

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from ai.alphabeta import alphabeta_search
from ai.minimax import minimax_search
from game.board import Board, EMPTY, PLAYER_X, PLAYER_O, WIN_COUNT
from game.rules import check_game_over, get_winning_cells

# ── Palette ───────────────────────────────────────────────────────────────────
BG_TOP       = (10, 10, 10)
BG_BOTTOM    = (15, 15, 15)
BOARD_BG     = (35, 35, 35)
BOARD_ALT    = (45, 45, 45)
BOARD_LINE   = (80, 80, 80)
BOARD_BORDER = (100, 100, 100)
BOARD_DOT    = (150, 150, 150)

PANEL_BG     = (20, 20, 20, 245)
PANEL_BORDER = (60, 60, 60)
PANEL_SHADOW = (0, 0, 0, 80)

TEXT_PRIMARY   = (255, 255, 255)
TEXT_SECONDARY = (200, 200, 200)
TEXT_MUTED     = (150, 150, 150)

BTN_NORMAL      = (40, 40, 40)
BTN_HOVER       = (60, 60, 60)
BTN_ACTIVE      = (68, 109, 195)
BTN_ACCENT      = (200, 90, 62)
BTN_SUCCESS     = (70, 140, 103)
BTN_TEXT        = (255, 255, 255)
BTN_TEXT_ACTIVE = (255, 255, 255)

X_COLOR            = (84, 147, 244)
X_GLOW             = (54, 117, 214, 85)
O_COLOR            = (235, 124, 91)
O_GLOW             = (205, 94, 61, 85)
WIN_HIGHLIGHT      = (243, 197, 69, 110)
LAST_MOVE_RING     = (245, 154, 52)
HOVER_FILL         = (255, 255, 255, 48)

STATUS_BG   = (10, 10, 10)
STATUS_TEXT = (200, 200, 200)
STATUS_MUTED= (150, 150, 150)

# ── Fixed layout constants ────────────────────────────────────────────────────
MARGIN        = 16
PANEL_W       = 330
STATUS_H      = 50          # height of the bottom status bar
FPS           = 60

BOARD_PX_BASE = 670         # target board pixel size; cell size adapts to fit
MIN_CELL      = 28
MAX_CELL      = 80
PANEL_MIN_H   = 670         # tall enough for all controls including new row

VALID_SIZES   = [9, 11, 13, 15]

PROFILE_NOTES = {
    'standard': [
        "Baseline mode for fair Minimax vs Alpha-Beta",
        "comparison. Uses official benchmark behavior.",
    ],
    'optimized': [
        "Faster demo: move ordering + branch reduction.",
        "Alpha-Beta also uses iterative deepening + TT.",
    ],
}

ALGORITHM_LABELS = {
    'minimax':   "Minimax",
    'alphabeta': "Alpha-Beta",
}


# ── Button widget ─────────────────────────────────────────────────────────────

class Button:
    """Lightweight rectangular button with hover and active-state colours."""

    def __init__(self, rect, text, font, active=False, color_active=BTN_ACTIVE):
        self.rect         = pygame.Rect(rect)
        self.text         = text
        self.font         = font
        self.active       = active
        self.hovered      = False
        self.color_active = color_active

    def draw(self, surface):
        fill  = self.color_active if self.active else (BTN_HOVER if self.hovered else BTN_NORMAL)
        tcolr = BTN_TEXT_ACTIVE   if self.active else BTN_TEXT
        shadow = pygame.Rect(self.rect.x, self.rect.y + 2, self.rect.width, self.rect.height)
        pygame.draw.rect(surface, (0, 0, 0, 18), shadow,     border_radius=10)
        pygame.draw.rect(surface, fill,           self.rect,  border_radius=10)
        pygame.draw.rect(surface, PANEL_BORDER,   self.rect, 1, border_radius=10)
        label = self.font.render(self.text, True, tcolr)
        surface.blit(label, label.get_rect(center=self.rect.center))

    def check_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)

    def check_click(self, pos):
        return self.rect.collidepoint(pos)


# ── Main GUI class ─────────────────────────────────────────────────────────────

class CaroGUI:
    """Interactive desktop interface for playing and comparing Caro AI modes."""

    # ── Initialisation ────────────────────────────────────────────────────────

    def __init__(self, profile='standard', depth=4):
        pygame.init()

        # Fonts (slightly smaller than the original to stay within the panel)
        self.font_title   = pygame.font.SysFont("trebuchetms", 22, bold=True)
        self.font_section = pygame.font.SysFont("trebuchetms", 15, bold=True)
        self.font_body    = pygame.font.SysFont("trebuchetms", 13)
        self.font_small   = pygame.font.SysFont("trebuchetms", 12)
        self.font_btn     = pygame.font.SysFont("trebuchetms", 12, bold=True)
        self.font_status  = pygame.font.SysFont("trebuchetms", 12)

        # AI configuration (per-player)
        self.ai_algorithm  = {PLAYER_X: 'minimax',  PLAYER_O: 'alphabeta'}
        self.ai_profile    = {PLAYER_X: 'standard', PLAYER_O: 'optimized'}
        self.search_depth  = {PLAYER_X: max(1, min(6, depth)),
                               PLAYER_O: max(1, min(6, depth))}
        self.starting_player = PLAYER_X
        self.game_mode     = 'human_vs_ai'
        self.config_target = PLAYER_O
        self.board_size    = 9      # default board size

        # Compute initial layout geometry
        self._recompute_layout()

        self.screen = pygame.display.set_mode(
            (self.win_w, self.win_h), pygame.RESIZABLE
        )
        pygame.display.set_caption("Caro AI – Search Playground")
        self.clock = pygame.time.Clock()

        # Match state
        self.board          = Board(self.board_size)
        self.current_player = PLAYER_X
        self.game_over      = False
        self.winner         = None
        self.winning_cells  = []
        self.last_move      = None
        self.last_move_time = 0.0
        self.ai_stats       = None
        self.hover_cell     = None
        self.ai_thinking    = False
        self.think_anim     = 0.0
        self.move_log       = []

        self._create_buttons()
        self.reset_game(starting_player=self.starting_player)

    # ── Layout helpers ────────────────────────────────────────────────────────

    def _recompute_layout(self, win_w=None, win_h=None):
        """Derive cell_size and all window dimensions from current board_size.

        When *win_w* / *win_h* are supplied (window resize event), the cell
        size is scaled to the available area instead of the fixed base.
        """
        if win_w is not None and win_h is not None:
            # Scale board into whatever space the user has dragged to
            avail_w = win_w - MARGIN * 3 - PANEL_W
            avail_h = win_h - MARGIN - STATUS_H
            max_px  = min(avail_w, avail_h)
            self.cell_size = max(MIN_CELL, min(MAX_CELL, max_px // self.board_size))
            self.board_px  = self.cell_size * self.board_size
            self.win_w     = win_w
            self.win_h     = win_h
        else:
            # Default: keep board_px ≈ BOARD_PX_BASE regardless of board_size
            self.cell_size = max(MIN_CELL, min(MAX_CELL, BOARD_PX_BASE // self.board_size))
            self.board_px  = self.cell_size * self.board_size
            self.win_w     = MARGIN + self.board_px + MARGIN + PANEL_W + MARGIN
            self.win_h     = MARGIN + max(self.board_px, PANEL_MIN_H) + STATUS_H

        self.board_x = MARGIN
        self.board_y = MARGIN
        self.panel_h = max(self.board_px, PANEL_MIN_H)

    def _on_resize(self, w, h):
        """Called whenever the window dimensions change (drag or board-size switch)."""
        self._recompute_layout(win_w=w, win_h=h)
        self._create_buttons()

    def _get_star_points(self):
        """Return star-dot positions scaled to the current board size."""
        s = self.board_size
        if s == 9:
            return [(2, 2), (2, 6), (6, 2), (6, 6), (4, 4)]
        if s == 11:
            return [(2, 2), (2, 8), (8, 2), (8, 8), (5, 5)]
        if s == 13:
            return [(3, 3), (3, 9), (9, 3), (9, 9), (6, 6)]
        if s == 15:
            return [(3, 3), (3, 7), (3, 11),
                    (7, 3), (7, 7), (7, 11),
                    (11, 3), (11, 7), (11, 11)]
        return []

    # ── Button creation ───────────────────────────────────────────────────────

    def _create_buttons(self):
        """Instantiate every control button, sized to fit the current panel width."""
        bx      = MARGIN + self.board_px + MARGIN + 16   # left edge inside panel
        inner_w = PANEL_W - 32                            # usable panel width
        half_w  = (inner_w - 8) // 2                     # width for a pair of buttons

        def pair(t1, t2, ca1=BTN_ACTIVE, ca2=BTN_ACTIVE):
            b1 = Button((bx,              0, half_w, 28), t1, self.font_btn, color_active=ca1)
            b2 = Button((bx + half_w + 8, 0, half_w, 28), t2, self.font_btn, color_active=ca2)
            return b1, b2

        self.btn_config_x,    self.btn_config_o    = pair("Player X (AI 1)", "Player O (AI 2)",
                                                           BTN_ACTIVE, BTN_ACCENT)
        self.btn_minimax,     self.btn_alphabeta   = pair("Minimax",     "Alpha-Beta")
        self.btn_standard,    self.btn_optimized   = pair("Standard",    "Optimized",
                                                           BTN_ACTIVE, BTN_SUCCESS)
        self.btn_mode_hvai,   self.btn_mode_aivai  = pair("Human vs AI", "AI vs AI",
                                                           BTN_ACTIVE, BTN_ACCENT)
        self.btn_human_first, self.btn_ai_first    = pair("Human First", "AI First",
                                                           BTN_ACTIVE, BTN_ACCENT)
        self.btn_undo         = Button((bx,              0, half_w, 28), "Undo  [U]",    self.font_btn, color_active=BTN_ACCENT)
        self.btn_restart      = Button((bx + half_w + 8, 0, half_w, 28), "Restart  [R]", self.font_btn)

        # Depth buttons: 6 buttons spread across inner_w
        dw = (inner_w - 5 * 4) // 6
        self.depth_buttons = [
            (d, Button((bx + i * (dw + 4), 0, dw, 28), str(d), self.font_btn))
            for i, d in enumerate(range(1, 7))
        ]

        # Board-size buttons: 4 options across inner_w
        bsw = (inner_w - 3 * 6) // 4
        self.board_size_buttons = [
            (sz, Button((bx + i * (bsw + 6), 0, bsw, 28), f"{sz}×{sz}", self.font_btn))
            for i, sz in enumerate(VALID_SIZES)
        ]

    # ── Game state ─────────────────────────────────────────────────────────────

    def _next_player_from_state(self):
        if self.board.move_count % 2 == 0:
            return self.starting_player
        return PLAYER_O if self.starting_player == PLAYER_X else PLAYER_X

    def _sync_last_move_from_history(self):
        if self.board.move_history:
            r, c, _ = self.board.move_history[-1]
            self.last_move = (r, c)
            self.last_move_time = time.time()
        else:
            self.last_move = None
            self.last_move_time = 0.0

    def reset_game(self, starting_player=None, game_mode=None):
        """Start a fresh match, optionally changing who moves first."""
        if starting_player in {PLAYER_X, PLAYER_O}:
            self.starting_player = starting_player
        if game_mode in {'human_vs_ai', 'ai_vs_ai'}:
            self.game_mode = game_mode

        self.board          = Board(self.board_size)
        self.current_player = self.starting_player
        self.game_over      = False
        self.winner         = None
        self.winning_cells  = []
        self.last_move      = None
        self.last_move_time = 0.0
        self.ai_stats       = None
        self.ai_thinking    = False
        self.think_anim     = 0.0
        self.hover_cell     = None
        self.move_log       = []

    def change_board_size(self, new_size):
        """Switch to a different board size, resize the window, and restart."""
        if new_size not in VALID_SIZES or new_size == self.board_size:
            return
        self.board_size = new_size
        self._recompute_layout()
        self.screen = pygame.display.set_mode(
            (self.win_w, self.win_h), pygame.RESIZABLE
        )
        self._create_buttons()
        self.reset_game()

    def _undo_single_move(self):
        if not self.board.move_history:
            return None
        r, c, p = self.board.move_history[-1]
        self.board.undo_move(r, c)
        if self.move_log:
            self.move_log.pop()
        return r, c, p

    def undo_last_turn(self):
        """Undo the last full exchange so the human can replay."""
        if self.ai_thinking or not self.board.move_history:
            return
        self.game_over     = False
        self.winner        = None
        self.winning_cells = []
        self.ai_stats      = None
        _, _, last = self.board.move_history[-1]
        self._undo_single_move()
        if last == PLAYER_O and self.board.move_history:
            self._undo_single_move()
        self.current_player = self._next_player_from_state()
        self._sync_last_move_from_history()

    def get_cell_from_mouse(self, pos):
        x, y = pos[0] - self.board_x, pos[1] - self.board_y
        if 0 <= x < self.board_px and 0 <= y < self.board_px:
            return y // self.cell_size, x // self.cell_size
        return None

    # ── Drawing ───────────────────────────────────────────────────────────────

    def _draw_bg(self):
        """Vertical gradient background, drawn efficiently via a 1-pixel-wide surface."""
        grad = pygame.Surface((1, self.win_h))
        for y in range(self.win_h):
            t = y / self.win_h
            r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
            g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
            b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
            grad.set_at((0, y), (r, g, b))
        self.screen.blit(
            pygame.transform.scale(grad, (self.win_w, self.win_h)), (0, 0)
        )

    def _draw_board(self):
        bx, by  = self.board_x, self.board_y
        bpx, cs = self.board_px, self.cell_size

        # Shadow
        sh = pygame.Surface((bpx, bpx), pygame.SRCALPHA)
        sh.fill((0, 0, 0, 48))
        self.screen.blit(sh, (bx + 5, by + 6))

        board_rect = pygame.Rect(bx, by, bpx, bpx)
        pygame.draw.rect(self.screen, BOARD_BG, board_rect, border_radius=14)

        # Alternating squares
        for row in range(self.board_size):
            for col in range(self.board_size):
                fill = BOARD_BG if (row + col) % 2 == 0 else BOARD_ALT
                pygame.draw.rect(self.screen, fill,
                                 (bx + col * cs, by + row * cs, cs, cs))

        # Grid lines
        for i in range(self.board_size + 1):
            pygame.draw.line(self.screen, BOARD_LINE,
                             (bx + i * cs, by), (bx + i * cs, by + bpx), 1)
            pygame.draw.line(self.screen, BOARD_LINE,
                             (bx, by + i * cs), (bx + bpx, by + i * cs), 1)

        # Star dots (radius scales with cell size)
        dot_r = max(3, cs // 18)
        for sr, sc in self._get_star_points():
            px = bx + sc * cs + cs // 2
            py = by + sr * cs + cs // 2
            pygame.draw.circle(self.screen, BOARD_DOT, (px, py), dot_r)

        pygame.draw.rect(self.screen, BOARD_BORDER, board_rect, 2, border_radius=14)

    def _draw_pieces(self):
        bx, by, cs = self.board_x, self.board_y, self.cell_size
        lw = max(2, cs // 18)   # line width scales with cell

        for row in range(self.board_size):
            for col in range(self.board_size):
                cell = self.board.get_cell(row, col)
                if cell == EMPTY:
                    continue

                cl = bx + col * cs
                ct = by + row * cs
                cx = cl + cs // 2
                cy = ct + cs // 2

                if (row, col) in self.winning_cells:
                    glow = pygame.Surface((cs, cs), pygame.SRCALPHA)
                    glow.fill(WIN_HIGHLIGHT)
                    self.screen.blit(glow, (cl, ct))
                elif self.last_move and (row, col) == self.last_move:
                    pygame.draw.rect(self.screen, LAST_MOVE_RING,
                                     (cl + 2, ct + 2, cs - 4, cs - 4), 2, border_radius=8)

                # Entrance pop animation on the last placed stone
                scale = 1.0
                if self.last_move and (row, col) == self.last_move:
                    elapsed = time.time() - self.last_move_time
                    if elapsed < 0.22:
                        scale = 1.0 - math.pow(1.0 - elapsed / 0.22, 3)

                if cell == PLAYER_X:
                    gs = pygame.Surface((cs, cs), pygame.SRCALPHA)
                    pygame.draw.circle(gs, X_GLOW, (cs // 2, cs // 2),
                                       int(cs * 0.3 * scale))
                    self.screen.blit(gs, (cl, ct))
                    off = max(4, int(cs * 0.33 * scale))
                    pygame.draw.line(self.screen, X_COLOR,
                                     (cx - off, cy - off), (cx + off, cy + off), lw)
                    pygame.draw.line(self.screen, X_COLOR,
                                     (cx + off, cy - off), (cx - off, cy + off), lw)
                else:
                    gs = pygame.Surface((cs, cs), pygame.SRCALPHA)
                    pygame.draw.circle(gs, O_GLOW, (cs // 2, cs // 2),
                                       int(cs * 0.3 * scale))
                    self.screen.blit(gs, (cl, ct))
                    r = max(3, int(cs // 3 * scale))
                    pygame.draw.circle(self.screen, O_COLOR, (cx, cy), r, lw)

    def _draw_hover(self):
        if (self.hover_cell is None
                or self.game_over
                or self.game_mode == 'ai_vs_ai'
                or self.current_player != PLAYER_X
                or self.ai_thinking):
            return
        row, col = self.hover_cell
        if not self.board.is_valid_move(row, col):
            return
        bx, by, cs = self.board_x, self.board_y, self.cell_size
        cl, ct = bx + col * cs, by + row * cs
        ov = pygame.Surface((cs - 4, cs - 4), pygame.SRCALPHA)
        ov.fill(HOVER_FILL)
        self.screen.blit(ov, (cl + 2, ct + 2))
        gh  = pygame.Surface((cs, cs), pygame.SRCALPHA)
        off = cs // 4
        c   = cs // 2
        col_a = (*X_COLOR, 90)
        pygame.draw.line(gh, col_a, (c - off, c - off), (c + off, c + off), 2)
        pygame.draw.line(gh, col_a, (c + off, c - off), (c - off, c + off), 2)
        self.screen.blit(gh, (cl, ct))

    # ── Panel helpers ──────────────────────────────────────────────────────────

    def _truncate(self, font, text, max_w):
        """Clip *text* with an ellipsis so it fits within *max_w* pixels."""
        if font.size(text)[0] <= max_w:
            return text
        while len(text) > 1 and font.size(text[:-1] + "…")[0] > max_w:
            text = text[:-1]
        return text[:-1] + "…"

    def _draw_wrapped_lines(self, x, y, lines, color):
        for line in lines:
            self.screen.blit(self.font_small.render(line, True, color), (x, y))
            y += 16
        return y

    def _draw_panel(self):
        px = MARGIN + self.board_px + MARGIN
        py = self.board_y
        pw = PANEL_W
        ph = self.panel_h
        bx = px + 16
        inner_w = pw - 32

        # Shadow + background
        sh = pygame.Surface((pw, ph), pygame.SRCALPHA)
        sh.fill(PANEL_SHADOW)
        self.screen.blit(sh, (px + 4, py + 6))
        ps = pygame.Surface((pw, ph), pygame.SRCALPHA)
        ps.fill(PANEL_BG)
        self.screen.blit(ps, (px, py))
        pygame.draw.rect(self.screen, PANEL_BORDER, (px, py, pw, ph), 1, border_radius=16)

        x, y = bx, py + 14

        # Title
        self.screen.blit(self.font_title.render("Caro AI Control Panel", True, TEXT_PRIMARY), (x, y))
        y += 30

        # Match status
        if not self.game_over:
            if self.game_mode == 'ai_vs_ai':
                st = f"Turn: AI ({'X' if self.current_player == PLAYER_X else 'O'})"
                sc = X_COLOR if self.current_player == PLAYER_X else O_COLOR
            elif self.current_player == PLAYER_X:
                st, sc = "Turn: Human (X)", X_COLOR
            else:
                st, sc = "Turn: AI (O)", O_COLOR
        else:
            if   self.winner == PLAYER_X: st, sc = "Result: Human wins", X_COLOR
            elif self.winner == PLAYER_O: st, sc = "Result: AI wins",    O_COLOR
            else:                         st, sc = "Result: Draw",        BTN_ACCENT
        self.screen.blit(self.font_section.render(st, True, sc), (x, y))
        y += 24

        self.screen.blit(
            self.font_small.render("Use the panel or shortcuts to compare search modes.", True, TEXT_MUTED),
            (x, y)
        )
        y += 20

        # ── Section helpers ────────────────────────────────────────────────────
        def divider(cy):
            pygame.draw.line(self.screen, PANEL_BORDER, (x, cy), (x + inner_w, cy), 1)
            return cy + 8

        def label(cy, txt):
            self.screen.blit(self.font_small.render(txt, True, TEXT_MUTED), (x, cy))
            return cy + 14

        def btn_pair(cy, b1, b2):
            b1.rect.topleft = (x, cy)
            b2.rect.topleft = (x + b1.rect.width + 8, cy)
            b1.draw(self.screen)
            b2.draw(self.screen)
            return cy + 34

        # ── Controls ──────────────────────────────────────────────────────────
        y = divider(y)

        y = label(y, "CONFIGURE AI FOR")
        self.btn_config_x.active = self.config_target == PLAYER_X
        self.btn_config_o.active = self.config_target == PLAYER_O
        y = btn_pair(y, self.btn_config_x, self.btn_config_o)

        y = label(y, "ALGORITHM")
        self.btn_minimax.active   = self.ai_algorithm[self.config_target] == 'minimax'
        self.btn_alphabeta.active = self.ai_algorithm[self.config_target] == 'alphabeta'
        y = btn_pair(y, self.btn_minimax, self.btn_alphabeta)

        y = label(y, "SEARCH PROFILE")
        self.btn_standard.active  = self.ai_profile[self.config_target] == 'standard'
        self.btn_optimized.active = self.ai_profile[self.config_target] == 'optimized'
        y = btn_pair(y, self.btn_standard, self.btn_optimized)

        y = label(y, "GAME MODE")
        self.btn_mode_hvai.active  = self.game_mode == 'human_vs_ai'
        self.btn_mode_aivai.active = self.game_mode == 'ai_vs_ai'
        y = btn_pair(y, self.btn_mode_hvai, self.btn_mode_aivai)

        y = label(y, "WHO STARTS")
        self.btn_human_first.active = self.starting_player == PLAYER_X
        self.btn_ai_first.active    = self.starting_player == PLAYER_O
        y = btn_pair(y, self.btn_human_first, self.btn_ai_first)

        y = label(y, "SEARCH DEPTH")
        for i, (d, btn) in enumerate(self.depth_buttons):
            btn.rect.topleft = (x + i * (btn.rect.width + 4), y)
            btn.active = d == self.search_depth[self.config_target]
            btn.draw(self.screen)
        y += 34

        y = label(y, "BOARD SIZE")
        for i, (sz, btn) in enumerate(self.board_size_buttons):
            btn.rect.topleft = (x + i * (btn.rect.width + 6), y)
            btn.active = sz == self.board_size
            btn.draw(self.screen)
        y += 34

        y = label(y, "MODE NOTES")
        y = self._draw_wrapped_lines(x + 2, y, PROFILE_NOTES[self.ai_profile[self.config_target]], TEXT_SECONDARY)
        y += 4

        y = divider(y)
        y = label(y, "AI STATISTICS")

        if self.ai_stats:
            rows = [
                ("Algorithm",  self.ai_stats['algorithm']),
                ("Profile",    self.ai_stats['profile']),
                ("Last Move",  f"({self.ai_stats['best_move'][0]}, {self.ai_stats['best_move'][1]})"),
                ("Eval Score", f"{self.ai_stats['best_score']:,}"),
                ("Nodes",      f"{self.ai_stats['nodes_explored']:,}"),
                ("Time",       f"{self.ai_stats['time_ms']:.0f} ms"),
                ("Depth",      f"{self.ai_stats['depth_reached']}/{self.ai_stats['depth_requested']}"),
            ]
            if self.ai_stats.get('pruned'):
                rows.append(("Pruned",  f"{self.ai_stats['pruned']:,}"))
            if self.ai_stats.get('tt_hits'):
                rows.append(("TT Hits", f"{self.ai_stats['tt_hits']:,}"))
            for lbl, val in rows:
                self.screen.blit(self.font_small.render(f"{lbl}:", True, TEXT_SECONDARY), (x + 2,  y))
                self.screen.blit(self.font_small.render(val,       True, TEXT_PRIMARY),   (x + 110, y))
                y += 16
        else:
            self.screen.blit(
                self.font_small.render("No AI move yet this match.", True, TEXT_MUTED), (x + 2, y)
            )

        # Undo / Restart pinned to panel bottom
        action_y = py + ph - 40
        self.btn_undo.rect.topleft    = (x, action_y)
        self.btn_restart.rect.topleft = (x + self.btn_undo.rect.width + 8, action_y)
        self.btn_undo.active = self.btn_restart.active = False
        self.btn_undo.draw(self.screen)
        self.btn_restart.draw(self.screen)

    def _draw_thinking_anim(self):
        if not self.ai_thinking:
            return
        self.think_anim += 0.05
        dots = "." * (int(self.think_anim) % 4)
        text = self.font_status.render(f"AI is analyzing{dots}", True, O_COLOR)
        rect = text.get_rect(center=(self.board_x + self.board_px // 2,
                                     self.win_h - STATUS_H // 2))
        self.screen.blit(text, rect)

    def _draw_status_bar(self):
        """Two-line status bar: game info on line 1, keyboard hints on line 2."""
        bar_y   = self.win_h - STATUS_H
        max_w   = self.win_w - 24

        pygame.draw.rect(self.screen, STATUS_BG, (0, bar_y, self.win_w, STATUS_H))
        pygame.draw.line(self.screen, PANEL_BORDER, (0, bar_y), (self.win_w, bar_y), 1)

        # Line 1 – game state summary
        if self.game_mode == 'ai_vs_ai':
            alg_x = ALGORITHM_LABELS[self.ai_algorithm[PLAYER_X]]
            alg_o = ALGORITHM_LABELS[self.ai_algorithm[PLAYER_O]]
            line1 = (f"Board {self.board_size}×{self.board_size}  |  "
                     f"AI-X: {alg_x} ({self.ai_profile[PLAYER_X]})  |  "
                     f"AI-O: {alg_o} ({self.ai_profile[PLAYER_O]})  |  "
                     f"Moves: {self.board.move_count}")
        else:
            ai_p  = PLAYER_O if self.starting_player == PLAYER_X else PLAYER_X
            alg   = ALGORITHM_LABELS[self.ai_algorithm[ai_p]]
            start = "Human" if self.starting_player == PLAYER_X else "AI"
            line1 = (f"Board {self.board_size}×{self.board_size}  |  Win: {WIN_COUNT}  |  "
                     f"AI: {alg} ({self.ai_profile[ai_p]})  |  "
                     f"Depth: {self.search_depth[ai_p]}  |  "
                     f"Start: {start}  |  Moves: {self.board.move_count}")

        # Line 2 – keyboard shortcuts (condensed)
        line2 = ("[1] Minimax  [2] Alpha-Beta  [3-8] Depth  "
                 "[S/O] Profile  [H/A] Start  [B] Board Size  "
                 "[U] Undo  [R] Restart  [Q] Quit")

        s1 = self.font_small.render(self._truncate(self.font_small, line1, max_w), True, STATUS_TEXT)
        s2 = self.font_small.render(self._truncate(self.font_small, line2, max_w), True, STATUS_MUTED)
        self.screen.blit(s1, (12, bar_y + 8))
        self.screen.blit(s2, (12, bar_y + 27))

    def draw_all(self):
        """Redraw the full frame in the correct visual order."""
        self._draw_bg()
        self._draw_board()
        self._draw_pieces()
        self._draw_hover()
        self._draw_panel()
        self._draw_thinking_anim()
        self._draw_status_bar()

    # ── Input handling ─────────────────────────────────────────────────────────

    def _update_button_hovers(self, pos):
        for btn in [self.btn_config_x, self.btn_config_o,
                    self.btn_minimax,  self.btn_alphabeta,
                    self.btn_standard, self.btn_optimized,
                    self.btn_mode_hvai, self.btn_mode_aivai,
                    self.btn_human_first, self.btn_ai_first,
                    self.btn_undo, self.btn_restart]:
            btn.check_hover(pos)
        for _, b in self.depth_buttons:
            b.check_hover(pos)
        for _, b in self.board_size_buttons:
            b.check_hover(pos)

    def _handle_button_clicks(self, pos):
        if   self.btn_config_x.check_click(pos):    self.config_target = PLAYER_X
        elif self.btn_config_o.check_click(pos):    self.config_target = PLAYER_O
        elif self.btn_minimax.check_click(pos):     self.ai_algorithm[self.config_target] = 'minimax'
        elif self.btn_alphabeta.check_click(pos):   self.ai_algorithm[self.config_target] = 'alphabeta'
        elif self.btn_standard.check_click(pos):    self.ai_profile[self.config_target]   = 'standard'
        elif self.btn_optimized.check_click(pos):   self.ai_profile[self.config_target]   = 'optimized'
        elif self.btn_mode_hvai.check_click(pos):   self.reset_game(game_mode='human_vs_ai')
        elif self.btn_mode_aivai.check_click(pos):  self.reset_game(game_mode='ai_vs_ai')
        elif self.btn_human_first.check_click(pos): self.reset_game(starting_player=PLAYER_X)
        elif self.btn_ai_first.check_click(pos):    self.reset_game(starting_player=PLAYER_O)
        elif self.btn_undo.check_click(pos):        self.undo_last_turn()
        elif self.btn_restart.check_click(pos):     self.reset_game()

        for d, btn in self.depth_buttons:
            if btn.check_click(pos):
                self.search_depth[self.config_target] = d

        for sz, btn in self.board_size_buttons:
            if btn.check_click(pos):
                self.change_board_size(sz)

    # ── AI search dispatch ────────────────────────────────────────────────────

    def _run_selected_search(self):
        is_o  = self.current_player == PLAYER_O
        alg   = self.ai_algorithm[self.current_player]
        prof  = self.ai_profile[self.current_player]
        depth = self.search_depth[self.current_player]
        if alg == 'minimax':
            return minimax_search(self.board, depth, is_ai_turn=is_o, profile=prof)
        return alphabeta_search(self.board, depth, is_ai_turn=is_o, profile=prof)

    def handle_player_move(self, row, col):
        if (self.game_over
                or self.game_mode == 'ai_vs_ai'
                or self.current_player != PLAYER_X
                or not self.board.is_valid_move(row, col)):
            return
        self.board.make_move(row, col, PLAYER_X)
        self.last_move = (row, col)
        self.last_move_time = time.time()
        self.move_log.append(('X', row, col))
        done, winner = check_game_over(self.board, row, col)
        if done:
            self.game_over = True
            self.winner    = winner
            if winner == PLAYER_X:
                self.winning_cells = get_winning_cells(self.board, row, col, PLAYER_X)
            return
        self.current_player = PLAYER_O

    def handle_ai_move(self):
        if self.game_over:
            return
        if self.game_mode == 'human_vs_ai' and self.current_player != PLAYER_O:
            return

        ai_player = self.current_player
        self.ai_thinking = True
        self.draw_all()
        pygame.display.flip()

        result = self._run_selected_search()
        self.ai_thinking = False
        if result is None:
            return

        self.ai_stats = result
        row, col = result['best_move']
        self.board.make_move(row, col, ai_player)
        self.last_move      = (row, col)
        self.last_move_time = time.time()
        self.move_log.append(('X' if ai_player == PLAYER_X else 'O', row, col))

        print(f"\n--- AI ({result['algorithm']} profile={result['profile']} "
              f"D={result['depth_requested']}) ---")
        print(f"  Move: ({row},{col})  Score: {result['best_score']}")
        print(f"  Nodes: {result['nodes_explored']:,}  Time: {result['time_ms']:.0f}ms")
        print(f"  Depth: {result['depth_reached']}/{result['depth_requested']}")
        if 'pruned' in result:
            print(f"  Pruned: {result['pruned']:,}  TT hits: {result.get('tt_hits', 0):,}")

        done, winner = check_game_over(self.board, row, col)
        if done:
            self.game_over = True
            self.winner    = winner
            if winner == ai_player:
                self.winning_cells = get_winning_cells(self.board, row, col, ai_player)
            return
        self.current_player = PLAYER_O if ai_player == PLAYER_X else PLAYER_X

    # ── Main loop ─────────────────────────────────────────────────────────────

    def run(self):
        """Run the main event loop until the user closes the window."""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.VIDEORESIZE:
                    # User dragged the window corner – rescale the board
                    self._on_resize(event.w, event.h)

                elif event.type == pygame.MOUSEMOTION:
                    self.hover_cell = self.get_cell_from_mouse(event.pos)
                    self._update_button_hovers(event.pos)

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self._handle_button_clicks(event.pos)
                    cell = self.get_cell_from_mouse(event.pos)
                    if cell is not None:
                        self.handle_player_move(cell[0], cell[1])

                elif event.type == pygame.KEYDOWN:
                    k = event.key
                    if   k == pygame.K_1: self.ai_algorithm[self.config_target] = 'minimax'
                    elif k == pygame.K_2: self.ai_algorithm[self.config_target] = 'alphabeta'
                    elif k in (pygame.K_3, pygame.K_4, pygame.K_5,
                               pygame.K_6, pygame.K_7, pygame.K_8):
                        # Fix: update dict entry, not the whole dict
                        self.search_depth[self.config_target] = k - pygame.K_3 + 1
                    elif k == pygame.K_s: self.ai_profile[self.config_target] = 'standard'
                    elif k == pygame.K_o: self.ai_profile[self.config_target] = 'optimized'
                    elif k == pygame.K_h: self.reset_game(starting_player=PLAYER_X)
                    elif k == pygame.K_a: self.reset_game(starting_player=PLAYER_O)
                    elif k == pygame.K_b:
                        # Cycle through valid board sizes
                        idx = VALID_SIZES.index(self.board_size)
                        self.change_board_size(VALID_SIZES[(idx + 1) % len(VALID_SIZES)])
                    elif k == pygame.K_u: self.undo_last_turn()
                    elif k == pygame.K_r: self.reset_game()
                    elif k == pygame.K_q: running = False

            # Also detect resize via screen.get_size() for pygame-2 compatibility
            sw, sh = self.screen.get_size()
            if sw != self.win_w or sh != self.win_h:
                self._on_resize(sw, sh)

            # AI turn
            is_ai = self.game_mode == 'ai_vs_ai' or self.current_player == PLAYER_O
            if is_ai and not self.game_over:
                if self.game_mode == 'ai_vs_ai':
                    if time.time() - self.last_move_time >= 0.5:
                        self.handle_ai_move()
                else:
                    self.handle_ai_move()

            self.draw_all()
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()


def run_gui(profile='standard', depth=4):
    """Create the GUI object and hand control to its event loop."""
    gui = CaroGUI(profile=profile, depth=depth)
    gui.run()


if __name__ == '__main__':
    run_gui()