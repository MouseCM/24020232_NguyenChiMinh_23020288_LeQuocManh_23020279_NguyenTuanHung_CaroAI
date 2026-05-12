"""
Caro AI - Chương trình chơi cờ Caro giữa người và máy.

Sử dụng thuật toán Minimax và Alpha-Beta Pruning.
Bàn cờ 9x9, thắng 4 quân liên tiếp.

Cách sử dụng:
  python main.py              # Chế độ GUI (đồ họa)
  python main.py --benchmark  # Chạy benchmark phân tích
  python main.py --console    # Chế độ console (dòng lệnh)

Nhóm thực hiện:
  - 24020232 - Nguyễn Chí Minh
  - 23020288 - Lê Quốc Mạnh
  - 23020279 - Nguyễn Tuấn Hưng
"""

import sys
import os

# Thêm thư mục source_code vào path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_console():
    """Chế độ console - chơi qua dòng lệnh."""
    from game.board import Board, PLAYER_X, PLAYER_O, EMPTY
    from game.rules import check_game_over, get_winning_cells
    from ai.minimax import minimax_search
    from ai.alphabeta import alphabeta_search

    print("\n" + "=" * 50)
    print("  CARO AI - Chế độ Console")
    print("  Bàn cờ 9x9 | Thắng 4 quân liên tiếp")
    print("=" * 50)

    # Chọn thuật toán
    print("\nChọn thuật toán AI:")
    print("  1. Minimax")
    print("  2. Alpha-Beta Pruning")
    algo_choice = input("Lựa chọn (1/2): ").strip()
    use_alphabeta = algo_choice != '1'

    # Chọn độ sâu
    depth_str = input("Độ sâu tìm kiếm (1-4, mặc định 3): ").strip()
    try:
        depth = int(depth_str)
        depth = max(1, min(4, depth))
    except ValueError:
        depth = 3

    algo_name = "Alpha-Beta" if use_alphabeta else "Minimax"
    print(f"\nThuật toán: {algo_name} | Độ sâu: {depth}")
    print("Người chơi: X | AI: O")
    print("Nhập nước đi: hàng,cột (ví dụ: 4,4)")
    print("Nhập 'q' để thoát\n")

    board = Board(9)
    current = PLAYER_X

    while True:
        board.display()

        game_over, winner = check_game_over(board)
        if game_over:
            if winner == PLAYER_X:
                print("\n🎉 Người chơi thắng!")
            elif winner == PLAYER_O:
                print("\n🤖 AI thắng!")
            else:
                print("\n🤝 Hòa!")
            break

        if current == PLAYER_X:
            move_input = input("\nNước đi của bạn (hàng,cột): ").strip()
            if move_input.lower() == 'q':
                print("Thoát game.")
                break
            try:
                parts = move_input.split(',')
                r, c = int(parts[0]), int(parts[1])
                if not board.make_move(r, c, PLAYER_X):
                    print("Nước đi không hợp lệ!")
                    continue
                current = PLAYER_O
            except (ValueError, IndexError):
                print("Sai định dạng! Nhập: hàng,cột")
        else:
            print(f"\nAI đang suy nghĩ ({algo_name}, depth={depth})...")
            if use_alphabeta:
                result = alphabeta_search(board, depth)
            else:
                result = minimax_search(board, depth)

            row, col = result['best_move']
            board.make_move(row, col, PLAYER_O)

            print(f"  AI đánh: ({row}, {col})")
            print(f"  Điểm: {result['best_score']}")
            print(f"  Nodes: {result['nodes_explored']:,}")
            print(f"  Thời gian: {result['time_ms']:.1f}ms")
            if 'pruned' in result:
                print(f"  Cắt nhánh: {result['pruned']:,}")

            current = PLAYER_X


def main():
    """Hàm chính - xử lý command line arguments."""
    if '--benchmark' in sys.argv:
        from benchmark.runner import run_benchmark
        run_benchmark()
    elif '--console' in sys.argv:
        run_console()
    else:
        from ui.gui import run_gui
        run_gui()


if __name__ == '__main__':
    main()
