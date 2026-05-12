# Caro AI - Trò chơi cờ Caro với trí tuệ nhân tạo

## Thông tin nhóm

| MSSV | Họ tên |
|------|--------|
| 24020232 | Nguyễn Chí Minh |
| 23020288 | Lê Quốc Mạnh |
| 23020279 | Nguyễn Tuấn Hưng |

## Mô tả

Chương trình chơi cờ Caro giữa người chơi và máy tính. AI sử dụng thuật toán **Minimax** và **Alpha-Beta Pruning** để lựa chọn nước đi.

- **Bàn cờ**: 9×9
- **Luật thắng**: 4 quân liên tiếp (ngang, dọc, chéo)
- **Không xét luật chặn hai đầu**
- **Người chơi**: X (đi trước) | **AI**: O

## Cài đặt

### Yêu cầu
- Python 3.8+
- Pygame

### Cài đặt dependencies

```bash
pip install -r requirements.txt
```

## Cách chạy

### 1. Chế độ GUI (Giao diện đồ họa)

```bash
cd source_code
python main.py
```

**Điều khiển:**
- **Click chuột**: Đặt quân
- **Phím 1**: Chọn thuật toán Minimax
- **Phím 2**: Chọn thuật toán Alpha-Beta
- **Phím 3/4/5/6**: Đặt độ sâu 1/2/3/4
- **Phím R**: Chơi lại
- **Phím Q**: Thoát

### 2. Chế độ Console

```bash
cd source_code
python main.py --console
```

Nhập nước đi theo format: `hàng,cột` (ví dụ: `4,4`)

### 3. Chế độ Benchmark (Phân tích thực nghiệm)

```bash
cd source_code
python main.py --benchmark
```

Chạy so sánh Minimax và Alpha-Beta trên 6 trạng thái test với các độ sâu 1, 2, 3. Kết quả lưu vào `benchmark_results.txt`.

## Cấu trúc thư mục

```
source_code/
├── main.py                 # Entry point
├── game/
│   ├── __init__.py
│   ├── board.py            # Biểu diễn bàn cờ
│   └── rules.py            # Luật chơi, kiểm tra thắng/thua
├── ai/
│   ├── __init__.py
│   ├── evaluate.py         # Hàm đánh giá trạng thái
│   ├── minimax.py          # Thuật toán Minimax
│   └── alphabeta.py        # Thuật toán Alpha-Beta
├── ui/
│   ├── __init__.py
│   └── gui.py              # Giao diện Pygame
├── benchmark/
│   ├── __init__.py
│   ├── test_states.py      # Các trạng thái test
│   └── runner.py           # Chạy benchmark
README.md
requirements.txt
```

## Thuật toán

### Minimax
- Tìm kiếm cây trò chơi với giới hạn độ sâu
- MAX (AI) tối đa hóa điểm, MIN (người) tối thiểu hóa
- Sử dụng hàm đánh giá heuristic khi đạt giới hạn độ sâu

### Alpha-Beta Pruning
- Cải tiến Minimax bằng cắt tỉa nhánh
- alpha: cận dưới (giá trị tốt nhất của MAX)
- beta: cận trên (giá trị tốt nhất của MIN)
- Cắt khi beta ≤ alpha → giảm đáng kể số trạng thái cần xét

### Hàm đánh giá
- Quét patterns theo 4 hướng (ngang, dọc, 2 đường chéo)
- Cho điểm: 4 liên tiếp (±100K), open-3 (±10K), half-3 (±1K), open-2 (±500), half-2 (±100)
- Bonus quân gần trung tâm

## Tài liệu tham khảo

- [gomokuAI-py](https://github.com/husus/gomokuAI-py) - Tham khảo cách tổ chức project, ý tưởng giao diện pygame
- [Caro_AI](https://github.com/MonHauVD/Caro_AI) - Tham khảo cách tổ chức module, ý tưởng benchmark
