# Ngân hàng 40 câu hỏi phản biện — Nhóm 89 (Ngày bảo vệ 26/12/2026)

> Chia 3 mức: **Cơ bản (1–13)**, **Trung bình (14–27)**, **Nâng cao (28–40)**. Mọi câu trả lời bám sát mã nguồn và dữ liệu kiểm chứng, không phóng đại hay bảo vệ sai sự thật.

---

## Mức cơ bản (1–13)

### 1. Vì sao chọn bài toán K-means?
- **Trả lời ngắn:** K-means có cấu trúc lặp đơn giản, độ phức tạp $O(INKD)$ lớn khi dữ liệu nhiều triệu điểm và pha gán cụm hoàn toàn độc lập theo điểm — rất phù hợp để đánh giá kỹ thuật song song hóa OpenMP.
- **Giải thích sâu:** Dùng rộng rãi trong lượng tử hóa, nén ảnh và tiền xử lý ANN (ví dụ SIFT10M). Phản ánh đầy đủ bài toán đồng bộ hóa (tích lũy tâm cụm) bên cạnh tính toán song song.
- **Nguồn:** `docs/REQUIREMENTS.md`, Chương 1 báo cáo.

### 2. Vì sao dùng khoảng cách Euclidean bình phương thay vì có căn bậc hai?
- **Trả lời ngắn:** Vì hàm căn bậc hai đồng biến nghiêm ngặt trên $[0, +\infty)$, bình phương khoảng cách bảo toàn hoàn toàn thứ tự tìm tâm gần nhất mà giảm chi phí `sqrt`.
- **Nguồn:** `src/kmeans/parallel/hybrid.cpp:31-41`.

### 3. SSE có luôn giảm qua từng vòng lặp Lloyd không?
- **Trả lời ngắn:** Về lý thuyết, trên số thực chính xác, mỗi bước gán cụm và cập nhật tâm đều không làm tăng SSE (monotonically non-increasing), nên SSE hội tụ về một cực tiểu địa phương.
- **Giải thích sâu:** Trên dấu phẩy động hữu hạn, sai số làm tròn cực nhỏ vẫn có thể xảy ra gần điểm hòa. Trace trong `lloyd.cpp` đo SSE trên nhãn cũ và tâm mới (trước khi gán lại nhãn vòng sau).
- **Nguồn:** `src/kmeans/parallel/lloyd.cpp:70-81`, `fig14_sse_traces.pdf`.

### 4. Vì sao chọn K=8 cho phần lớn benchmark?
- **Trả lời ngắn:** `K=8` là cấu hình tiêu chuẩn cố định trong `configs/datasets.json` để dễ so sánh công bằng giữa 14 biến thể và các kích thước $N$; ngoài ra nhóm có quét $K \in \{4,8,16,32,64\}$ ở nhóm `kgrid` và `kconv`.
- **Giới hạn:** Không khẳng định `K=8` là số cụm tối ưu về ngữ nghĩa cho SIFT100K/10M.

### 5. Cụm rỗng (empty cluster) được xử lý thế nào?
- **Trả lời ngắn:** Theo policy v1.1, nếu một cụm có `counts[c] == 0`, chương trình giữ nguyên tọa độ tâm cũ của cụm đó.
- **Nguồn:** `src/kmeans/parallel/lloyd.cpp:60`.

### 6. Khi khoảng cách từ một điểm tới hai tâm bằng nhau (tie) thì xử lý sao?
- **Trả lời ngắn:** Dùng phép so sánh chặt `if (sum < minimum)`, do đó luôn chọn chỉ số cụm `c` nhỏ hơn.
- **Giới hạn:** Khi dùng SIMD, thứ tự cộng `double` thay đổi có thể làm đổi kết quả ở các trường hợp cực gần hòa (near-tie).
- **Nguồn:** `hybrid.cpp:41`, `docs/DESIGN.md`.

### 7. Vì sao phải chạy bước `final_assignment` sau vòng lặp?
- **Trả lời ngắn:** Để bảo đảm mảng nhãn cuối cùng và giá trị `inertia` (SSE) hoàn toàn khớp với bộ tâm mới nhất vừa cập nhật — kể cả khi dừng vì chạm trần `max_iter`.
- **Nguồn:** `src/kmeans/parallel/lloyd.cpp:87-103`.

### 8. Phần nào của K-means dễ song song hóa nhất?
- **Trả lời ngắn:** Pha Assignment (tính khoảng cách từ mỗi điểm tới $K$ tâm và tìm chỉ số cụm gần nhất), vì các điểm dữ liệu hoàn toàn độc lập và chỉ đọc chung bảng tâm read-only.

### 9. Race condition xảy ra ở đâu trong K-means?
- **Trả lời ngắn:** Xảy ra ở pha tích lũy centroid khi nhiều luồng cùng cập nhật `counts[c]++` và `sums[c*D + j] += x[i,j]` cho cùng một cụm $c$.
- **Nguồn:** Slide 09, `src/kmeans/parallel/`.

### 10. `omp atomic` và `omp critical` khác nhau thế nào?
- **Trả lời ngắn:** `critical` khóa cả khối lệnh (như vòng lặp cộng $D$ chiều của một điểm) bằng mutex chung; `atomic` bảo vệ từng phép cập nhật phần tử riêng lẻ bằng lệnh nguyên tử phần cứng.
- **Nguồn:** `critical.cpp:11`, `atomic.cpp:11-16`.

### 11. Tại sao Local Reduction có thể nhanh hơn Atomic nhiều lần?
- **Trả lời ngắn:** Vì mỗi luồng tích lũy vào bộ đệm riêng không hề có tranh chấp hay cache-line bouncing trong pha nóng ($N$ điểm), rồi chỉ gộp $P$ lát một lần duy nhất ở cuối vòng (chi phí $O(PKD)$ không phụ thuộc $N$).
- **Nguồn:** `fig02_sync_comparison.pdf`, `local_reduction.cpp`.

### 12. Bộ nhớ phụ của Local Reduction / Hybrid tăng như thế nào?
- **Trả lời ngắn:** Tăng theo $O(P \cdot K \cdot D)$ cho các bản sao `sums` và `counts` cộng padding 64B. Với $K=8, D=128, P=8$, riêng `sums`+`counts` chỉ ~64,5 KiB — rất nhỏ so với dữ liệu SIFT10M (1,28 GB).
- **Giới hạn:** Nếu $P, K, D$ đồng thời rất lớn (ví dụ $P=64, K=1000, D=1024$), bộ nhớ phụ có thể tăng lên hàng trăm MB.

### 13. False sharing xảy ra ở đâu?
- **Trả lời ngắn:** Khi các ô cuối của `sums`/`counts` thuộc luồng $t$ nằm chung một cache line 64 byte với ô đầu của luồng $t+1$. P09 và P12 giải quyết bằng `alignas(64)` và `std::align(64, ...)`.
- **Nguồn:** `hybrid.cpp:7-22`, `cache_aware.cpp:6-13`.

---

## Mức trung bình (14–27)

### 14. SIMD hoạt động như thế nào trong P12?
- **Trả lời ngắn:** Chỉ thị `#pragma omp simd reduction(+:sum)` trên vòng lặp chiều $D$ hướng dẫn GCC dùng thanh ghi vector (AVX2 256-bit xử lý 4 `double` cùng lúc) để tính tổng bình phương chênh lệch tọa độ.
- **Nguồn:** `hybrid.cpp:34-40`, `fig16_ablation_p12.pdf`.

### 15. Tại sao chọn tile size = 128 trong P12?
- **Trả lời ngắn:** Với `uint8` $D=128$, một tile 128 điểm chiếm 16 KiB payload — gọn cho bộ nhớ đệm L1/L2 và đủ lớn để giảm overhead lập lịch OpenMP. Thử nghiệm ablation cho thấy tile 32 chỉ nhanh hơn tile 128 khoảng 1,3% (nằm trong nhiễu IQR ~15 ms) nên nhóm giữ 128.
- **Nguồn:** `fig17_tile_size.pdf`.

### 16. Vì sao 16 luồng không nhanh gấp 16 lần?
- **Trả lời ngắn:** Do bão hòa băng thông bộ nhớ, phần tuần tự (cập nhật tâm, barrier, merge theo $K$), chi phí đồng bộ, và đặc biệt là $P=16$ nằm trong vùng SMT (2 luồng logic chia sẻ 1 lõi vật lý).
- **Nguồn:** `fig04_scaling_speedup.pdf`, `fig05_scaling_efficiency.pdf`.

### 17. CPU 8 core và 16 thread khác nhau thế nào?
- **Trả lời ngắn:** Intel Core i9-11900H có 8 lõi vật lý (đầy đủ đơn vị thực thi riêng), nhưng nhờ Hyper-Threading/SMT mỗi lõi phơi bày 2 luồng logic (CPU $i$ và $i+8$).

### 18. SMT ảnh hưởng thế nào đến kết quả thực nghiệm?
- **Trả lời ngắn:** Trên SIFT10M (1 update + final), đi từ $P=8\to 16$ vẫn giảm thời gian (2,10 s → 1,66 s) nhưng hiệu suất nội bộ giảm mạnh (57,5% → 36,4%) và IQR tăng gấp 4 lần (43,6 → 184,6 ms). Trên SIFT100K (lượt affinity 10 reps ngẫu nhiên), 16 luồng nhanh hơn 8 lõi ~14,5%.
- **Nguồn:** `fig05_scaling_efficiency.pdf`, `fig19_affinity_smt.pdf`.

### 19. Định luật Amdahl giải thích kết quả scaling ra sao?
- **Trả lời ngắn:** Amdahl đặt trần tăng tốc theo phần tuần tự $s$ (cập nhật tâm, barrier, merge). Tuy nhiên với K-means trên dữ liệu lớn, còn có giới hạn băng thông bộ nhớ và tranh chấp cache mà mô hình Amdahl đơn giản không xét tới.

### 20. Tại sao P12 Hybrid được chọn làm ứng viên chính?
- **Trả lời ngắn:** P12 đứng đầu ở cả 3 workload R1 ($P=4$, geom-mean 1,000), dẫn đầu 5 phương pháp ở hội tụ 100K và 1M ($P=8$), và nhanh nhất ở cả 5 mức luồng SIFT10M ($P=1\to 16$).
- **Nguồn:** `tab_r1_methods.tex`, `tab_conv_comparison.tex`, `tab_sift10m_scaling.tex`.

### 21. P12 có luôn tốt nhất trong mọi tình huống không?
- **Trả lời ngắn:** Không khẳng định như vậy. P12 không cắt tỉa khoảng cách (Elkan/Hamerly), bước merge theo $K$ dư luồng khi $P > K$, và chưa kiểm chứng ngoài tập workload/host Rocky Linux hiện tại.

### 22. Tại sao dùng median thay vì mean?
- **Trả lời ngắn:** Thời gian thực thi trên hệ điều hành đa nhiệm thường bị lệch phải bởi các gai nhiễu (OS scheduling, page fault, cache). Median phản ánh giá trị điển hình bền vững hơn trước outlier.

### 23. Tại sao cần chạy warmup?
- **Trả lời ngắn:** Để ổn định tần số CPU, khởi tạo OpenMP thread pool và nạp các trang cần thiết trước khi đo; mỗi cấu hình trong bộ verified đều có đúng 1 lượt warmup tách biệt không tính vào thống kê.

### 24. IQR phản ánh điều gì?
- **Trả lời ngắn:** IQR $= Q_3 - Q_1$ là khoảng tứ phân vị đo độ phân tán của 50% mẫu giữa. IQR nhỏ chứng tỏ kết quả ổn định; IQR lớn cảnh báo có nhiễu hệ thống hoặc dao động SMT/tải nền.

### 25. Vì sao chọn tối thiểu 5 lần đo?
- **Trả lời ngắn:** Theo yêu cầu R07 và giao thức thống kê trong `EXPERIMENTS.md`, $n=5$ cho phép xác định rõ min, Q1, median, Q3, max (riêng nhóm affinity dùng $n=10$ để đánh giá biến thiên).
- **Giới hạn:** $n=5$ chỉ mô tả phân tán, không đủ để kết luận kiểm định ý nghĩa thống kê chặt chẽ.

### 26. Internal speedup khác sequential speedup thế nào?
- **Trả lời ngắn:** Internal speedup là $T_1^{\mathrm{par}} / T_P^{\mathrm{par}}$ (dùng chính bản song song chạy 1 luồng làm mẫu số). Sequential speedup là $T_{\mathrm{seq}} / T_P^{\mathrm{par}}$ (dùng hàm tuần tự độc lập không có overhead OpenMP). Nhóm tách bạch hai khái niệm này và ghi rõ $\SpSeq$ đang PENDING.

### 27. Vì sao toàn bộ benchmark hiện tại dùng tâm khởi tạo cố định ($K$ dòng đầu)?
- **Trả lời ngắn:** Để đảm bảo 14 phương pháp song song chạy trên cùng bài toán khởi tạo chính xác, kiểm chứng được tính tương đương nhãn/SSE và tránh phụ thuộc bộ khởi tạo chưa hoàn tất của TV2.
- **Giới hạn:** Không diễn giải metadata `init=random` trong CLI thành thí nghiệm Random initializer thật.

---

## Mức nâng cao (28–40)

### 28. Random initialization và K-means++ khác nhau thế nào?
- **Trả lời ngắn:** Random chọn đều $K$ điểm ngẫu nhiên; K-means++ chọn các tâm tiếp theo theo xác suất tỷ lệ $D(\mathbf{x})^2$ để các tâm đầu dàn trải tốt hơn, thường giúp giảm số vòng lặp và SSE cuối. Cả hai đang chờ TV2 triển khai (E6 PENDING).

### 29. Vì sao SSE thấp chưa chắc phân cụm tốt hơn?
- **Trả lời ngắn:** SSE luôn giảm đơn điệu khi tăng $K$ (trường hợp suy biến $K=N$ cho $\SSE = 0$ nhưng vô nghĩa). Đánh giá cần kết hợp chỉ số khác như Silhouette, elbow hoặc độ đo theo bài toán đích.
- **Nguồn:** `fig15_silhouette_k.pdf`.

### 30. Silhouette được tính thế nào trong báo cáo này?
- **Trả lời ngắn:** Tính theo định nghĩa Rousseeuw (1987) $s(i) = (b(i)-a(i))/\max(a(i),b(i))$ trên mẫu con 2.048 chỉ số cố định (`seed=89`) của SIFT100K để tránh ma trận khoảng cách $10^5 \times 10^5$.
- **Giới hạn:** Chỉ là khảo sát thăm dò 1 seed; `K=4` (0,05938) nhỉnh hơn `K=8` (0,05275).

### 31. SIFT10M chiếm bao nhiêu bộ nhớ?
- **Trả lời ngắn:** Dạng gốc `uint8` AoS: $10^7 \times 128 \times 1\,\text{B} = 1{,}28\,\text{GB}$ (1,19 GiB). Nếu lưu `float64`: $10{,}24\,\text{GB}$. Khi chạy P12 hội tụ SIFT10M, Peak RSS ghi nhận qua `ru_maxrss` là `1.331.948 KiB` ($\approx 1{,}27\,\text{GiB}$).

### 32. Vì sao `uint8` có thể nhanh hơn `float64` rất nhiều ở SIFT10M?
- **Trả lời ngắn:** Nhờ giảm $8\times$ dung lượng đọc (tăng cache hit, giảm băng thông bộ nhớ), KHÔNG phải thực hiện finite-scan trước timer compute như kiểu số thực, và P12 có nhánh con trỏ trực tiếp cho `uint8 AoS`.
- **Nguồn:** `tab_storage_dtype.tex`, `storage.cpp:88-159`, `hybrid.cpp:94-111`.

### 33. Có chắc chắn 100% chương trình không có race condition không?
- **Trả lời ngắn:** **Không tuyên bố tuyệt đối.** Chỉ P13 (`std::thread`) cho kết quả TSan sạch (54 đối chiếu). Với OpenMP, TSan báo cảnh báo (exit 66) ngay cả trên chương trình probe `omp reduction` chuẩn tối giản. Bằng chứng hiện tại dựa trên thiết kế tách bộ đệm, rà soát tĩnh, ASan/UBSan sạch và test đa luồng lặp lại.

### 34. AI đã hỗ trợ những phần nào trong đồ án?
- **Trả lời ngắn:** AI (Codex, Antigravity/Gemini) hỗ trợ hạ tầng build/benchmark, triển khai nguyên mẫu kernel song song theo ủy quyền tường minh, kiểm chứng dữ liệu, vẽ biểu đồ và biên soạn báo cáo/slide. Toàn bộ được ghi chép minh bạch tại `AI_USAGE.md` và `docs/ai_logs/`; sinh viên chịu trách nhiệm rà soát và bảo vệ.

### 35. Hai thành viên đóng góp thực tế những gì?
- **Trả lời ngắn:** TV1 phụ trách PCAM, 14 biến thể song song A2, benchmark Rocky Linux, kiểm chứng dữ liệu và tài liệu V1. TV2 phụ trách A1 (Dot Product + test đã đẩy trên PR #2), và đang tiếp tục phần K-means tuần tự + Random/K-means++. Xác nhận cuối cùng sẽ đối chiếu Git log sau khi merge.

### 36. Nếu mở rộng lên MPI (bộ nhớ phân tán) thì làm thế nào?
- **Trả lời ngắn:** Chia tập dữ liệu $X$ theo hàng cho các tiến trình MPI (`rank`); mỗi rank giữ bản sao bảng tâm $\boldsymbol{\mu}$, chạy cục bộ bằng P12 Hybrid (OpenMP bên trong nút), rồi cuối mỗi vòng dùng `MPI_Allreduce` cộng dồn `sums` ($K\times D$) và `counts` ($K$).

### 37. Vì sao đồ án không sử dụng GPU?
- **Trả lời ngắn:** Phạm vi và phần cứng đo của học phần ở đề tài này là CPU-only đa lõi với OpenMP (không có GPU trên server đo Rocky Linux). GPU/CUDA là hướng mở rộng tương lai.

### 38. Nếu $N$ tăng lên 100 triệu điểm ($10^8$) thì điều gì xảy ra?
- **Trả lời ngắn:** Với `uint8` $D=128$, dữ liệu chiếm 12,8 GB (vẫn vừa RAM 30 GB nhưng vượt hạn mức cgroup 20 GB nếu kèm runtime/OS). Khi đó cần streaming out-of-core thật sự, cắt tỉa Elkan/Hamerly hoặc phân tán MPI/GPU.

### 39. Làm thế nào tái lập lại kết quả và tài liệu?
- **Trả lời ngắn:** Kiểm tra hash bằng `sha256sum -c results/kmeans/verified/SHA256SUMS`, chạy `audit_results.py`, replay case nhỏ qua `scripts/replay_case.py rocky89-a/213`, và build lại toàn bộ biểu đồ/PDF bằng `bash scripts/presentation/build_documents.sh`.
- **Giới hạn:** Thời gian chạy tuyệt đối phụ thuộc máy; chỉ tái lập chính xác tham số, nhãn, SSE và thứ tự tương đối.

### 40. Kết quả nào hiện chưa được kiểm chứng đầy đủ?
- **Trả lời ngắn:** (1) Benchmark E0 của A1 (chờ merge PR #2); (2) K-means tuần tự, Random/K-means++, $\SpSeq/\EpSeq$ và E6 (chờ TV2); (3) thí nghiệm cô lập riêng chiều $D$; (4) chứng nhận race-detector tự động cho OpenMP; (5) chạy lại benchmark từ commit `main` sạch.
