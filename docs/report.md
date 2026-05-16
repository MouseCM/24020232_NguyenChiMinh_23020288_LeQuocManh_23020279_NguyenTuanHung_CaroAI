# Báo cáo Caro AI

**Nhóm**

- 24020232 - Nguyễn Chí Minh
- 23020288 - Lê Quốc Mạnh
- 23020279 - Nguyễn Tuấn Hùng

**Repository**

- [24020232_NguyenChiMinh_23020288_LeQuocManh_23020279_NguyenTuanHung_CaroAI](https://github.com/MouseCM/24020232_NguyenChiMinh_23020288_LeQuocManh_23020279_NguyenTuanHung_CaroAI.git)

## 1. Mô tả bài toán Caro

Đề tài yêu cầu xây dựng chương trình chơi cờ Caro giữa người và máy. Bàn cờ có kích thước 9x9, người chơi dùng quân `X`, máy dùng quân `O`, và máy phải chọn nước đi bằng các thuật toán tìm kiếm đối kháng.

## 2. Luật chơi và điều kiện thắng

- Hai bên đánh luân phiên vào ô trống.
- Máy thắng nếu có 4 quân `O` liên tiếp theo hàng, cột, hoặc đường chéo.
- Người chơi thắng nếu có 4 quân `X` liên tiếp theo hàng, cột, hoặc đường chéo.
- Không xét luật chặn hai đầu.
- Bàn cờ đầy mà không có bên nào thắng thì hòa.

## 3. Cách biểu diễn trạng thái bàn cờ

- Bàn cờ được lưu bằng ma trận hai chiều `grid[size][size]`.
- Giá trị ô:
  - `0`: trống
  - `1`: `X`
  - `2`: `O`
- Lớp `Board` còn lưu thêm:
  - `move_history`: lịch sử nước đi
  - `move_count`: số quân đã được đánh
  - tập các ô lân cận để sinh nước đi ứng viên nhanh hơn
  - `zhash`: Zobrist hash phục vụ profile `optimized`

## 4. Cách sinh nước đi hợp lệ

- Một nước đi hợp lệ là ô còn trống và nằm trong phạm vi bàn cờ.
- Hàm `get_smart_moves()` chỉ sinh các ô trống gần những quân đã đánh để giảm nhánh tìm kiếm.
- Ở profile `standard`, Minimax và Alpha-Beta dùng cùng một tập nước đi ứng viên để bảo đảm so sánh công bằng.
- Ở profile `optimized`, tập ứng viên này tiếp tục được sắp xếp theo đánh giá nhanh và có thể bị cắt beam.

## 5. Cách kiểm tra trạng thái kết thúc

- Sau mỗi nước đi, chương trình kiểm tra 4 hướng:
  - ngang
  - dọc
  - chéo chính
  - chéo phụ
- Số quân liên tiếp được đếm ở cả hai phía của nước vừa đánh.
- Nếu tổng số quân liên tiếp lớn hơn hoặc bằng 4 thì ván đấu kết thúc.
- Nếu không có người thắng và bàn cờ đầy thì kết quả là hòa.

## 6. Thuật toán Minimax đã cài đặt

Phiên bản `standard`:

- tìm kiếm có giới hạn độ sâu
- nếu là lượt máy thì chọn giá trị lớn nhất
- nếu là lượt người thì chọn giá trị nhỏ nhất
- nếu gặp trạng thái kết thúc thì trả về điểm thắng/thua tương ứng
- nếu đạt giới hạn độ sâu thì dùng heuristic

Phiên bản `optimized`:

- giữ nguyên luật chơi và cách đánh giá cơ bản
- thêm move ordering
- thêm beam pruning để giảm số nhánh mở rộng

## 7. Thuật toán Alpha-Beta đã cài đặt

Phiên bản `standard`:

- dùng cùng cây tìm kiếm và cùng heuristic với Minimax `standard`
- duy trì hai biến `alpha` và `beta`
- cắt nhánh khi `beta <= alpha`

Phiên bản `optimized`:

- iterative deepening
- move ordering
- beam pruning
- exact transposition table

Profile `optimized` được giữ như một phần mở rộng để trình diễn khả năng tối ưu, còn benchmark chính thức vẫn dùng profile `standard`.

## 8. Hàm đánh giá trạng thái

Heuristic hiện tại dùng sliding window kích thước 4 trên bàn cờ 9x9:

- quét tất cả các cửa sổ 4 ô theo hàng, cột và 2 đường chéo
- nếu cửa sổ chỉ có `O` thì cộng điểm
- nếu cửa sổ chỉ có `X` thì trừ điểm
- cộng thêm một bonus nhỏ cho các quân gần trung tâm
- kết quả được kẹp nhỏ hơn `SCORE_WIN` để không bị nhầm với trạng thái thắng/thua thực sự

Ưu điểm:

- đơn giản, dễ giải thích
- phù hợp trực tiếp với điều kiện thắng 4 quân
- dùng chung cho cả Minimax và Alpha-Beta

Hạn chế:

- chưa phân biệt sâu giữa thế mở và thế bị chặn
- chưa đánh giá mạnh các tình huống giao cắt nhiều hướng tấn công
- đang giả định bàn cờ 9x9

## 9. Thiết kế các trạng thái thử nghiệm

Bộ benchmark chính thức gồm 6 trạng thái:

1. `opening`: đầu ván
2. `midgame`: giữa ván cân bằng
3. `ai_win_now`: máy có thể thắng ngay
4. `must_block`: người chơi sắp thắng, máy buộc phải chặn
5. `both_attack`: cả hai bên đều có cơ hội tấn công
6. `dense_search`: nhiều nhánh hợp lệ, không có nước thắng ngay

Ngoài ra còn có thêm một trạng thái `optimized_demo` chỉ dùng cho profile `optimized`.

## 10. Giao diện và cải tiến khả năng sử dụng

Trong lần cập nhật này, giao diện `pygame` đã được chỉnh lại theo hướng dễ hiểu hơn cho người dùng:

- toàn bộ nhãn giao diện được chuyển sang tiếng Anh
- bổ sung nút chọn thuật toán `Minimax` và `Alpha-Beta`
- bổ sung nút chọn profile `Standard` và `Optimized`
- bổ sung lựa chọn bắt đầu với `Human First` hoặc `AI First`
- bổ sung nút `Undo` và `Restart`
- hiển thị rõ hơn thống kê AI, mô tả profile, và các phím tắt

Việc đưa profile `optimized` trực tiếp vào giao diện giúp người dùng so sánh phiên bản cơ bản và phiên bản tối ưu mà không cần đổi tham số dòng lệnh.

## 11. Bảng kết quả thực nghiệm

Benchmark chính thức được chạy bằng lệnh:

```bash
cd source_code
python main.py --benchmark
```

Độ sâu mặc định: `1,2,3`

Tóm tắt kết quả ở depth 3:

| State | Minimax move | Minimax nodes | Minimax time (ms) | Alpha-Beta move | Alpha-Beta nodes | Alpha-Beta time (ms) | Reduction |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| Opening | (5, 4) | 56,703 | 2718.35 | (5, 4) | 8,958 | 489.70 | 84.20% |
| Mid Game | (2, 5) | 203,857 | 10489.53 | (2, 5) | 26,134 | 1255.93 | 87.18% |
| AI Winning Threat | (4, 6) | 86,405 | 4057.16 | (4, 6) | 5,286 | 140.80 | 93.88% |
| Must Block | (5, 5) | 190,309 | 9269.25 | (5, 5) | 14,543 | 628.03 | 92.36% |
| Both Attacking | (4, 2) | 155,477 | 7510.16 | (4, 2) | 14,046 | 611.61 | 90.97% |
| Dense Search | (5, 3) | 213,546 | 11279.29 | (5, 3) | 29,564 | 1453.06 | 86.16% |

File dữ liệu đầy đủ:

- `source_code/benchmark_results.txt`
- `source_code/benchmark_results.csv`

## 12. Nhận xét về số trạng thái đã xét và thời gian chạy

- Ở depth 1 và 2, Alpha-Beta chưa cắt được nhiều trong bộ trạng thái chính thức nên số node gần giống Minimax.
- Ở depth 3, Alpha-Beta giảm trung bình `89.12%` số trạng thái cần xét.
- Việc giảm node kéo theo giảm thời gian rõ rệt. Ví dụ ở state `dense_search`, thời gian giảm từ `11279.29 ms` xuống `1453.06 ms`.

Trung bình mức giảm node theo độ sâu:

| Depth | Avg reduction |
| --- | ---: |
| 1 | 0.00% |
| 2 | 0.00% |
| 3 | 89.12% |

## 13. Nhận xét về ảnh hưởng của độ sâu tìm kiếm

- Tăng độ sâu giúp AI nhìn thấy nhiều tình huống chiến thuật hơn.
- Ở state `must_block`, depth 1 và 2 đều chọn đúng nước chặn, nhưng depth 3 cho điểm đánh giá ổn định hơn vì nhìn xa hơn sau nước chặn.
- Ở state `midgame` và `dense_search`, depth 3 đã tìm ra các nước dẫn đến ưu thế lớn cho AI, trong khi depth 2 vẫn có thể cho điểm âm hoặc gần 0.
- Đổi lại, chi phí tính toán tăng rất nhanh, đặc biệt với Minimax `standard`.

## 14. Ưu điểm và hạn chế của chương trình

Ưu điểm:

- Tách rõ các phần `game`, `ai`, `ui`, `benchmark`
- Có cả GUI và console
- Có đầy đủ hai thuật toán bắt buộc: Minimax và Alpha-Beta
- Có benchmark, log số node, thời gian, điểm và nước đi
- Có profile `standard` để so sánh công bằng và profile `optimized` để trình diễn mở rộng
- Mã nguồn hiện đã được bổ sung docstring và chú thích để người khác dễ đọc hơn

Hạn chế:

- Minimax `standard` ở depth 4 vẫn rất chậm
- Heuristic chưa mô hình hóa đầy đủ các thế mở/đóng phức tạp
- Benchmark `standard` mặc định để `1,2,3`; depth 4 vẫn được hỗ trợ nhưng chạy lâu
- Chưa có bộ kiểm thử tự động đầy đủ cho toàn bộ tương tác GUI

## 15. Phần tối ưu hóa đã áp dụng

Mục tiêu của lần chỉnh sửa này là ưu tiên tính đúng trước, sau đó mới tối ưu ở những phần an toàn:

- giữ nguyên logic chính của profile `standard` để tránh làm sai so sánh benchmark
- tận dụng sẵn profile `optimized` thay vì ép thay đổi thuật toán cơ sở
- cải thiện giao diện để người dùng có thể chọn trực tiếp phiên bản tiêu chuẩn hoặc tối ưu
- tăng khả năng đọc hiểu mã nguồn bằng docstring, chú thích, và mô tả rõ vai trò từng hàm

Cách làm này giúp dự án dễ bảo trì hơn mà không đánh đổi sự ổn định của kết quả hiện có.

## 16. Link repository Github của nhóm

- [https://github.com/MouseCM/24020232_NguyenChiMinh_23020288_LeQuocManh_23020279_NguyenTuanHung_CaroAI.git](https://github.com/MouseCM/24020232_NguyenChiMinh_23020288_LeQuocManh_23020279_NguyenTuanHung_CaroAI.git)

## 17. Tài liệu tham khảo và phần đã tham khảo

1. `gomokuAI-py`
   - tham khảo cách tổ chức project Python cho game Gomoku/Caro
   - tham khảo ý tưởng giao diện `pygame`
2. `Caro_AI`
   - tham khảo cách tách module `game`, `ui`, `ai`, `benchmark`
   - tham khảo ý tưởng benchmark và ghi log kết quả

Phần nhóm tự cài đặt:

- luật thắng 4 quân đúng theo đề bài
- cấu trúc `Board` và xử lý trạng thái ván đấu
- Minimax `standard`
- Alpha-Beta `standard`
- heuristic hiện tại trong repo
- benchmark states chính thức
- benchmark runner xuất `txt` và `csv`
- phần cải tiến giao diện và phần giải thích mã nguồn trong lần cập nhật này

## 18. Ghi chú nộp bài

- Nguồn báo cáo đã sẵn sàng trong file này để có thể xuất PDF ở bước nộp bài.
- Nếu cần PDF theo đúng tên quy định, có thể xuất trực tiếp từ Markdown này bằng công cụ bất kỳ có hỗ trợ Unicode tiếng Việt.
