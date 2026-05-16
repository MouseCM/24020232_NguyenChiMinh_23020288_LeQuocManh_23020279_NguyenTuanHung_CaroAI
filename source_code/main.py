"""
Application entry point for the Caro AI project.

The script exposes three workflows:
  - GUI play mode
  - console play mode
  - benchmark mode

It also lets the caller choose between the rubric-aligned `standard`
profile and the richer `optimized` profile.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ai.alphabeta import alphabeta_search
from ai.minimax import minimax_search

DEFAULT_DEPTH = 4
DEFAULT_PROFILE = 'standard'


def run_search(board, algorithm, depth, profile, is_ai_turn=True):
    """Dispatch a search request to the selected AI algorithm."""
    if algorithm == 'minimax':
        return minimax_search(board, depth, is_ai_turn=is_ai_turn, profile=profile)
    if algorithm == 'alphabeta':
        return alphabeta_search(board, depth, is_ai_turn=is_ai_turn, profile=profile)
    raise ValueError(f"Unsupported algorithm: {algorithm}")


def parse_depths(depths_text):
    """Convert a comma-separated depth string into a validated integer list."""
    if not depths_text:
        return [1, 2, 3]

    depths = []
    for token in depths_text.split(','):
        token = token.strip()
        if not token:
            continue

        value = int(token)
        if value < 1:
            raise ValueError("Depth values must be >= 1")
        depths.append(value)

    if not depths:
        raise ValueError("At least one benchmark depth is required")

    return depths


def build_parser():
    """Create the command-line parser shared by all entry modes."""
    parser = argparse.ArgumentParser(description="Play or benchmark the Caro AI project.")
    parser.add_argument('--console', action='store_true', help='Run the console game.')
    parser.add_argument('--benchmark', action='store_true', help='Run benchmark mode.')
    parser.add_argument(
        '--profile',
        choices=['standard', 'optimized'],
        default=DEFAULT_PROFILE,
        help='Search profile to use.',
    )
    parser.add_argument(
        '--depth',
        type=int,
        default=DEFAULT_DEPTH,
        help='Search depth for GUI or console mode.',
    )
    parser.add_argument(
        '--depths',
        default='1,2,3',
        help='Comma-separated benchmark depths, for example 1,2,3,4.',
    )
    return parser


def run_console(depth, profile):
    """Run the text-based game loop for users who prefer the terminal."""
    from game.board import Board, PLAYER_O, PLAYER_X
    from game.rules import check_game_over

    print("\n" + "=" * 60)
    print("  CARO AI - Console Mode")
    print("  9x9 Board | Win Condition: 4-in-a-row")
    print(f"  Default profile: {profile} | Default depth: {depth}")
    print("=" * 60)

    print("\nSelect AI Algorithm:")
    print("  1. Minimax")
    print("  2. Alpha-Beta")
    algo_choice = input("Choice (1/2, default 2): ").strip()
    algorithm = 'minimax' if algo_choice == '1' else 'alphabeta'

    profile_choice = input(f"Profile [standard/optimized] (default {profile}): ").strip().lower()
    if profile_choice in {'standard', 'optimized'}:
        profile = profile_choice

    depth_choice = input(f"Search Depth (default {depth}): ").strip()
    if depth_choice:
        try:
            depth = max(1, int(depth_choice))
        except ValueError:
            print("Invalid depth. Using default value.")

    algo_name = "Alpha-Beta" if algorithm == 'alphabeta' else "Minimax"
    print(f"\nAlgorithm: {algo_name} | Profile: {profile} | Depth: {depth}")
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
                print("\nPlayer wins.")
            elif winner == PLAYER_O:
                print("\nAI wins.")
            else:
                print("\nDraw.")
            break

        if current == PLAYER_X:
            move_input = input("\nYour move (row,col): ").strip()
            if move_input.lower() == 'q':
                print("Exiting game.")
                break

            try:
                row_text, col_text = move_input.split(',', 1)
                row, col = int(row_text), int(col_text)
                if not board.make_move(row, col, PLAYER_X):
                    print("Invalid move. Try again.")
                    continue
                current = PLAYER_O
            except ValueError:
                print("Invalid format. Enter row,col")
        else:
            # Keep console and GUI behavior aligned by using the same dispatcher.
            print(f"\nAI is thinking ({algo_name}, profile={profile}, depth={depth})...")
            result = run_search(board, algorithm, depth, profile, is_ai_turn=True)
            if result is None:
                print("No valid moves remain.")
                break

            row, col = result['best_move']
            board.make_move(row, col, PLAYER_O)
            print(f"  AI placed: ({row}, {col})")
            print(f"  Eval Score: {result['best_score']}")
            print(f"  Nodes Explored: {result['nodes_explored']:,}")
            print(f"  Time: {result['time_ms']:.0f}ms")
            print(f"  Depth Reached: {result['depth_reached']}/{result['depth_requested']}")
            if result.get('pruned'):
                print(f"  Branches Pruned: {result['pruned']:,}")
            if result.get('tt_hits'):
                print(f"  TT Cache Hits: {result['tt_hits']:,}")
            current = PLAYER_X


def main():
    """Parse CLI arguments and launch the requested application mode."""
    parser = build_parser()
    args = parser.parse_args()

    if args.depth < 1:
        parser.error("--depth must be >= 1")

    try:
        benchmark_depths = parse_depths(args.depths)
    except ValueError as exc:
        parser.error(str(exc))

    if args.benchmark:
        from benchmark.runner import run_benchmark

        run_benchmark(profile=args.profile, depths=benchmark_depths)
        return

    if args.console:
        run_console(args.depth, args.profile)
        return

    from ui.gui import run_gui

    run_gui(profile=args.profile, depth=args.depth)


if __name__ == '__main__':
    main()
