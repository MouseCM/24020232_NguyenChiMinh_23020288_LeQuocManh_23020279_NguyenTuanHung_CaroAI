"""
Test States module - Collection of board configurations for performance benchmarking.

Provides 6 distinct board states to compare Minimax and Alpha-Beta algorithms:
  1. Early Game - Very few pieces on the board.
  2. Mid Game - Balanced state, numerous viable moves.
  3. AI Winning Threat - AI is one move away from winning.
  4. Must Block - Opponent is one move away from winning.
  5. Both Attacking - Complex state where both players have active threats.
  6. Dense Board - Heavily populated board forcing deep branch exploration.

Conventions:
  0 = EMPTY (Empty Cell)
  1 = PLAYER_X (Human)
  2 = PLAYER_O (AI)

Assumes a 9x9 board with it currently being the AI's turn (is_ai_turn=True).
"""

from game.board import EMPTY, PLAYER_X, PLAYER_O

# Abbreviations for readability
_ = EMPTY
X = PLAYER_X
O = PLAYER_O


def get_test_states():
    """
    Returns a list of test states.
    
    Returns:
        List of dicts, each containing:
          - 'name': State name
          - 'description': Detailed description of the scenario
          - 'grid': 2D array representing the board
          - 'is_ai_turn': True if it's the AI's turn
          - 'expected': Description of the expected AI behavior
    """
    states = []

    # ============================================================
    # State 1: Early Game
    # Only 2 pieces on the board. AI must choose a strong strategic position.
    # ============================================================
    states.append({
        'name': 'State 1: Early Game',
        'description': 'Very few pieces (2). AI must select a strategic position near the center.',
        'grid': [
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, X, _, _, _, _],
            [_, _, _, _, _, O, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
        ],
        'is_ai_turn': True,
        'expected': 'AI should place a piece near the center to establish presence.'
    })

    # ============================================================
    # State 2: Mid Game
    # Around 10 pieces. Both sides have short chains; tactical planning required.
    # ============================================================
    states.append({
        'name': 'State 2: Mid Game',
        'description': 'Mid game (~10 pieces). Both sides have chains, requires good tactics.',
        'grid': [
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, X, _, _, _, _, _],
            [_, _, X, O, O, _, _, _, _],
            [_, _, _, X, O, X, _, _, _],
            [_, _, _, _, X, O, _, _, _],
            [_, _, _, _, _, _, O, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
        ],
        'is_ai_turn': True,
        'expected': 'AI should either develop the O chain or block the X threat.'
    })

    # ============================================================
    # State 3: AI Winning Threat
    # AI has 3 consecutive O pieces. Needs to recognize and execute the winning move.
    # ============================================================
    states.append({
        'name': 'State 3: AI Winning Threat',
        'description': 'AI has 3 consecutive O pieces horizontally. Must strike for the win.',
        'grid': [
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, X, X, _, _, _, _],
            [_, _, _, O, O, O, _, _, _],
            [_, _, _, _, X, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
        ],
        'is_ai_turn': True,
        'expected': 'AI must play at (4,6) or (4,2) to complete 4-in-a-row and win.'
    })

    # ============================================================
    # State 4: Must Block Human Threat
    # Human X has 3 consecutive pieces diagonally. AI must block immediately.
    # ============================================================
    states.append({
        'name': 'State 4: Must Block',
        'description': 'Player X has an open 3-in-a-row diagonally. AI must block to survive.',
        'grid': [
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, X, _, _, _, _, _, _],
            [_, _, _, X, _, O, _, _, _],
            [_, _, _, _, X, _, _, _, _],
            [_, _, _, O, _, _, _, _, _],
            [_, _, _, _, _, O, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
        ],
        'is_ai_turn': True,
        'expected': 'AI must block at (5,5) or (1,1) to prevent X from winning.'
    })

    # ============================================================
    # State 5: Both Attacking
    # Both sides possess dangerous open-2 threats. AI must weigh offense vs defense.
    # ============================================================
    states.append({
        'name': 'State 5: Both Attacking',
        'description': 'Both sides have threats. AI must carefully balance offense and defense.',
        'grid': [
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, O, _, _, _, _],
            [_, _, _, O, X, _, _, _, _],
            [_, _, _, _, X, _, _, _, _],
            [_, _, X, _, _, O, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
        ],
        'is_ai_turn': True,
        'expected': 'AI needs to calculate whether its offensive sequence is faster than X\'s.'
    })

    # ============================================================
    # State 6: Dense Board
    # Many pieces on board. The AI will have to navigate a complex branching factor.
    # ============================================================
    states.append({
        'name': 'State 6: Dense Board',
        'description': 'Crowded board (~18 pieces). The algorithm must explore multiple deep branches.',
        'grid': [
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, X, O, _, _, _, _],
            [_, _, O, X, X, O, _, _, _],
            [_, _, X, O, X, O, X, _, _],
            [_, _, O, X, O, X, _, _, _],
            [_, _, _, O, X, O, _, _, _],
            [_, _, _, _, X, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
            [_, _, _, _, _, _, _, _, _],
        ],
        'is_ai_turn': True,
        'expected': 'Complex situation requiring deep analysis and heavy pruning.'
    })

    return states


def display_test_state(state, board_class):
    """
    Prints a formatted view of the test state to the console.
    
    Args:
        state: dict containing the state data
        board_class: Reference to the Board class
    """
    print(f"\n{'='*60}")
    print(f"  {state['name']}")
    print(f"  {state['description']}")
    print(f"  Expected: {state['expected']}")
    print(f"{'='*60}")
    
    board = board_class(len(state['grid']))
    board.load_state(state['grid'])
    board.display()
    print()
