# K89 · Kết quả thực nghiệm Rocky, 13/12/2026

**Đề xuất TV1 xem xét P12 `hybrid` làm phương pháp chính cho các workload đã đo.**
Không quy kết cho tất cả dữ liệu hoặc phần cứng. Không dùng P=1 thay Sequential.
Chưa có kết quả của TV2 để tính speedup tuần tự chính thức.

## Phạm vi và kiểm chứng

- i9-11900H, 8 lõi / 16 luồng, GCC 14.4.1, cùng host. Branch `feature/parallel-kmeans`,
  base `0a26571` **có thay đổi chưa commit**. SHA của binary và lệnh compile nằm trong
  manifest; phải dùng cả working tree từ laptop và patch Rocky để tái lập.
- `rocky89-a` (`244998383217`) 216/216, `rocky89-b` (`c5ed022a6f61`) 28/28,
  cả hai rc=0, không đồng thời. Tổng 174 cấu hình chính × 5 mẫu = 870 mẫu sau
  warmup; 70 cấu hình pilot × 2 mẫu riêng. Có 244 warmup, tổng cộng 1.254 lần chạy
  trong hai bộ này. Không tính thử nghiệm chọn thiết kế, test resume hay correctness.
- Đã đối chiếu stdout từng lần chạy, metadata thread thực tế và mã thoát. Báo cáo
  tính lại thống kê từ bản ghi đo. Mọi cấu hình chính dùng 1 warmup, 5 mẫu hợp lệ.
  Số liệu là **median compute** (ms), min, max, IQR và median total. Compute gồm
  trace và gán nhãn cuối; total có thêm đọc/kiểm tra dữ liệu. Không cộng các timer
  thành phần vì có phạm vi chồng lấn. Không phải thời gian chạy Python hoặc vẽ đồ thị.
- Correctness: 14 phương pháp, 756 so sánh oracle mỗi lượt đầy đủ, 45 tổ hợp
  biểu diễn dữ liệu cho local và hybrid, kiểm tra nhiều block, phần dư, Iris,
  fixture và đầu vào không hợp lệ. CTest 3/3 trên 7 cấu hình build. Pytest 42/42.
  ASan + kiểm tra leak và UBSan không báo lỗi trong bộ test. TSan cho `std_thread`
  qua 54 đối chiếu; TSan với OpenMP **SKIP** do báo race ngay trên probe reduction
  độc lập (rc=66). Timeout và kiểm tra mã nguồn không chứng minh tuyệt đối hết race.

## Thời gian tiêu biểu

| Dataset | Phương pháp | P | Updates | Compute | Min | Max | IQR | Total |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| km-small | hybrid | 4 | 2 | 0.911 | 0.871 | 1.730 | 0.025 | 1.534 |
| km-medium | hybrid | 4 | 2 | 13.271 | 12.817 | 19.383 | 0.279 | 21.125 |
| sift-100k | hybrid | 4 | 2 | 44.547 | 43.796 | 44.974 | 0.294 | 44.674 |
| km-large | hybrid | 16 | 2 | 90.584 | 90.055 | 91.536 | 0.720 | 182.250 |
| sift-5m | hybrid | 8 | 1 | 902.965 | 894.890 | 958.698 | 41.155 | 903.146 |
| sift-10m | hybrid | 8 | 1 | 1811.313 | 1757.515 | 1967.760 | 26.127 | 1811.553 |
| sift-5m | cache_aware | 8 | 1 | 2584.596 | 2552.980 | 3223.893 | 56.002 | 2584.762 |
| sift-10m | cache_aware | 8 | 1 | 5209.701 | 5195.048 | 5650.828 | 17.303 | 5209.959 |
| km-small | hybrid | 4 | 32 | 10.482 | 10.378 | 11.006 | 0.540 | 11.279 |

Các dòng 2 updates là fixed, K=8, native, synthetic D=32 hoặc SIFT D=128.
Dòng cuối là **hội tụ** trên synthetic 10K, tol=1e-4. Các dòng SIFT5M/10M chỉ
một update rồi gán lại toàn bộ nhãn, **không phải hội tụ**. Chỉ P09 và P12 được
đo chính thức ở hai kích thước này. SIFT10M u8 AoS mmap có cùng SSE đầu ra
`1197959810277.28`. P09/P12 = 2.876× theo median compute; thấp hơn
65.23% thời gian. P12 xử lý 5.521 triệu điểm/s
trong phạm vi phép đo này; RSS đỉnh ghi nhận 1.270 GiB.

## Vì sao chọn P12

1. P12 có median compute thấp nhất ở cả ba workload R1 khi so đủ 14 phương pháp
   với cùng P4. Điểm tổng hợp là trung bình nhân tỷ số so với phương pháp nhanh
   nhất của mỗi workload (thấp hơn tốt hơn): P12 1,000; P09 2,778; P06 2,781.
2. Ở synthetic 1M, P12 nhanh nhất trong năm phương pháp khảo sát đầy đủ theo số luồng;
   không suy rộng sweep P1–16 cho chín phương pháp chỉ chạy pilot P8. Với SIFT100K,
   P8 tốt hơn P16 trong R6. Mức dao động ở P16 cao; không suy ra nguyên nhân chỉ từ timing.
3. Các cặp bổ sung D=2/8/32/128 và K=4/8/16/32/64 gồm dữ liệu lệch và chồng lấn.
   P12 có thời gian thấp hơn P09 trong các cặp này. Nhiều biến đổi cùng lúc, không
   kết luận ảnh hưởng riêng của K hoặc D từ so sánh hình dạng.

| P12 · synthetic 1M | Compute ms | Speedup nội bộ | Hiệu suất nội bộ |
|---:|---:|---:|---:|
| 1 | 349.443 | 1.000× | 100.00% |
| 2 | 188.742 | 1.851× | 92.57% |
| 4 | 119.703 | 2.919× | 72.98% |
| 8 | 107.501 | 3.251× | 40.63% |
| 16 | 90.584 | 3.858× | 24.11% |

## Ablation và lưu trữ

- SIFT100K P8 R5: native 33,714 ms; bỏ pragma SIMD nhưng giữ auto-vectorization
  73,275 ms. Đây là ablation riêng của pragma, không phải chứng minh mọi lợi ích
  đều do SIMD. Không tách riêng từng lần cấp phát hay từng barrier bằng counters.
- AVX-512 không luôn thắng: SIFT100K 52,832 ms; synthetic 100K 9,409 ms.
  Release mặc định Rocky và AVX2 có cùng SHA binary; `-march` mặc định là x86-64-v3.
  Không xem chênh lệch giữa hai tên build này là tác dụng của AVX2. Lượt bổ sung
  dùng `-march=x86-64` riêng (SIFT100K 38,533 ms so với native 31,065 ms cùng lượt).
- R4 SIFT10K: u8 AoS `memory` nhanh nhất về compute (4,175 ms), u8 AoS `mmap`
  nhanh nhất về total (4,280 ms). Đây không phải kiểm tra cold cache, cũng không
  chứng minh hiệu năng mọi dtype ở 10M. Ưu tiên mmap u8 AoS cho dữ liệu SIFT lớn.
- Ràng buộc: 20 GiB/service, swap max 0; không thấy tăng bộ đếm swap-in/out giữa
  hai snapshot của mỗi mẫu. Nhiệt độ CPU cao nhất trong snapshot 84°C (không phải
  cực đại liên tục). Không khóa xung, không tắt dịch vụ khác. Không đánh giá ý nghĩa
  thống kê từ 5 mẫu hoặc khẳng định chiến thắng ngoài ma trận đã đo.

Xem `RUNBOOK.md`, `EXPERIMENTS.md`, `PCAM.md`, các file `verified/official.csv`,
`verified/winners.json`, `verified/comparison.png` của A và raw từng run. Không
chỉnh báo cáo hoặc slide LaTeX trước khi TV1 duyệt kết quả.
