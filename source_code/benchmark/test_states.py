"""Prepared board states used to benchmark the search algorithms consistently."""

from game.board import EMPTY, PLAYER_O, PLAYER_X

_ = EMPTY
X = PLAYER_X
O = PLAYER_O


def get_test_states(profile='standard'):
    """Return the official benchmark set plus optional demo states."""
    states = [
        {
            'id': 'opening',
            'name': 'State 1: Opening',
            'description': 'Early game with only two stones on the board.',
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
            'expected': 'AI should choose a central developing move.',
            'official': True,
        },
        {
            'id': 'midgame',
            'name': 'State 2: Mid Game',
            'description': 'Balanced middle-game position without an immediate win.',
            'grid': [
                [_, _, _, _, _, _, _, _, _],
                [_, _, _, _, _, _, _, _, _],
                [_, _, _, X, _, _, _, _, _],
                [_, _, X, O, O, _, _, _, _],
                [_, _, _, O, X, X, _, _, _],
                [_, _, _, X, _, O, _, _, _],
                [_, _, _, _, X, _, O, _, _],
                [_, _, _, _, _, _, _, _, _],
                [_, _, _, _, _, _, _, _, _],
            ],
            'is_ai_turn': True,
            'expected': 'AI should balance offense and defense.',
            'official': True,
        },
        {
            'id': 'ai_win_now',
            'name': 'State 3: AI Winning Threat',
            'description': 'AI has a direct winning move available.',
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
            'expected': 'AI must finish the 4-in-a-row immediately.',
            'official': True,
        },
        {
            'id': 'must_block',
            'name': 'State 4: Must Block',
            'description': 'Human player threatens an immediate diagonal win.',
            'grid': [
                [_, _, _, _, _, _, _, _, _],
                [_, O, _, _, _, _, _, _, _],
                [_, _, X, _, _, _, _, _, _],
                [_, _, _, X, _, O, _, _, _],
                [_, _, _, _, X, _, _, _, _],
                [_, _, _, O, _, _, _, _, _],
                [_, _, _, _, _, O, _, _, _],
                [_, _, _, _, _, _, _, _, _],
                [_, _, _, _, _, _, _, _, _],
            ],
            'is_ai_turn': True,
            'expected': 'AI must block at (5,5) to stop the diagonal threat.',
            'official': True,
        },
        {
            'id': 'both_attack',
            'name': 'State 5: Both Attacking',
            'description': 'Both players have developing threats and no immediate win.',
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
            'expected': 'AI should weigh attack versus defense.',
            'official': True,
        },
        {
            'id': 'dense_search',
            'name': 'State 6: Dense Search',
            'description': 'Crowded board with many legal continuations but no forced win in one move.',
            'grid': [
                [_, _, _, _, _, _, _, _, _],
                [_, _, _, _, O, X, O, X, _],
                [_, X, O, _, X, _, _, X, _],
                [_, O, X, _, _, O, _, _, _],
                [_, _, _, _, O, _, X, O, _],
                [_, _, _, _, _, X, _, _, _],
                [_, _, _, O, _, _, _, _, _],
                [_, _, _, _, _, X, _, O, _],
                [_, _, _, _, _, _, _, _, _],
            ],
            'is_ai_turn': True,
            'expected': 'Both algorithms should search several tactical branches.',
            'official': True,
        },
    ]

    if profile == 'optimized':
        states.append(
            {
                'id': 'optimized_demo',
                'name': 'State 7: Optimized Demo',
                'description': 'A wider tactical position used to showcase the optimized profile.',
                'grid': [
                    [_, _, _, _, _, _, _, _, _],
                    [_, _, _, _, X, _, _, _, _],
                    [_, _, O, X, O, _, _, _, _],
                    [_, _, X, O, X, O, _, _, _],
                    [_, _, O, X, O, X, _, _, _],
                    [_, _, _, O, X, _, _, _, _],
                    [_, _, _, _, _, _, _, _, _],
                    [_, _, _, _, _, _, _, _, _],
                    [_, _, _, _, _, _, _, _, _],
                ],
                'is_ai_turn': True,
                'expected': 'Optimized search should reduce node count noticeably at higher depths.',
                'official': False,
            }
        )

    return states
