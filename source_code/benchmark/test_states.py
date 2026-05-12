"""
Test States module - Các trạng thái bàn cờ kiểm thử cho benchmark (Level 3).

Chuẩn bị 6 trạng thái bàn cờ khác nhau để so sánh Minimax và Alpha-Beta:
  1. Đầu ván (early game) - ít quân trên bàn
  2. Giữa ván (mid game) - cân bằng, nhiều lựa chọn
  3. AI sắp thắng (AI winning threat) - AI có 3 quân liên tiếp
  4. Người chơi sắp thắng (must block) - AI cần chặn
  5. Cả hai tấn công (both attacking) - tình huống phức tạp
  6. Bàn cờ dày đặc (dense board) - nhiều quân, nhiều nhánh

Quy ước:
  0 = EMPTY (ô trống)
  1 = PLAYER_X (người chơi)
  2 = PLAYER_O (AI/máy)

Bàn cờ 9x9, AI luôn đi tiếp (is_ai_turn=True).
"""

from game.board import EMPTY, PLAYER_X, PLAYER_O

# Viết tắt cho dễ đọc
_ = EMPTY
X = PLAYER_X
O = PLAYER_O


def get_test_states():
    """
    Trả về danh sách các trạng thái test.
    
    Returns:
        List of dict, mỗi dict chứa:
          - 'name': tên trạng thái
          - 'description': mô tả chi tiết
          - 'grid': mảng 2D trạng thái bàn cờ
          - 'is_ai_turn': True nếu lượt AI
          - 'expected': mô tả nước đi mong đợi
    """
    states = []

    # ============================================================
    # Trạng thái 1: Đầu ván (Early Game)
    # Chỉ có 2 quân trên bàn cờ - X đánh giữa, O đánh cạnh
    # AI cần chọn vị trí chiến lược
    # ============================================================
    states.append({
        'name': 'Trạng thái 1: Đầu ván',
        'description': 'Ít quân trên bàn cờ (2 quân). AI cần chọn vị trí chiến lược gần trung tâm.',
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
        'expected': 'AI nên đánh gần trung tâm, tạo thế tấn công'
    })

    # ============================================================
    # Trạng thái 2: Giữa ván (Mid Game)
    # Khoảng 10 quân, cả hai bên đều có chuỗi ngắn
    # ============================================================
    states.append({
        'name': 'Trạng thái 2: Giữa ván',
        'description': 'Giữa ván (~10 quân). Cả hai bên có chuỗi ngắn, cần chiến thuật tốt.',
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
        'expected': 'AI cần phát triển chuỗi O hoặc chặn X'
    })

    # ============================================================
    # Trạng thái 3: AI sắp thắng (AI Winning Threat)
    # AI có 3 quân O liên tiếp theo hàng ngang, cần đánh thêm 1 để thắng
    # ============================================================
    states.append({
        'name': 'Trạng thái 3: AI sắp thắng',
        'description': 'AI có 3 quân O liên tiếp (hàng ngang). AI cần nhận ra và đánh nước thắng.',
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
        'expected': 'AI phải đánh (4,6) hoặc (4,2) để có 4 quân liên tiếp và thắng'
    })

    # ============================================================
    # Trạng thái 4: Người chơi sắp thắng - AI cần chặn
    # Người chơi X có 3 quân liên tiếp theo đường chéo
    # AI phải chặn ngay hoặc sẽ thua
    # ============================================================
    states.append({
        'name': 'Trạng thái 4: Cần chặn người chơi',
        'description': 'Người chơi X có 3 quân liên tiếp (chéo). AI phải chặn ngay hoặc thua.',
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
        'expected': 'AI phải chặn tại (5,5) hoặc (1,1) để ngăn X có 4 liên tiếp'
    })

    # ============================================================
    # Trạng thái 5: Cả hai bên tấn công (Both Attacking)
    # Cả X và O đều có chuỗi open-2, AI cần quyết định tấn công hay phòng thủ
    # ============================================================
    states.append({
        'name': 'Trạng thái 5: Cả hai tấn công',
        'description': 'Cả 2 bên có chuỗi open-2. AI phải cân nhắc tấn công hay phòng thủ.',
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
        'expected': 'AI cần đánh giá tấn công (nối O) hay phòng thủ (chặn X)'
    })

    # ============================================================
    # Trạng thái 6: Bàn cờ dày đặc (Dense Board)
    # Nhiều quân, nhiều nước đi hợp lệ → thuật toán phải xét nhiều nhánh
    # ============================================================
    states.append({
        'name': 'Trạng thái 6: Bàn cờ dày đặc',
        'description': 'Nhiều quân trên bàn (~18 quân). Thuật toán phải xét nhiều nhánh.',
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
        'expected': 'Tình huống phức tạp, AI phải phân tích sâu'
    })

    return states


def display_test_state(state, board_class):
    """
    Hiển thị trạng thái test ra console.
    
    Args:
        state: dict trạng thái test
        board_class: class Board
    """
    print(f"\n{'='*60}")
    print(f"  {state['name']}")
    print(f"  {state['description']}")
    print(f"  Mong đợi: {state['expected']}")
    print(f"{'='*60}")
    
    board = board_class(len(state['grid']))
    board.load_state(state['grid'])
    board.display()
    print()
