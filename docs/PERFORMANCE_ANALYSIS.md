# Phase K · Phân tích hiệu năng — bản làm việc, chưa chốt lựa chọn

> Historical checkpoint. Không trộn scaling nội bộ Phase K với [speedup V2 so với seq](FINAL_BENCHMARK.md).

**Cập nhật mới nhất: checkpoint 04, 14/12/2026 ICT, xem §12.** Các phần trước là mốc lịch sử. Giá trị đo kiểm phân biệt fixed, hội tụ, pilot và perf; chưa nghiệm thu đồ án.

## 1. Kiểm chứng độc lập A/B

`scripts/phase_k_audit.py` không gọi bộ tổng hợp A/B. Đã kiểm tra ZIP đã bàn giao, SHA-256, manifest, lịch chạy, job rc, từng JSON với stdout, 1.044 mẫu gồm warmup thuộc 174 cấu hình chính, 870 lượt sau warmup. Không có khoảng chạy chồng nhau theo mốc thời gian ghi nhận. Tự sắp xếp 5 mẫu; median là phần tử thứ ba, IQR là phần tử thứ tư trừ thứ hai. Khớp cả 14 dòng số liệu trong hai bảng `ROCKY_RESULTS.md`, tỷ số SIFT10M và các mốc compiler đã kiểm. SIFT dùng chung hash của file 10M, phải so **cả N** để phân biệt các prefix. Kiểm tra trực tiếp K dòng đầu được serialize thành double, không suy đoán từ tên `random`.

Trước khi sửa, đối chiếu 179 file hiện hữu với `build-k89/snapshot/tree` và archive, bao gồm file chưa theo dõi. `status` lưu các đường dẫn đã xóa; `history.bundle` kiểm tra bằng `git bundle verify`. Build sạch từ archive trong `build-k89/frozen`, dùng cờ trong từng CMakeCache: cả 7 binary khớp byte với các bản benchmark. Đây là bằng chứng tái lập executable, không khẳng định mọi tài liệu đã có nguyên văn vào thời điểm build. `0a26571` một mình không đủ.

Kiểm tra `nm -C` trên binary native cho thấy 14 entry point khác địa chỉ, ngoài `thread_objective` trợ giúp P13; đã nối với dispatch bằng đọc `lloyd.cpp:29–51` và thân các hàm. P01, P05 cùng gán song song nhưng cách tích lũy khác. P07, P09, P12 cùng họ reduction riêng; không phải ba thí nghiệm chỉ khác một biến. Không có kết luận nhân quả từ việc so hai tên phương pháp.

**Nguy cơ sai lệch:** A/B đo các lượt liên tiếp cho từng cấu hình; máy không cô lập hoàn toàn và không khóa xung. Hash đầu vào và warmup có thể làm nóng page cache. Không xóa cache của server. Release mặc định x86-64-v3 trùng binary AVX2. Cờ target không bảo đảm mọi đường lặp đều dùng SIMD. `lloyd.cpp:6–107` tính cả kiểm tra hữu hạn, scratch, trace, gán nhãn cuối trong compute. Đường f64le kiểm tra lại điểm double trong compute, raw floating kiểm tra lúc load. `src/kmeans/main.cpp:83–148` đo total trước serialize, không bao gồm khởi động tiến trình hay tạo file chuyển đổi. Ở P07 merge đã nằm trong vùng fused và còn được tính vào merge_update; **không cộng các timing con**. `threads_actual` phản ánh team được ghi trong mã, không phải bằng chứng mọi lõi bận suốt thời gian.

## 2. Hội tụ P12: cùng K=8, P=8, tol=0,0001, max_iter=600

Native, gán CPU 0–7, cùng quy tắc tâm đầu theo K dòng đầu mỗi dataset. Job `e3caa5ec66c0`. Các ô này đều có 5/5 lượt hội tụ. Đơn vị thời gian ms. RSS là `ru_maxrss` của tiến trình con, không phải phép đo riêng cho mảng; có thể gồm chi phí runtime và mốc RSS của child trước exec.

| Dữ liệu | Iter | Compute median | Min–max | IQR | Total median | RSS KiB đỉnh | SSE cuối (xấp xỉ) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Synthetic 100K D32 | 188 | 473,963 | 428,991–553,731 | 73,364 | 482,502 | 35.500 | 10.244.531,330 |
| Synthetic 1M D32 | 286 | 7.584,290 | 7.553,076–8.402,087 | 39,271 | 7.664,850 | 261.876 | 58.477.077,643 |
| SIFT100K D128 | 171 | 1.910,212 | 1.905,732–2.251,611 | 124,642 | 1.910,418 | 35.628 | 11.033.388.219,625 |
| SIFT1M D128 | 497 | 57.096,947 | 56.598,438–57.928,741 | 740,223 | 57.097,232 | 136.772 | 109.878.063.581,177 |

Pilot SIFT1M cũ dừng tại 300 với `converged=false` và SSE khoảng 109.878.337.528. Không dùng nó làm kết quả hội tụ. Mỗi file `full/00*/<job>-<i>.stdout` có `inertia_trace` và `inertia`. Nếu nhóm khác trả `CAP`, báo số vòng, SSE và thời gian đến giới hạn, không xếp hạng nó với `CONVERGED`.

## 3. Kiểm tra P8 và P16: kết quả ban đầu không lặp lại

SIFT100K, 2 update + gán cuối, native P12, K8. Trong mỗi block xáo trộn thứ tự cấu hình theo seed; 10 lần đo sau warmup. Máy có 8 lõi, CPU i và i+8 cùng lõi với i từ 0 đến 7. Đã đọc mặt nạ affinity các thread từ `/proc` khi chạy; đó là CPU *được phép*, không phải lịch sử CPU đã thực thi.

| Mask / ràng buộc | P | Median ms | IQR ms |
|---|---:|---:|---:|
| 0–7 close, 8 lõi | 8 | 34,410 | 1,425 |
| 8–15 close, cùng 8 lõi | 8 | 33,794 | 1,151 |
| 0–3 và 8–11, 4 lõi × SMT | 8 | 39,889 | 1,419 |
| 0–15 close, 8 lõi × SMT | 16 | 29,411 | 2,123 |
| 0–15 spread | 16 | 29,942 | 2,461 |
| 0–7 không pin từng luồng | 8 | 34,205 | 13,144 |
| 0–15 không pin từng luồng | 16 | 28,426 | 1,176 |

So với 8 lõi close, 16 luồng close giảm khoảng 14,53% thời gian **trong lượt này**. Kết quả A/R6 từng là 40,125 và 126,533 ms, IQR P16 cao. Cả hai đều là quan sát thật. Không đủ để nói SMT là nguyên nhân hay P16 luôn tốt hơn. Muốn tách tiếp, giữ nguyên thứ tự ngẫu nhiên và binary, thu nhiều block theo thời điểm, đo scheduler, băng thông, residency, tần số theo lõi và nhiệt trong cả cửa sổ. Không gán nguyên nhân của R6 cũ từ profiler của một lần chạy khác.

## 4. Ablation P12 và perf

Job `66eb18410c7a` đo timing; `03a28ac39e00` chạy lại dưới `perf stat`, **không trộn**. SIFT100K, K8, P8, 4 update + final; 5 mẫu cho mỗi control. Biến thể `base` tái tạo cùng binary native. Cột chênh là $(T_{control}/T_{base}-1)100\%$, dương là chậm hơn. Các bộ đếm là median toàn tiến trình được perf theo dõi, không chỉ riêng `closest`. IPC là median các tỷ số từng lần, không nhất thiết bằng tỷ số hai median.

| Control | Compute ms | IQR ms | Chênh | Cycles (triệu) | Instructions (triệu) | IPC | Cache miss | Branch miss | Fault |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base 128 | 58,672 | 14,967 | 0% | 1.168 | 2.608 | 2,232 | 71.126 | 1.334.285 | 629 |
| bỏ pragma SIMD | 107,836 | 25,533 | +83,79% | 2.297 | 5.637 | 2,454 | 73.544 | 5.907.394 | 630 |
| tách hai lượt | 64,931 | 1,456 | +10,67% | 1.375 | 3.608 | 2,624 | 70.479 | 1.774.861 | 628 |
| cấp lại scratch | 65,191 | 11,594 | +11,11% | 1.176 | 2.608 | 2,217 | 82.316 | 1.349.650 | 628 |
| không ép căn 64 | 56,763 | 18,552 | −3,25% | 1.192 | 2.609 | 2,189 | 72.934 | 1.340.907 | 629 |
| merge tuần tự | 67,890 | 14,777 | +15,71% | 1.169 | 2.608 | 2,230 | 73.611 | 1.340.724 | 629 |
| tile 1 | 65,770 | 4,591 | +12,10% | 1.182 | 2.614 | 2,211 | 76.313 | 1.333.655 | 629 |
| đọc generic | 59,946 | 25,125 | +2,17% | 1.130 | 3.759 | 3,327 | 71.952 | 2.833.713 | 629 |

Bỏ pragma làm số lệnh và cycles tăng rõ rệt dù IPC cao hơn. IPC không phải mục tiêu độc lập. Khác biệt về căn chỉnh, merge, reuse và tile chưa đủ ổn định để khẳng định lợi ích riêng. Không suy ra cache line hay cấp cache nào bị miss từ sự kiện tổng quát. Với SIFT100K, các tile 32/64/128/256/512/1024 lần lượt có median 57,908 / 66,071 / 58,672 / 66,309 / 67,838 / 59,385 ms. 32 thấp hơn 128 khoảng 1,30%, nhỏ so với IQR. Giữ 128 làm mốc, chưa tuyên bố tối ưu.

## 5. Những đánh giá cần thêm dữ liệu

- Strong scaling SIFT10M: một update + final, P05/P09/P12 cùng K=8, uint8 AoS mmap, đổi P. `scripts/phase_k_report.py:19–56` chỉ tính $S_P=T_1/T_P$, $E_P=S_P/P$ cho cùng phương pháp, hash đầu vào, tâm và binary. Không dùng làm speedup sequential. Bảng `reports/measured.csv` được cập nhật sau mỗi nhóm đầy đủ.
- Storage: đổi dtype trên SIFT10M, giữ AoS mmap, rồi xét layout/backend trên SIFT100K và SIFT1M. `conversion_s` là một lần chuẩn bị gồm ghi, flush, đọc lại và checksum, **không phải** median của 5 lượt. Đo riêng compute, total, RSS, minor/major faults. Không coi mmap không có chi phí I/O; fault đầu tiên có thể rơi vào compute. Xem `scripts/phase_k_storage_check.py` để đối chiếu centroid và nhãn ngoài timer.
- K: giữ SIFT100K D128, K=4/8/16/32/64. Khối tâm double tương ứng 4/8/16/32/64 KiB. Assignment tăng theo K. Với atomic số cập nhật chính vẫn $N(D+1)$, nhưng mức tranh chấp phụ thuộc nhãn; nhiều cụm hơn không bảo đảm ít tranh chấp hơn. Partial tăng theo $PKD$, locality và số vòng có thể thay đổi hai hướng. SSE trên dữ liệu huấn luyện không đủ để chọn K. Phân biệt `kgrid` fixed và `kconv` hội tụ. Silhouette chỉ là thăm dò trên 2.048 chỉ số cố định, seed 89, không dùng làm baseline.
- TV2: khi có code, kiểm tra giao diện, tâm, tie, cụm rỗng, tiêu chí dừng, SSE và timer trước khi đo lại cùng host. Cả speedup và efficiency so với sequential đều PENDING.

## 6. Strong scaling SIFT10M · cập nhật 23:40 ICT

Job `06e2aff13e0c` rc=0. N=10.000.000, D128, K8, uint8 AoS, ánh xạ u8bin, native,
cùng tâm và kiểm tra digest, một update + gán cuối. Mỗi ô có 1 warmup + 5 lượt.
**Đây không phải thời gian hội tụ.** Cột speedup và efficiency luôn so với bản P=1
của chính phương pháp đó. P=1/2/4/8 nằm trên lõi vật lý khác nhau; P16 dùng SMT.

| Phương pháp | P | Compute ms | IQR ms | Total ms | Speedup nội bộ | Hiệu suất nội bộ |
|---|---:|---:|---:|---:|---:|---:|
| local | 1 | 28102.235 | 33.225 | 28102.425 | 1.000× | 100.00% |
| local | 2 | 15056.823 | 345.955 | 15057.032 | 1.866× | 93.32% |
| local | 4 | 8686.511 | 29.405 | 8686.730 | 3.235× | 80.88% |
| local | 8 | 5710.434 | 385.329 | 5710.670 | 4.921× | 61.52% |
| local | 16 | 5434.933 | 421.071 | 5435.244 | 5.171× | 32.32% |
| cache_aware | 1 | 27877.353 | 445.587 | 27877.536 | 1.000× | 100.00% |
| cache_aware | 2 | 14894.833 | 313.883 | 14895.075 | 1.872× | 93.58% |
| cache_aware | 4 | 8382.786 | 17.896 | 8382.999 | 3.326× | 83.14% |
| cache_aware | 8 | 5213.185 | 76.586 | 5213.412 | 5.347× | 66.84% |
| cache_aware | 16 | 5168.143 | 258.339 | 5168.442 | 5.394× | 33.71% |
| hybrid | 1 | 9637.814 | 83.104 | 9637.999 | 1.000× | 100.00% |
| hybrid | 2 | 5196.772 | 114.555 | 5196.971 | 1.855× | 92.73% |
| hybrid | 4 | 2971.926 | 85.702 | 2972.135 | 3.243× | 81.07% |
| hybrid | 8 | 2095.568 | 43.569 | 2095.788 | 4.599× | 57.49% |
| hybrid | 16 | 1656.479 | 184.596 | 1656.739 | 5.818× | 36.36% |

P12 thấp nhất ở cả năm mức P trong phép đo này. P16 nhanh nhất theo median
của P12 nhưng efficiency thấp hơn P8. Không được dùng điều này làm bằng chứng
P16 luôn tối ưu cho mọi kích thước và mục tiêu. SSE của 15 ô chênh tối đa
khoảng 0,1045 trên thang 1,198×10¹², tương đối khoảng 8,72×10⁻¹⁴. Đây không phải
là khẳng định đồng nhất bit.

**Kiểm tra độ nhạy:** khi đang đo ô P05 P8 mẫu 2, một tác vụ vẽ biểu đồ khoảng
hai giây chạy trên CPU 15 (cùng lõi với CPU 7). Không xóa mẫu đó; chạy lại độc lập
cả ba ô P8 bằng job `5e6bc67f6725` rc=0, cùng protocol. Mỗi ô lại có 1+5 lượt.
P05: 5.256,436 ms (−7,95%); P09: 5.202,085 ms (−0,21%); P12: 1.802,203 ms (−14,00%).
Không gộp hai đợt hay lấy số tốt hơn thay số gốc. Thứ tự không đổi; việc P12 cũng
thay đổi nhiều ngăn kết luận nhiễu của riêng tác vụ vẽ là nguyên nhân. Việc pin P8
không đặt trước toàn bộ lõi vật lý cho một tiến trình.

## 7. Đối chứng hội tụ và khảo sát K · 23:45 ICT

P8, native. So cùng dataset, K8, tâm, tol, giới hạn 600, cùng đường đo. P12 ở job
`e3caa5ec66c0`; nhóm khác đo sau trong `11bc166443fc`, không phải cặp xen kẽ cùng
thời điểm. Mỗi phương pháp có 5/5 lượt hội tụ trên hai tập này. SSE cuối khớp
trong sai số cộng dấu phẩy động. Median compute theo ms:

| Dữ liệu | Vòng | P03 Atomic | P05 Local | P09 Cache | P10 SIMD | P12 Hybrid |
|---|---:|---:|---:|---:|---:|---:|
| Synthetic 100K | 188 | 4.043,229 | 1.498,135 | 1.411,983 | 1.137,949 | 473,963 |
| SIFT100K | 171 | 9.999,925 | 5.298,672 | 5.152,828 | 7.992,405 | 1.910,212 |

**Đổi riêng K trên cùng SIFT100K**: job `82358112fb67`, P8, 2 update và final,
không phải hội tụ. Tâm đầu là K dòng đầu, cùng quy tắc và cùng giá trị cho các
phương pháp tại mỗi K. Số tâm thay đổi nên không thể giữ cùng kích thước file tâm.

| K | P03 ms | P09 ms | P12 ms | SSE cuối P12, xấp xỉ |
|---:|---:|---:|---:|---:|
| 4 | 173,384 | 46,520 | 19,951 | 12.306.734.138 |
| 8 | 145,775 | 83,798 | 33,887 | 11.426.668.645 |
| 16 | 201,096 | 153,802 | 51,140 | 10.606.288.258 |
| 32 | 331,437 | 296,223 | 89,433 | 9.862.981.726 |
| 64 | 629,907 | 569,629 | 184,938 | 9.175.008.028 |

Từ K4 sang K64, P12 tăng thời gian khoảng 9,27 lần. P03 không tăng đơn điệu:
K8 nhanh hơn K4 dù tính nhiều khoảng cách hơn. Phân tán cập nhật nguyên tử có thể
là một lý do; chưa có phép đo thời gian chờ theo cụm để kiểm chứng. SSE giảm trong
lượt fixed này không chứng minh K=8 hay K=64 là lựa chọn tốt nhất. Chưa diễn giải
elbow, silhouette hoặc chất lượng ngoài mẫu từ bảng này.

**Phạm vi tái lập.** `scripts/phase_k_repro.py check` so 14 phương pháp × 5 mức P
× 3 lịch trên 1.027 điểm SIFT, 4 update: 210/210 trùng hash nhãn, không thấy lệch
centroid trên bộ này. Không áp đặt đẳng thức bit cho mọi dữ liệu. CLI oracle chỉ
nhận một tên phương pháp tùy chọn; lượt kiểm tra Archer đầy đủ không truyền tên
để chắc chắn bao phủ tất cả phương pháp. Xem `build-k89/repro.json` và log
`archer-all.out`. Các kết quả profiler là số đo riêng; tổng tại mốc này gồm 360
lượt không perf và 65 lượt perf, không trộn hai loại.

## 8. Hội tụ thật và giới hạn của so sánh · checkpoint 03, 14/12/2026 ICT

**Kết luận tạm thời.** P12 là ứng viên chính. SIFT10M cần 377 lần cập nhật trong cả 5 lượt, median compute 431,964 giây ở P8. Số 1,811 giây trong `ROCKY_RESULTS.md` là **một cập nhật và gán nhãn cuối**, không phải hội tụ. Không dự báo thời gian hội tụ bằng phép nhân vì chi phí của gán nhãn cuối chỉ xuất hiện một lần mỗi lần gọi.

Sáu hàng dưới dùng native, K=8, P=8, `tol=0.0001`, `max_iter=600`, `fixed_iterations=false`, 1 warmup riêng + 5 lượt đều hội tụ. Đơn vị thời gian là **giây**, RSS là KiB. Mỗi dataset lấy cùng K dòng đầu của chính tập đó làm tâm, không có thử nghiệm TV2. So sánh các phương pháp trên cùng dataset, không so thời gian tuyệt đối giữa D=32 và D=128 như thể chỉ thay đổi N.

| Dữ liệu | Vòng | Compute median (s) | IQR (s) | Total median (s) | RSS đỉnh | SSE cuối median |
|---|---:|---:|---:|---:|---:|---:|
| Synthetic 100K | 188 | 0,474 | 0,073 | 0,483 | 35.500 | 10.244.531,330 |
| Synthetic 1M | 286 | 7,584 | 0,039 | 7,665 | 261.876 | 58.477.077,643 |
| SIFT100K | 171 | 1,910 | 0,125 | 1,910 | 35.628 | 11.033.388.219,625 |
| SIFT1M | 497 | 57,097 | 0,740 | 57,097 | 136.772 | 109.878.063.581,177 |
| SIFT5M | 368 | 210,945 | 1,775 | 210,945 | 667.808 | 548.727.782.259,590 |
| SIFT10M | 377 | 431,964 | 1,449 | 431,964 | 1.331.948 | 1.096.994.946.230,438 |

`build-k89/five/000/` và `ten/000/` lần lượt thuộc job `7a5abc1e4610`, `cb484d22584a`, cả hai rc 0. Ở 5M và 10M chỉ P12 có phép đo hội tụ này. Không suy ra thứ hạng hội tụ với P03/P05/P09/P10 từ bảng strong scaling §6. Nhóm đối chứng 1M riêng `million` chưa đủ dữ liệu ở mốc này. SIFT1M 497 vòng, SIFT5M 368 và SIFT10M 377 cho thấy N tăng không bắt buộc số vòng tăng.

## 9. Cùng SIFT10M, đổi dtype lưu trữ

P12, P8, K8, raw AoS mmap, **1 cập nhật + gán cuối**. Giữ double cho tâm, khoảng cách và tích lũy. Thời gian đo trong CLI là ms. Chuyển đổi tính **giây**, mỗi representation chuẩn bị một lần, có đọc lại và checksum; không phải 5 lần đo. Các median riêng không nhất thiết cộng thành median total.

| Dtype | Compute ms | Load ms | Total ms | RSS KiB | Minor faults | Major faults | Chuẩn bị s |
|---|---:|---:|---:|---:|---:|---:|---:|
| u8 | 1.825,524 | 0,049 | 1.827,883 | 2.546.460 | 8.539 | 0 | 5,559 |
| u16 | 7.399,186 | 0,048 | 7.402,403 | 3.805.672 | 14.162 | 0 | 6,849 |
| f16 | 13.090,652 | 20.382,458 | 33.415,804 | 3.805.672 | 1.916 | 0 | 24,526 |
| f32 | 7.824,149 | 12.064,703 | 19.892,546 | 6.318.116 | 3.432 | 0 | 8,971 |
| f64 | 5.825,191 | 6.651,433 | 12.476,792 | 11.294.544 | 9.823 | 0 | 17,735 |

Đối chiếu ngoài timer: `scripts/phase_k_storage_check.py:fingerprint` so khớp hash dữ liệu logic, tâm đầu, centroid trả về và nhãn trên 23 cấu hình, theo từng kích thước. `build-k89/storage-validation.json` lưu dấu vết. Đọc input theo từng representation, không giữ năm ma trận trong một phép đo. Hash vật lý khác nhau là bình thường. `scripts/convert_storage.py:convert` giữ chính xác giá trị nguyên 0–255 của SIFT, không suy rộng cho mọi dữ liệu float.

**Điểm dễ diễn giải sai:** `storage.cpp:88–118,119–159` kiểm tra hữu hạn trước timer compute cho floating point, còn u8/u16 không cần quét kiểm tra này. `hybrid.cpp:94–111` đi thẳng qua con trỏ u8 AoS, các kiểu khác qua `value()` và scratch. Vì vậy đây là tác động cả *kiểu lưu + đường đọc đi kèm*, không phải chỉ băng thông theo số byte hay lợi ích thuần của một kiểu số. Một phần page fault của mmap có thể rơi trong compute. Tổng thể u8 AoS có median total thấp nhất ở lượt này.

RSS là `wait4().ru_maxrss`, không phải kích thước chính xác payload. Với storage, số RSS của các lượt trong từng dòng trùng nhau và lớn hơn kích thước ma trận; không dùng để kết luận riêng lượng heap của kernel. Các file được chuyển đổi ngay trước lượt đo, thứ tự dtype không hoán đổi theo block; cache nóng và lịch chạy có thể gây sai lệch. Không xóa page cache. Host có swap đã dùng; `memory.swap.max=0` và `memory.swap.peak=0` là số của cgroup chạy, không phải phát biểu máy chủ không dùng swap. Chưa chạy lại ở trạng thái lạnh.

### Kiểm soát layout và backend

P12, u8, P8, một cập nhật + final. Median total (ms), đã gồm load theo định nghĩa CLI. Không ngoại suy các ô này thành benchmark 10M.

| Prefix | Layout | Memory | mmap | Stream |
|---|---|---:|---:|---:|
| SIFT100K | aos | 23,031 | 21,571 | 71,193 |
| SIFT100K | soa | 56,370 | 55,274 | 79,951 |
| SIFT100K | aosoa | 59,959 | 57,479 | 69,653 |
| SIFT1M | aos | 242,150 | 210,657 | 600,657 |
| SIFT1M | soa | 549,314 | 495,858 | 755,122 |
| SIFT1M | aosoa | 497,276 | 479,667 | 643,136 |

`memory` và `mmap` có đường u8 AoS liên tục, còn `stream` dùng `pread` và tile riêng. Stream giới hạn dữ liệu cư trú, không được giả định là nhanh nhất. Đo chi phí kiến trúc hiện tại, không khẳng định mọi implementation SoA đều chậm hơn AoS.

## 10. Thay K khi chạy đến hội tụ

Giữ SIFT100K, D=128, P12, P8. K=8 lấy từ `full`, các K khác từ `kconv` (`a047eaae9046`). Các nhóm không xen kẽ theo thời điểm. Khối tâm là `K × 128 × 8` byte; mỗi worker còn có partial riêng, count, padding và scratch. Chi phí mỗi update và chi phí đến hội tụ là hai câu hỏi khác nhau. Đọc cùng phép đối chứng P03/P09 ở §7.

| K | Vòng | Compute ms | SSE cuối | Tâm KiB |
|---:|---:|---:|---:|---:|
| 4 | 51 | 411,381 | 11.900.662.815,316 | 4 |
| 8 | 171 | 1.910,212 | 11.033.388.219,625 | 8 |
| 16 | 66 | 1.185,306 | 10.089.432.794,952 | 16 |
| 32 | 187 | 5.745,132 | 9.331.281.634,207 | 32 |
| 64 | 144 | 8.331,942 | 8.623.498.642,694 | 64 |

SSE giảm trong năm lượt lựa chọn K, nhưng số vòng không đơn điệu. K8 cần nhiều vòng hơn K16, nên thời gian hội tụ của K8 có thể dài hơn dù mỗi lần assignment có ít tâm hơn. Không kết luận đây là nghiệm toàn cục hay K=8 tối ưu. Một seed và một quy tắc tâm đầu có thể ảnh hưởng mạnh. Silhouette trên 2.048 chỉ số cố định là thăm dò riêng, chưa có ở checkpoint 03.

## 11. Biên kiểm chứng

`build-k89/checkpoint-03` có 107 cấu hình hoàn chỉnh trong 115 cấu hình dự kiến, 570 mẫu sau warmup (505 timing và 65 có `perf`), 107 warmup. 677 khoảng thời gian không chồng nhau theo timestamp; không đồng nghĩa host được dành riêng. `scripts/phase_k_verify.py:36–172` kiểm lại marker SHA-256, JSON đối chiếu stdout, job rc, câu lệnh, binary, tâm, thread, cờ, tính đơn điệu của trace, min–median–max, IQR, RSS, faults và bộ đếm. Các file `.raw` lớn đang đối chiếu theo manifest/fingerprint đã ghi; lượt đọc lại toàn bộ file vật lý `--deep` chỉ chạy sau khi job chính nhả khóa. Không gọi checkpoint này là kết quả cuối.

Khi kiểm tra máy lúc nhóm `million` đang chạy có tác vụ nhẹ đọc file, kiểm thử và đối chiếu A/B, không có benchmark thứ hai. Đã giới hạn CPU cho các service kiểm chứng. Đặc biệt lưu ý mẫu đầu SIFT1M P03, synthetic 1M P10/P03 và lượt thứ hai synthetic 1M P03 có thể chịu nhiễu. Không xóa hoặc thay mẫu. Khi có đủ lượt, so IQR và lưu ý tác động của thời điểm. Không tự động xếp hạng dựa trên số đo dở dang.

## 12. Checkpoint 04 · 14/12/2026, 02:39 ICT · đối chứng 1M và Silhouette

**Kết quả mới nhất, thay trạng thái đang chạy ở các mốc trên.** 115/115 cấu hình đã đủ mẫu. 610 lượt đo sau 115 warmup: 545 lượt thường và 65 lượt có profiler; 480 lượt fixed và 130 lượt hội tụ. Không gộp dữ liệu profiler với timing thường. Các mốc của 725 lượt không chồng nhau. Kiểm tra sâu hash nguồn, binary, tâm, từng JSON/marker/stdout, các thống kê CSV và 23 fingerprint storage hoàn thành rc=0. Snapshot A/B giữ ngoài Git; `results/kmeans/verified/snapshot/` lưu manifest SHA và mã hybrid trước khi thêm cờ ablation. Dữ liệu chia sẻ không có đường dẫn home hay định danh cá nhân.

### Hội tụ trên hai tập 1M

Native, K=8, P=8, tol=0,0001, cap 600. Tất cả đều đạt 5/5, 286 vòng cho synthetic, 497 vòng cho SIFT. Median compute giây (IQR giây). TV1 chạy P12 ở nhóm `full`, các đối chứng ở `million` (`ebb9183b8adf`, rc=0). Có kiểm tra hạ tầng, đóng gói và tải tệp diễn ra trong một số khoảng của nhóm `million`; không loại mẫu, không suy ra tác động nhân quả của một tối ưu riêng từ so sánh chéo nhóm.

| Phương pháp | Synthetic 1M, D32 | SIFT1M, D128 |
|---|---:|---:|
| P03 Atomic | 61,203 (1,296) | 297,343 (3,416) |
| P05 Local | 23,629 (0,715) | 158,543 (2,710) |
| P09 Cache-aware | 21,844 (0,386) | 154,265 (0,561) |
| P10 SIMD | 17,558 (0,236) | 237,733 (2,677) |
| P12 Hybrid | 7,584 (0,039) | 57,097 (0,740) |

SSE cuối xấp xỉ 58.477.077,643 và 109.878.063.581,177; các phương pháp khớp trong sai số kiểm tra. P12 có trung vị thấp nhất trong hai bảng đối chứng 100K và 1M, không phải chứng minh tối ưu toàn cục. P05/P09/P12 trên 10M vẫn chỉ so sánh **một update**; chỉ P12 có phép đo hội tụ trên 5M/10M. Không thay baseline TV2 bằng P=1.

### Silhouette thăm dò

Cùng prefix SIFT100K với kết quả hội tụ §10, lấy 2.048 chỉ số không lặp từ seed 89. Mọi K dùng đúng cùng chỉ số. Silhouette Euclid trên mẫu con lần lượt là 0,05938; 0,05275; 0,04679; 0,04018; 0,02971 với K=4,8,16,32,64. K4 cao nhất trong lưới nhỏ này; chênh lệch thấp, không chứng minh K4 tối ưu. Không dùng SSE giảm dần làm bằng chứng K8 tối ưu. Chưa kiểm tra nhiều seed hay chất lượng ngoài mẫu. Xem `results/kmeans/verified/phase-k/silhouette.json` và `scripts/phase_k_repro.py:silhouette`.

Tái kiểm tra: `python3 scripts/export_evidence.py` từ root. `raw.jsonl` giữ 1.769 bản ghi gồm warmup của A/B chính thức và Phase K, bỏ pilot A/B. Trong số đó 1.480 mẫu sau warmup, 289 cấu hình, 13 bộ tâm riêng biệt theo SHA. Script `replay_case.py` tái tạo tham số đầu vào, không tái tạo nguyên điều kiện host.
