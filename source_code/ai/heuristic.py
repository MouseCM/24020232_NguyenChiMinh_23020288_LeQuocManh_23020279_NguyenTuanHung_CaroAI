"""
Heuristic module - Evaluates board states using the Sliding Window Algorithm.

Algorithm Details:
Instead of contiguous scanning, the AI evaluates all possible 4-cell "windows"
(since 4-in-a-row is the win condition). 
By analyzing the composition of X's and O's within each window, the AI naturally
detects hidden threats, holes (e.g., X . X X), and intersecting combinations (cross-threats).

Threat Weights:
- 4 X: Win
- 3 X + 1 Empty: Immediate threat (one move to win)
- 2 X + 2 Empty: Potential threat
- 1 X + 3 Empty: Incipient development
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.board import EMPTY, PLAYER_X, PLAYER_O, WIN_COUNT

# Core scoring values
SCORE_WIN = 10000000
SCORE_3_IN_A_ROW = 10000
SCORE_2_IN_A_ROW = 100
SCORE_1_IN_A_ROW = 1

# Pre-compute all sliding windows of size 4 for a 9x9 board
WINDOWS = []
CELL_WINDOWS = {}  # Map: (r, c) -> list of windows containing this cell

for r in range(9):
    for c in range(9):
        CELL_WINDOWS[(r, c)] = []

# Horizontal windows
for r in range(9):
    for c in range(6):
        w = ((r, c), (r, c+1), (r, c+2), (r, c+3))
        WINDOWS.append(w)
        for cell in w: CELL_WINDOWS[cell].append(w)

# Vertical windows
for c in range(9):
    for r in range(6):
        w = ((r, c), (r+1, c), (r+2, c), (r+3, c))
        WINDOWS.append(w)
        for cell in w: CELL_WINDOWS[cell].append(w)

# Main and Anti-Diagonal windows
for r in range(6):
    for c in range(6):
        w1 = ((r, c), (r+1, c+1), (r+2, c+2), (r+3, c+3))
        WINDOWS.append(w1)
        for cell in w1: CELL_WINDOWS[cell].append(w1)
        
        w2 = ((r, c+3), (r+1, c+2), (r+2, c+1), (r+3, c))
        WINDOWS.append(w2)
        for cell in w2: CELL_WINDOWS[cell].append(w2)


def heuristic(board):
    """
    Static evaluation of the board state.
    Scans through 180 sliding windows.

    Positive Score = AI (Player O) advantage.
    Negative Score = Human (Player X) advantage.
    """
    score = 0
    g = board.grid
    
    for w in WINDOWS:
        x_count = 0
        o_count = 0
        
        # Unrolled loop for maximum speed
        v0 = g[w[0][0]][w[0][1]]
        if v0 == PLAYER_X: x_count += 1
        elif v0 == PLAYER_O: o_count += 1
        
        v1 = g[w[1][0]][w[1][1]]
        if v1 == PLAYER_X: x_count += 1
        elif v1 == PLAYER_O: o_count += 1
        
        v2 = g[w[2][0]][w[2][1]]
        if v2 == PLAYER_X: x_count += 1
        elif v2 == PLAYER_O: o_count += 1
        
        v3 = g[w[3][0]][w[3][1]]
        if v3 == PLAYER_X: x_count += 1
        elif v3 == PLAYER_O: o_count += 1

        # Evaluate window if it only contains pieces from one player
        if x_count > 0 and o_count == 0:
            if x_count == 4: score -= SCORE_WIN
            elif x_count == 3: score -= SCORE_3_IN_A_ROW
            elif x_count == 2: score -= SCORE_2_IN_A_ROW
            elif x_count == 1: score -= SCORE_1_IN_A_ROW
        elif o_count > 0 and x_count == 0:
            if o_count == 4: score += SCORE_WIN
            elif o_count == 3: score += SCORE_3_IN_A_ROW
            elif o_count == 2: score += SCORE_2_IN_A_ROW
            elif o_count == 1: score += SCORE_1_IN_A_ROW

    # Minor bonus for controlling the center of the board
    center = 4
    for r in range(9):
        for c in range(9):
            v = g[r][c]
            if v != EMPTY:
                dist = abs(r - center) + abs(c - center)
                bonus = max(0, 9 - dist)
                if v == PLAYER_O: score += bonus
                elif v == PLAYER_X: score -= bonus
                
    return score


def quick_evaluate_move(board, row, col, player):
    """
    Rapidly evaluates the priority of a candidate move for Move Ordering.
    Only processes the specific windows intersecting (row, col) -> O(16) performance.
    
    Measures both Offensive Power (creating own threats) and 
    Defensive Power (blocking opponent threats) seamlessly.
    """
    g = board.grid
    
    # 1. Calculate window scores BEFORE placing the piece
    score_before = 0
    for w in CELL_WINDOWS[(row, col)]:
        xc = 0; oc = 0
        for r, c in w:
            v = g[r][c]
            if v == PLAYER_X: xc += 1
            elif v == PLAYER_O: oc += 1
            
        if xc > 0 and oc == 0:
            if xc == 3: score_before -= SCORE_3_IN_A_ROW
            elif xc == 2: score_before -= SCORE_2_IN_A_ROW
            elif xc == 1: score_before -= SCORE_1_IN_A_ROW
        elif oc > 0 and xc == 0:
            if oc == 3: score_before += SCORE_3_IN_A_ROW
            elif oc == 2: score_before += SCORE_2_IN_A_ROW
            elif oc == 1: score_before += SCORE_1_IN_A_ROW
            
    # 2. Temporarily place the piece
    g[row][col] = player
    
    # 3. Calculate window scores AFTER placing the piece
    score_after = 0
    for w in CELL_WINDOWS[(row, col)]:
        xc = 0; oc = 0
        for r, c in w:
            v = g[r][c]
            if v == PLAYER_X: xc += 1
            elif v == PLAYER_O: oc += 1
            
        if xc > 0 and oc == 0:
            if xc == 4: score_after -= SCORE_WIN
            elif xc == 3: score_after -= SCORE_3_IN_A_ROW
            elif xc == 2: score_after -= SCORE_2_IN_A_ROW
            elif xc == 1: score_after -= SCORE_1_IN_A_ROW
        elif oc > 0 and xc == 0:
            if oc == 4: score_after += SCORE_WIN
            elif oc == 3: score_after += SCORE_3_IN_A_ROW
            elif oc == 2: score_after += SCORE_2_IN_A_ROW
            elif oc == 1: score_after += SCORE_1_IN_A_ROW
            
    # Undo piece placement
    g[row][col] = EMPTY
    
    # Impact = Absolute change in the score
    # If AI (PLAYER_O), we want the score to increase. If Human (PLAYER_X), decrease.
    impact = score_after - score_before if player == PLAYER_O else score_before - score_after
    
    # Add distance-to-center bonus to resolve tiebreaks
    center = 4
    dist = abs(row - center) + abs(col - center)
    impact += max(0, 9 - dist)
    
    return impact
