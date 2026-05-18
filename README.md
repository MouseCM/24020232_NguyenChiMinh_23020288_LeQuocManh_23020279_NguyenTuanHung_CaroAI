# Caro AI

## Team Information

| Student ID | Full Name |
| --- | --- |
| 24020232 | Nguyen Chi Minh |
| 23020288 | Le Quoc Manh |
| 23020279 | Nguyen Tuan Hung |

Repository: [24020232_NguyenChiMinh_23020288_LeQuocManh_23020279_NguyenTuanHung_CaroAI](https://github.com/MouseCM/24020232_NguyenChiMinh_23020288_LeQuocManh_23020279_NguyenTuanHung_CaroAI.git)

## Project Overview

This project is a configurable Caro game featuring Human vs AI and AI vs AI gameplay. The board size is dynamically resizable ranging from 9x9 to 15x15.

- Player X: `X`
- Player O (or AI): `O`
- Empty cell: `.`
- Winning condition: 4 consecutive pieces horizontally, vertically, or diagonally
- Double-ended blocking rules are not enforced

The project includes two AI profiles:

- `standard`: the baseline version used for fair Minimax vs Alpha-Beta comparison
- `optimized`: the extended version used to demonstrate extra search optimizations

## Installation

Requirements:

- Python 3.8+
- `pygame`

```bash
pip install -r requirements.txt
```

## How To Run

Run the GUI:

```bash
cd source_code
python main.py
```

Run the console version:

```bash
cd source_code
python main.py --console
```

Run the official benchmark:

```bash
cd source_code
python main.py --benchmark
```

Run the benchmark with specific depths:

```bash
cd source_code
python main.py --benchmark --depths 1,2,3,4
```

Run the optimized profile:

```bash
cd source_code
python main.py --profile optimized
python main.py --benchmark --profile optimized --depths 1,2,3
```

## Command Line Arguments

- `--console`: run the console game
- `--benchmark`: run benchmark mode
- `--profile standard|optimized`: choose the AI profile
- `--depth N`: search depth for GUI or console mode
- `--depths a,b,c`: benchmark depth list

The default benchmark depths are `1,2,3` to keep the baseline Minimax runtime reasonable. You can still run depth `4` if you want a deeper experiment.

## GUI Controls

The modern UI features a comprehensive control panel and resizable layout to tweak your game dynamically.

Mouse controls:

- Left click on the board: place your piece
- Left click on buttons: 
  - Select AI to configure (`Player X` or `Player O`)
  - Switch algorithm (`Minimax` or `Alpha-Beta`)
  - Change search profile (`Standard` or `Optimized`)
  - Change game mode (`Human vs AI` or `AI vs AI`)
  - Switch starting side (`Human First` or `AI First`)
  - Set search depth (`1` to `6`)
  - Adjust board size (`9x9`, `11x11`, `13x13`, `15x15`)
  - Undo move or Restart match

Keyboard shortcuts:

- `1`: choose Minimax (for currently selected AI config target)
- `2`: choose Alpha-Beta (for currently selected AI config target)
- `3` to `8`: set search depth from 1 to 6
- `S`: switch to the standard profile
- `O`: switch to the optimized profile
- `H`: start a new game with Player X (Human) playing first
- `A`: start a new game with Player O (AI) playing first
- `B`: cycle through available board sizes (9, 11, 13, 15)
- `U`: undo the latest turn
- `R`: restart the current match
- `Q`: quit

The GUI supports dark mode out of the box and seamlessly adapts to window resizing. It natively exposes all configurations via the on-screen control panel.

## Folder Structure

```text
source_code/
├── main.py
├── benchmark_results.txt
├── benchmark_results.csv
├── ai/
│   ├── alphabeta.py
│   ├── heuristic.py
│   └── minimax.py
├── benchmark/
│   ├── runner.py
│   └── test_states.py
├── game/
│   ├── board.py
│   └── rules.py
└── ui/
    └── gui.py

docs/
└── report.md
```

## Algorithm Summary

### Standard Minimax

- Uses depth-limited adversarial search
- Treats AI (`O`) as MAX and human (`X`) as MIN
- Uses the same candidate move generator and heuristic as standard Alpha-Beta for fair comparison

### Standard Alpha-Beta

- Uses the same search tree and heuristic as standard Minimax
- Tracks `alpha` and `beta`
- Prunes branches when `beta <= alpha`

### Optimized Profile

The optimized profile is already implemented in the source code and can be selected in the console, benchmark mode, or GUI. It includes:

- move ordering
- beam pruning
- iterative deepening for Alpha-Beta
- a transposition table for optimized Alpha-Beta

### Heuristic

The current heuristic uses sliding windows of length 4 on the game board (from 9x9 to 15x15):

- add score for windows containing only `O`
- subtract score for windows containing only `X`
- add a small center-control bonus
- clamp heuristic scores below `SCORE_WIN` so terminal wins remain distinct

## Benchmark Output

Generated files:

- `source_code/benchmark_results.txt`: quick human-readable summary
- `source_code/benchmark_results.csv`: table output for reports
- `source_code/benchmark_results_optimized.txt` and `.csv`: extra outputs for the optimized profile

Current standard-profile results show:

- At depth 1 and 2, Alpha-Beta often chooses the same move with nearly the same node count as Minimax.
- At depth 3, Alpha-Beta still matches Minimax on all 6 official benchmark states.
- The average node reduction of Alpha-Beta at depth 3 is `89.12%`.

Detailed analysis is available in [docs/report.md](docs/report.md).

## Code Readability Notes

The Python source files now include clearer docstrings and comments so another reader can understand:

- what each function is responsible for
- how board state flows through the project
- how Minimax and Alpha-Beta differ
- which optimizations are baseline-safe and which are only part of the `optimized` profile

## References

- [gomokuAI-py](https://github.com/husus/gomokuAI-py): reference for general project organization and `pygame` interface ideas
- [Caro_AI](https://github.com/MonHauVD/Caro_AI): reference for module separation, benchmarking, and extension ideas

The report explains more clearly which parts were only used as references and which parts were implemented directly by the team.
