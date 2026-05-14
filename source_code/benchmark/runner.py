"""
Benchmark Runner module - Benchmarks AI algorithms across defined states.

Executes both Minimax and Alpha-Beta algorithms against the states defined
in test_states.py, records the metrics (nodes explored, execution time, etc.),
and generates a formatted comparison report.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.board import Board, WIN_COUNT
from ai.minimax import minimax_search
from ai.alphabeta import alphabeta_search
from benchmark.test_states import get_test_states, display_test_state


def run_benchmark():
    """
    Executes the benchmark and writes the results to benchmark_results.txt
    """
    states = get_test_states()
    output_file = os.path.join(os.path.dirname(__file__), '..', 'benchmark_results.txt')

    print(f"Starting Benchmark... Results will be saved to: {output_file}")

    with open(output_file, 'w', encoding='utf-8') as f:
        header = (
            "======================================================================\n"
            "  CARO AI BENCHMARK v2.0: MINIMAX vs ALPHA-BETA (Optimized)\n"
            f"  Board Size 9x9 | Win Condition: {WIN_COUNT} in-a-row | No double-open restriction\n"
            "  Optimizations: Transposition Table + Move Ordering + Iterative Deepening + Beam\n"
            "======================================================================\n"
        )
        f.write(header)
        print(header, end="")

        for state in states:
            f.write(f"\n{'='*60}\n")
            f.write(f"  {state['name']}\n")
            f.write(f"  {state['description']}\n")
            f.write(f"  Expected: {state['expected']}\n")
            f.write(f"{'='*60}\n")

            # Initialize a temporary board just for logging
            tmp_board = Board(len(state['grid']))
            tmp_board.load_state(state['grid'])
            f.write(tmp_board.__str__() + "\n\n")

            display_test_state(state, Board)

            max_depth = 4  # Standard benchmark depth limits

            for depth in range(1, max_depth + 1):
                msg_depth = f"  D={depth}..."
                print(msg_depth, end=" ", flush=True)
                f.write(msg_depth)

                # Initialize independent boards for fair comparison
                board_mm = Board(len(state['grid']))
                board_mm.load_state(state['grid'])
                
                board_ab = Board(len(state['grid']))
                board_ab.load_state(state['grid'])

                # Run Minimax
                mm_result = minimax_search(board_mm, depth, state['is_ai_turn'])
                if mm_result:
                    mm_info = f" MM: {mm_result['nodes_explored']:7}n ({mm_result['time_ms']:.0f}ms)"
                else:
                    mm_info = " MM: Skipped"
                
                print(mm_info, end=" ", flush=True)
                f.write(mm_info)

                # Run Alpha-Beta
                ab_result = alphabeta_search(board_ab, depth, state['is_ai_turn'])
                if ab_result:
                    ab_info = f" AB: {ab_result['nodes_explored']:7}n ({ab_result['time_ms']:.0f}ms)"
                else:
                    ab_info = " AB: Skipped"

                print(ab_info, end=" ", flush=True)
                f.write(ab_info)

                # Evaluate Performance
                if mm_result and ab_result:
                    reduction = 0
                    if mm_result['nodes_explored'] > 0:
                        reduction = (1 - ab_result['nodes_explored'] / mm_result['nodes_explored']) * 100
                    
                    same_move = mm_result['best_move'] == ab_result['best_move']
                    match_str = "✓" if same_move else "✗"
                    
                    perf_info = f" \u2193{reduction:.1f}% {match_str}"
                    print(perf_info)
                    f.write(perf_info + "\n")
                else:
                    print()
                    f.write("\n")

        footer = (
            "\n======================================================================\n"
            "  Legend:\n"
            "  n   : Nodes Explored (Number of board states analyzed)\n"
            "  ms  : Execution time in milliseconds\n"
            "  ↓%  : Node reduction percentage (Efficiency of Alpha-Beta pruning)\n"
            "  ✓/✗: Indicates if Alpha-Beta chose the same move as Minimax.\n"
            "       (✗ is acceptable if multiple moves share the same maximum score)\n"
            "======================================================================\n"
        )
        f.write(footer)
        print(footer)

    print("Benchmark completed successfully.")


if __name__ == '__main__':
    run_benchmark()
