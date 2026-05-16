"""Benchmark runner that compares Minimax and Alpha-Beta on shared test states."""

import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from ai.alphabeta import alphabeta_search
from ai.minimax import minimax_search
from benchmark.test_states import get_test_states
from game.board import Board, WIN_COUNT


def _output_paths(profile):
    """Return the text and CSV output paths for the selected profile."""
    base_dir = os.path.dirname(__file__)
    if profile == 'standard':
        txt_name = 'benchmark_results.txt'
        csv_name = 'benchmark_results.csv'
    else:
        txt_name = 'benchmark_results_optimized.txt'
        csv_name = 'benchmark_results_optimized.csv'

    return (
        os.path.abspath(os.path.join(base_dir, '..', txt_name)),
        os.path.abspath(os.path.join(base_dir, '..', csv_name)),
    )


def _run_algorithm(board, algorithm, depth, is_ai_turn, profile):
    """Execute one search algorithm on one board state at one depth."""
    if algorithm == 'minimax':
        return minimax_search(board, depth, is_ai_turn=is_ai_turn, profile=profile)
    return alphabeta_search(board, depth, is_ai_turn=is_ai_turn, profile=profile)


def _format_move(move):
    """Format a move tuple for logs and CSV output."""
    if move is None:
        return 'N/A'
    return f"({move[0]}, {move[1]})"


def run_benchmark(profile='standard', depths=None):
    """Run the full benchmark suite and write both text and CSV outputs."""
    if depths is None:
        depths = [1, 2, 3]

    states = get_test_states(profile=profile)
    txt_path, csv_path = _output_paths(profile)

    print(f"Running benchmark with profile={profile}, depths={depths}")
    print(f"Text results: {txt_path}")
    print(f"CSV results:  {csv_path}")

    rows = []

    with open(txt_path, 'w', encoding='utf-8') as txt_file:
        header = (
            "======================================================================\n"
            f"  CARO AI BENCHMARK | PROFILE: {profile.upper()}\n"
            f"  Board Size 9x9 | Win Condition: {WIN_COUNT} in-a-row | No double-open restriction\n"
            f"  Depths: {', '.join(str(depth) for depth in depths)}\n"
            "======================================================================\n"
        )
        txt_file.write(header)
        print(header, end="")

        for state in states:
            board_view = Board(len(state['grid']))
            board_view.load_state(state['grid'])

            txt_file.write(f"\n{'=' * 72}\n")
            txt_file.write(f"{state['name']} | official={state['official']}\n")
            txt_file.write(f"{state['description']}\n")
            txt_file.write(f"Expected: {state['expected']}\n")
            txt_file.write(f"{'-' * 72}\n")
            txt_file.write(board_view.to_text() + "\n")
            txt_file.write(f"{'-' * 72}\n")

            print(f"\n{state['name']} ({'official' if state['official'] else 'demo'})")
            print(state['description'])

            for depth in depths:
                # Use fresh board instances so each algorithm sees the same state.
                board_mm = Board(len(state['grid']))
                board_mm.load_state(state['grid'])
                mm_result = _run_algorithm(board_mm, 'minimax', depth, state['is_ai_turn'], profile)

                board_ab = Board(len(state['grid']))
                board_ab.load_state(state['grid'])
                ab_result = _run_algorithm(board_ab, 'alphabeta', depth, state['is_ai_turn'], profile)

                same_move = False
                reduction = 0.0
                if mm_result and ab_result:
                    same_move = mm_result['best_move'] == ab_result['best_move']
                    if mm_result['nodes_explored'] > 0:
                        reduction = (1 - (ab_result['nodes_explored'] / mm_result['nodes_explored'])) * 100

                result_pairs = [
                    ('minimax', mm_result, True, 0.0),
                    ('alphabeta', ab_result, same_move, reduction),
                ]

                text_line = (
                    f"Depth {depth}: "
                    f"MM move={_format_move(mm_result['best_move'])} score={mm_result['best_score']} "
                    f"nodes={mm_result['nodes_explored']} time={mm_result['time_ms']:.2f}ms | "
                    f"AB move={_format_move(ab_result['best_move'])} score={ab_result['best_score']} "
                    f"nodes={ab_result['nodes_explored']} time={ab_result['time_ms']:.2f}ms "
                    f"same_move={same_move} reduction={reduction:.2f}%"
                )
                txt_file.write(text_line + "\n")
                print(text_line)

                for algorithm, result, match_value, reduction_value in result_pairs:
                    rows.append(
                        {
                            'state_id': state['id'],
                            'state_name': state['name'],
                            'official': state['official'],
                            'description': state['description'],
                            'depth': depth,
                            'algorithm': result['algorithm'],
                            'profile': result['profile'],
                            'best_move': _format_move(result['best_move']),
                            'best_score': result['best_score'],
                            'nodes_explored': result['nodes_explored'],
                            'time_ms': result['time_ms'],
                            'depth_requested': result['depth_requested'],
                            'depth_reached': result['depth_reached'],
                            'pruned': result.get('pruned', 0),
                            'tt_hits': result.get('tt_hits', 0),
                            'same_move_as_minimax': match_value,
                            'node_reduction_pct': round(reduction_value, 2),
                        }
                    )

    with open(csv_path, 'w', encoding='utf-8', newline='') as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=[
                'state_id',
                'state_name',
                'official',
                'description',
                'depth',
                'algorithm',
                'profile',
                'best_move',
                'best_score',
                'nodes_explored',
                'time_ms',
                'depth_requested',
                'depth_reached',
                'pruned',
                'tt_hits',
                'same_move_as_minimax',
                'node_reduction_pct',
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    print("\nBenchmark completed successfully.")


if __name__ == '__main__':
    run_benchmark()
