"""
Benchmark Runner - So sánh Minimax và Alpha-Beta (Level 3).
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.board import Board
from ai.minimax import minimax_search
from ai.alphabeta import alphabeta_search
from benchmark.test_states import get_test_states, display_test_state


def run_single_test(state, depth):
    """Chạy cả 2 thuật toán trên 1 trạng thái, 1 độ sâu."""
    board_mm = Board(len(state['grid']))
    board_mm.load_state(state['grid'])

    board_ab = Board(len(state['grid']))
    board_ab.load_state(state['grid'])

    mm_result = minimax_search(board_mm, depth, is_ai_turn=state['is_ai_turn'])
    ab_result = alphabeta_search(board_ab, depth, is_ai_turn=state['is_ai_turn'])

    same_move = mm_result['best_move'] == ab_result['best_move']
    mm_nodes = mm_result['nodes_explored']
    ab_nodes = ab_result['nodes_explored']
    reduction = ((mm_nodes - ab_nodes) / mm_nodes * 100) if mm_nodes > 0 else 0

    return {
        'state_name': state['name'],
        'depth': depth,
        'minimax': mm_result,
        'alphabeta': ab_result,
        'same_move': same_move,
        'node_reduction_pct': round(reduction, 1),
    }


def format_table(results):
    """Tạo bảng kết quả."""
    lines = []
    w = 140
    lines.append("\n" + "=" * w)
    lines.append("  BẢNG KẾT QUẢ THỰC NGHIỆM")
    lines.append("=" * w)

    hdr = (f"{'Trạng thái':<32} | {'D':>1} | {'Thuật toán':<12} | "
           f"{'Nước đi':<10} | {'Điểm':>10} | {'Nodes':>10} | "
           f"{'ms':>8} | {'Cắt':>6}")
    lines.append(hdr)
    lines.append("-" * w)

    for r in results:
        mm = r['minimax']
        ab = r['alphabeta']
        lines.append(
            f"{r['state_name']:<32} | {r['depth']:>1} | {'Minimax':<12} | "
            f"{str(mm['best_move']):<10} | {mm['best_score']:>10} | "
            f"{mm['nodes_explored']:>10,} | {mm['time_ms']:>8.1f} | {'N/A':>6}"
        )
        lines.append(
            f"{'':<32} | {' ':>1} | {'Alpha-Beta':<12} | "
            f"{str(ab['best_move']):<10} | {ab['best_score']:>10} | "
            f"{ab['nodes_explored']:>10,} | {ab['time_ms']:>8.1f} | "
            f"{ab.get('pruned', 0):>6,}"
        )
        same = "✓ Cùng" if r['same_move'] else "✗ Khác"
        lines.append(
            f"{'':<32} | {' ':>1} | {'→ So sánh':<12} | "
            f"{same:<10} | {'':<10} | "
            f"{'↓' + str(r['node_reduction_pct']) + '%':>10} | "
            f"{'':>8} | {'':>6}"
        )
        lines.append("-" * w)

    return '\n'.join(lines)


def format_analysis(results):
    """Tạo phần phân tích."""
    lines = []
    lines.append("\n" + "=" * 70)
    lines.append("  PHÂN TÍCH KẾT QUẢ")
    lines.append("=" * 70)

    # 1
    same = sum(1 for r in results if r['same_move'])
    total = len(results)
    lines.append(f"\n1. Cùng nước đi: {same}/{total} ({same/total*100:.0f}%)")

    # 2
    reds = [r['node_reduction_pct'] for r in results]
    lines.append(f"\n2. Giảm nodes trung bình: {sum(reds)/len(reds):.1f}%"
                 f" (max {max(reds):.1f}%, min {min(reds):.1f}%)")

    # 3
    lines.append("\n3. Thời gian theo depth:")
    for d in sorted(set(r['depth'] for r in results)):
        dr = [r for r in results if r['depth'] == d]
        mm_avg = sum(r['minimax']['time_ms'] for r in dr) / len(dr)
        ab_avg = sum(r['alphabeta']['time_ms'] for r in dr) / len(dr)
        lines.append(f"   D={d}: Minimax {mm_avg:.1f}ms, Alpha-Beta {ab_avg:.1f}ms")

    # 4-7
    lines.append("\n4. Depth lớn → nước đi tốt hơn nhưng chậm hơn (hàm mũ)")
    lines.append("\n5. Hàm đánh giá:")
    lines.append("   + Phân biệt open/half-open, ưu tiên trung tâm")
    lines.append("   - Chưa xét double threat, killer heuristic")
    lines.append("\n6. AI tốt khi: thắng ngay (TT3), chặn (TT4)")
    lines.append("   AI yếu khi: đầu ván depth thấp")
    lines.append("\n7. Cải tiến: move ordering, iterative deepening, "
                 "transposition table")

    return '\n'.join(lines)


def run_benchmark():
    """Chạy toàn bộ benchmark."""
    print("\n" + "=" * 70)
    print("  CARO AI BENCHMARK: MINIMAX vs ALPHA-BETA")
    print("  Bàn cờ 9x9 | Thắng 4 quân | Không chặn hai đầu")
    print("=" * 70)

    states = get_test_states()
    depths = [1, 2, 3]
    all_results = []

    for state in states:
        display_test_state(state, Board)
        for depth in depths:
            print(f"  D={depth}...", end=" ", flush=True)
            r = run_single_test(state, depth)
            all_results.append(r)
            mm = r['minimax']
            ab = r['alphabeta']
            s = "✓" if r['same_move'] else "✗"
            print(f"MM:{mm['nodes_explored']:>6}n ({mm['time_ms']:.1f}ms) "
                  f"AB:{ab['nodes_explored']:>6}n ({ab['time_ms']:.1f}ms) "
                  f"↓{r['node_reduction_pct']}% {s}")

    table = format_table(all_results)
    print(table)

    analysis = format_analysis(all_results)
    print(analysis)

    # Save
    out = os.path.join(os.path.dirname(__file__), '..', 'benchmark_results.txt')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(f"CARO AI BENCHMARK - {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Bàn cờ 9x9, Thắng 4, Depths {depths}\n\n")
        for st in states:
            f.write(f"{st['name']}: {st['description']}\n")
        f.write(table + "\n" + analysis)

    print(f"\n✓ Lưu: {os.path.abspath(out)}")
    return all_results


if __name__ == '__main__':
    run_benchmark()
