"""
Caro AI - Gomoku game between Human and AI (v2.0 Optimized).

Algorithms: Minimax and Alpha-Beta Pruning (Optimized with Transposition Tables,
Move Ordering, Iterative Deepening, and Beam Pruning).
Board Size 9x9, Win condition: 4 in-a-row.

Usage:
  python3 main.py              # Launch GUI (Graphical User Interface)
  python3 main.py --benchmark  # Run performance benchmarks
  python3 main.py --console    # Launch Console (CLI) mode

Authors:
  - 24020232 - Nguyen Chi Minh
  - 23020288 - Le Quoc Manh
  - 23020279 - Nguyen Tuan Hung
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_console():
    """Console mode - Play via the command line."""
    from game.board import Board, PLAYER_X, PLAYER_O, EMPTY
    from game.rules import check_game_over
    from ai.minimax import minimax_search
    from ai.alphabeta import alphabeta_search

    print("\n" + "=" * 55)
    print("  CARO AI v2.0 - Console Mode (Optimized)")
    print("  9x9 Board | Win Condition: 4-in-a-row")
    print("=" * 55)

    print("\nSelect AI Algorithm:")
    print("  1. Minimax")
    print("  2. Alpha-Beta Pruning (Recommended)")
    algo_choice = input("Choice (1/2): ").strip()
    use_alphabeta = algo_choice != '1'

    depth_str = input("Search Depth (1-6, default 4): ").strip()
    try:
        depth = int(depth_str)
        depth = max(1, min(6, depth))
    except ValueError:
        depth = 4

    algo_name = "Alpha-Beta" if use_alphabeta else "Minimax"
    print(f"\nAlgorithm: {algo_name} | Depth: {depth}")
    print("Player: X | AI: O")
    print("Input move format: row,col (Example: 4,4)")
    print("Enter 'q' to quit\n")

    board = Board(9)
    current = PLAYER_X

    while True:
        board.display()
        game_over, winner = check_game_over(board)
        if game_over:
            if winner == PLAYER_X:
                print("\n★ Player Wins!")
            elif winner == PLAYER_O:
                print("\n★ AI Wins!")
            else:
                print("\n★ Draw!")
            break

        if current == PLAYER_X:
            move_input = input("\nYour move (row,col): ").strip()
            if move_input.lower() == 'q':
                print("Exiting game.")
                break
            try:
                parts = move_input.split(',')
                r, c = int(parts[0]), int(parts[1])
                if not board.make_move(r, c, PLAYER_X):
                    print("Invalid move! Try again.")
                    continue
                current = PLAYER_O
            except (ValueError, IndexError):
                print("Invalid format! Enter: row,col")
        else:
            print(f"\nAI is thinking ({algo_name}, depth={depth})...")
            if use_alphabeta:
                result = alphabeta_search(board, depth)
            else:
                result = minimax_search(board, depth)

            row, col = result['best_move']
            board.make_move(row, col, PLAYER_O)

            print(f"  AI placed: ({row}, {col})")
            print(f"  Eval Score: {result['best_score']}")
            print(f"  Nodes Explored: {result['nodes_explored']:,}")
            print(f"  Time: {result['time_ms']:.0f}ms")
            if 'pruned' in result:
                print(f"  Branches Pruned: {result['pruned']:,}")
            if 'tt_hits' in result:
                print(f"  TT Cache Hits: {result['tt_hits']:,}")

            current = PLAYER_X


def main():
    """Main entry point."""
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
