# Tự luyện bảo vệ · Nhóm 89 · Phase K

**Phương pháp tập:** trả lời trong 30–45 giây, sau đó mở đúng hàm và chỉ ra bằng chứng. Nếu chưa biết, nói rõ phép đo nào còn thiếu. Không nhận phần code do AI hỗ trợ là phần tự viết. Không đại diện TV2 trả lời về code chưa tích hợp.

### 1. Nếu chỉ có một câu để mô tả đề tài?
Mình giữ nguyên Lloyd và so cách chia việc tìm tâm gần nhất, cách cộng dồn, cách biểu diễn dữ liệu. Cùng đầu vào và tâm đầu, mình đo tốc độ, tài nguyên và đối chiếu nghiệm. P12 là ứng viên, không phải lời giải tối ưu đã chứng minh. Mở `src/kmeans/parallel/lloyd.cpp:29–51`.

### 2. Vì sao chia theo N thay vì K?
Mỗi điểm tự chọn một nhãn khi mọi tâm giữ nguyên. Chia theo K cần gộp ứng viên nhỏ nhất của nhiều luồng cho từng điểm, đồng thời K nhỏ có thể không đủ việc. Khi merge lại hợp lý để chia K: mỗi worker ghi một phần đầu ra không giao nhau. Chỉ hai `omp for` trong `hybrid.cpp:94–135`.

### 3. Công thức nào được tối ưu? Có tính căn không?
Minimize $J=\sum_i\|x_i-\mu_{z_i}\|^2$. Với tâm cố định, chọn nhãn gần nhất giảm hoặc giữ J; với nhãn cố định, trung bình tối thiểu hóa tổng bình phương. Không cần căn khi so khoảng cách; có căn khi đo độ dịch theo chuẩn Euclid. Không bảo đảm cực tiểu toàn cục. Xem `common/iteration.hpp:22–35`, `lloyd.cpp:54–70` trong `src/kmeans/parallel/`.

### 4. Nếu hai tâm bằng khoảng cách hoặc một cụm rỗng?
Duyệt tâm tăng dần, chỉ cập nhật nếu nhỏ hơn nên tie thực sự chọn chỉ số thấp. Cụm rỗng giữ tâm cũ, không chia 0, không khởi tạo lại ngầm. Thay thứ tự cộng dấu phẩy động có thể ảnh hưởng các điểm rất sát biên. Xem `hybrid.cpp:27–44`, `tests/correctness/check_parallel.py:oracle`.

### 5. Vì sao trace cuối chưa chắc là SSE trả về?
Trace đánh giá nhãn vừa gán với **tâm sau cập nhật**. Bước cuối gán lại bằng tâm cuối, vì vậy SSE có thể nhỏ hơn trace cuối. Nếu dừng do cap, tâm không nhất thiết là trung bình của bộ nhãn vừa gán lại. Xem `lloyd.cpp:72–105`.

### 6. 1,811 giây có phải hội tụ 10 triệu điểm không?
Không. Đó là median P12, P8 ở A/B, một update và final assignment. SIFT1M Phase K cần 497 update với tâm đầu cụ thể này; không lấy 1,811 nhân 497 để dự báo SIFT10M. Chỉ chấp nhận hội tụ khi chạy không fixed, cờ thật và đủ mẫu. Mở `scripts/phase_k.py:26–32`, `build-k89/full/003/done.json`.

### 7. P02, P03, P04 khác nhau ở đâu?
Critical bảo vệ cả thao tác bằng một khóa logic dùng chung. Atomic bảo vệ riêng mỗi số, không tạo giao dịch cho cả vector. Lock từng cụm cho phép cụm khác nhau tiến song song. Với nhãn lệch, một cụm có thể trở thành điểm nghẽn. Mở `critical.cpp:11`, `atomic.cpp:11–16`, `cluster_lock.cpp:18–24`.

### 8. Vùng nào sẽ sai nếu thêm `nowait`?
Cuối assignment P12: merge có thể đọc partial đang ghi. P08: `single` cập nhật có thể đọc tổng chưa hoàn tất; một số luồng có thể thấy cờ dừng khác nhau. P14 giữ taskgroup ngầm; dữ liệu cộng riêng theo worker thực thi, không phải người tạo task. Xem `persistent_region.cpp:18–65`, `tasks.cpp:9–24`.

### 9. Đã chứng minh không còn data race chưa?
Chưa. TSan/libgomp cũ báo trên probe nên không dùng kết quả đó. Bản Clang 22 + libomp + Archer với TSan đã qua probe và ba lịch trong phạm vi fixture. `ignore_noninstrumented_modules=1` giới hạn phạm vi quan sát. Mã công cụ, runtime và tải test khác GCC production. Không suy rộng cho mọi lịch. Mở `build-k89/logs/archer-all.out` và `tests/infra/openmp_tsan_probe.cpp`.

### 10. P12 nhanh do đâu? Có phải cứ căn cache line là nhanh?
P12 ghép gán–cộng, đọc đường trực tiếp, SIMD và tái dùng private sum. Đối chứng bỏ pragma làm median tăng khoảng 83,79% trong workload đã thử. Bỏ ép căn không làm chậm rõ ràng ở đó, nên không nhận mọi kỹ thuật đều có lợi. Xem `scripts/phase_k_controls.py:8–35` và `PERFORMANCE_ANALYSIS.md`.

### 11. Vì sao AVX-512 không mặc nhiên hơn AVX2?
Độ rộng tối đa khác độ rộng mã thực thi. Phần chuyển kiểu, merge, nhánh, tải dữ liệu và tần số thực tế đều có thể giới hạn. AVX-512 chậm hơn native trên SIFT100K trong R5, khác synthetic 100K. Chưa có phép đo tách riêng biến xung nên không khẳng định downclock. Mở `scripts/rocky_build.sh`, `build-avx512/compile_commands.json`, bảng A/B.

### 12. 16 thread có luôn chậm hơn 8 thread?
Không. 8 lõi vật lý, 16 logical. Hai thread cùng lõi có thể chia sẻ tài nguyên nhưng cũng có thể che độ trễ. Phase K xen kẽ 10 lượt cho P16 nhanh hơn P8 ở SIFT100K. Không xóa kết quả cũ ngược lại. Mở `scripts/phase_k.py:34–40,51–83` và raw `affinity_observed`.

### 13. Khi nào IPC lớn hơn nhưng chậm hơn?
IPC là instructions/cycles. Trường hợp bỏ SIMD cần nhiều lệnh hơn đáng kể; chia nhiều lệnh cho nhiều chu kỳ vẫn có thể ra IPC cao hơn. Đọc cùng cycles, instructions, elapsed time, phạm vi đo và độ dao động. `scripts/phase_k_report.py:10–17`.

### 14. Ảnh hưởng của K? K=8 có tối ưu không?
K=8 là biến kiểm soát. Mỗi điểm so K tâm, khối tâm lưu double tốn $8KD$ byte; tăng K có thể đẩy dữ liệu ra khỏi tầng cache nhanh. Số phép cộng nguyên tử mỗi điểm không tăng theo K nếu D cố định, nhưng phân bố tranh chấp thay đổi. Cần nhiều seed, chất lượng cụm và mục tiêu ứng dụng; không chọn chỉ vì SSE thấp. `scripts/phase_k.py:51–83`, `scripts/phase_k_repro.py:silhouette`.

### 15. Vì sao dùng uint8 mà centroid vẫn chính xác?
SIFT gốc là byte. Các giá trị nguyên từ 0 đến 255 được giữ khi chuyển sang các kiểu đang xét. Phép trừ, tích lũy và chia tâm dùng double. Không áp dụng nhận xét này cho dữ liệu float tùy ý. Kiểm tra SHA logic, hash tâm, nhãn và sai số SSE; không lấy hash file byte khác dtype làm bằng chứng dữ liệu khác. `scripts/convert_storage.py:convert`, `scripts/phase_k_storage_check.py:fingerprint`.

### 16. Tại sao mmap không đồng nghĩa streaming?
Mmap ánh xạ file và có thể phát sinh page fault lúc truy cập. Stream đọc tile giới hạn bằng `pread`. Bộ đệm theo thread có thể nhân chi phí theo P; một số layout yêu cầu đọc nhiều vùng. Không so chỉ compute khi chi phí bị dời sang load. `storage.cpp:16–34,49–116,119–161`.

### 17. Làm sao tính speedup và efficiency?
Với cùng phương pháp, $S_P=T_1/T_P$ và $E_P=S_P/P$. Đó là **nội bộ**. Khi chưa có TV2, không thay $T_{seq}$ bằng $T_1$. Khi tích hợp, kiểm tra cùng flags, kiểu lưu, tâm, tiêu chí dừng, trace, final assignment và phạm vi timer. Mở `scripts/phase_k_report.py:44–56`.

### 18. Có thể tái lập chỉ bằng Git SHA không?
Không. Commit bootstrap chưa có toàn bộ working tree. Dùng archive + status + lịch sử, SHA dataset/binary, recipe, stdout và JSON. A/B đã được build lại từ snapshot cho trùng SHA của 7 binary. Cùng SHA không bảo đảm cùng thời gian vì trạng thái máy thay đổi. Xem `scripts/phase_k_audit.py:audit`.

**Bài tự kiểm cuối:** chọn một cấu hình, mở `source.json`, `ok-0.json`, `ok-1.json`, `done.json`. Tìm file mà marker trỏ đến, đọc `threads_actual`, độ dài trace, `fixed_iterations`, `converged`, SSE và median. Giải thích vì sao lần 0 bị loại, vì sao peak RSS không phải toàn bộ RAM máy và vì sao đây chưa phải báo cáo cuối cùng.

### 19. Vậy SIFT10M thực sự cần bao lâu để hội tụ?
Dưới cấu hình đã thử, P12 native chạy 8 luồng, uint8 AoS mmap, K=8, tâm là 8 dòng đầu, tol=0,0001, tối đa 600 vòng. Cả năm lượt hội tụ tại 377 vòng. Median compute 431,964 giây, IQR 1,449 giây. Mở `build-k89/ten/000/done.json` và `cb484d22584a-1.stdout`. Đây không phải phép so sánh mọi phương pháp ở 10M, cũng không dùng để suy ra thời gian trên máy khác.

### 20. Vì sao 16 luồng có thể nhanh hơn mà hiệu suất lại thấp hơn?
Với phép đo **một update + final** SIFT10M, P12 đi từ 2,096 giây ở P8 xuống 1,656 giây ở P16. Số luồng gấp đôi nhưng thời gian không giảm một nửa; $T_1/(P T_P)$ giảm từ 57,49% xuống 36,36%. Hai luồng SMT dùng chung một lõi vật lý. Đây là quan sát, chưa phải kết luận nhân quả. Đừng lấy 5,818× ở P16 làm speedup so với code tuần tự của TV2.

### 21. Float16 nhỏ hơn float64, tại sao lần đo này lại chậm hơn?
Số byte chỉ là một phần. `storage.cpp:109–118` thực hiện giải mã rồi `map_raw:154–158` kiểm tra hữu hạn trên dữ liệu floating; `hybrid.cpp:101–110` có đường truy cập liền mạch riêng cho u8. Phải so load riêng và compute riêng. Chưa đo được tốc độ chỉ do độ rộng dữ liệu hay chi phí cụ thể của từng lệnh.

### 22. Có thể nói K=8 là tốt nhất không?
Không. K8 là mốc so sánh. Ở SIFT100K K8 hội tụ sau 171 vòng, K16 sau 66 vòng. SSE đo được giảm theo K trong các cấu hình này; SSE nhỏ hơn không tự nói lên chất lượng phân cụm. Cần đánh giá độ ổn định qua nhiều tâm đầu và metric phù hợp. Xem `PERFORMANCE_ANALYSIS.md` §10.

### 23. Nếu TV2 đưa mã tuần tự, bước đầu tiên là gì?
Đối chiếu hợp đồng trước khi lấy tỷ số: cùng điểm, checksum tâm, tie-break, cụm rỗng, tol, giới hạn vòng, trace, pass gán cuối, precision, compiler và ranh giới timer. Chạy fixture và đối chiếu labels/SSE/centroids. Nếu cùng hợp đồng, chạy lại cả hai phía trên Rocky, xen kẽ thứ tự, warmup riêng và ít nhất 5 lượt hợp lệ. Cho tới khi có dữ liệu này, cả speedup và efficiency chính thức so với tuần tự là PENDING.
