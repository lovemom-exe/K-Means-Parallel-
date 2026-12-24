# Speaker Notes tiếng Việt — Nhóm 89 (Ngày bảo vệ 26/12/2026)

## Tổng quan kịch bản thời lượng

- **Bản chuẩn (15 phút):** trình bày đủ 22 slide chính, giữ tốc độ ~40 giây/slide.
- **Bản rút gọn (10 phút):** bỏ qua hoặc lướt nhanh các đoạn đánh dấu `[MỞ RỘNG]`, giữ trọng tâm: Slide 01, 02, 05, 06, 08, 09–10, 12, 15, 16, 18, 20, 22.
- **Bản mở rộng (20 phút):** trình bày thêm các đoạn `[MỞ RỘNG]` và 2–3 slide Phụ lục (A4 storage/layout, A6 affinity/SMT, A8 correctness/race detection).

**Phân chia người trình bày (cân bằng theo thực tế đóng góp):**
- **TV2 (≈ 6–7 phút):** Slide 01 (mở đầu), 02–04 (A1 Dot Product), 05–06 (K-means & Lloyd), 21 (Sequential vs Parallel — phần kế hoạch TV2), hỗ trợ hỏi đáp A1 & lý thuyết.
- **TV1 (≈ 8–9 phút):** Slide 07–12 (Động lực, PCAM, Race, Atomic vs Local, 14 phương pháp, P12 Hybrid), 13–20 (Thực nghiệm, Scaling, Ablation, Hội tụ, SIFT10M), 22 (Kết luận & hướng phát triển).

---

## Slide 01 — Trang bìa (~0:25 | TV2)
- **Mục tiêu:** Chào hội đồng, giới thiệu tên đồ án và hai bài toán.
- **Lời nói:** "Kính chào thầy/cô và các bạn. Hôm nay nhóm 89 xin trình bày đồ án môn *Lập trình tính toán song song*, chủ đề 06: **Tích vô hướng hai vector và thuật toán phân cụm K-means song song**."
- **Chuyển tiếp:** "Trước hết, em xin nêu phạm vi và các câu hỏi nghiên cứu mà nhóm đặt ra."

## Slide 02 — Bài toán, mục tiêu & RQ (~0:40 | TV2)
- **Mục tiêu:** Làm rõ hai bài A1/A2 và 4 câu hỏi nghiên cứu.
- **Lời nói:** "Đồ án gồm hai bài: A1 là tích vô hướng hai vector và A2 là K-means song song trên dữ liệu tới 10 triệu điểm. Nhóm tập trung vào thiết kế PCAM bài bản, xử lý race condition, và đo lường có kiểm soát với warmup, tối thiểu 5 lần lặp và báo cáo median/IQR."
- **Thông điệp nhớ:** Toàn bộ con số trên slide được sinh tự động từ 289 cấu hình và 1.480 mẫu hợp lệ đã kiểm chứng.

## Slide 03 — Bài toán A1: Dot Product (~0:35 | TV2)
- **Mục tiêu:** Định nghĩa công thức, độ phức tạp và cách chia vector.
- **Lời nói:** "Tích vô hướng có độ phức tạp $O(N)$, các cặp phần tử $a_i b_i$ hoàn toàn độc lập và chỉ phụ thuộc ở phép cộng gộp cuối. Nhóm dùng fixture `dp-known` gồm $(1,2,3)$ và $(4,5,6)$ cho kết quả đúng bằng 32 để kiểm chứng."

## Slide 04 — Song song hóa Dot Product & trạng thái A1 (~0:40 | TV2)
- **Mục tiêu:** Giải thích 4 biến thể và minh bạch trạng thái PR #2.
- **Lời nói:** "Với A1, nhóm thiết kế bốn biến thể: tuần tự, critical, atomic và reduction. Mã nguồn và bộ kiểm thử đã được triển khai trên nhánh phát triển PR #2 và đang chờ merge vào `main`. Số liệu benchmark E0 trên cùng máy Rocky Linux hiện ở trạng thái PENDING, nhóm không sử dụng số ước lượng."
- **Câu hỏi có thể gặp:** *Tại sao reduction nhanh hơn atomic?* (Trả lời câu 10–11 trong `DEFENSE_QA_FINAL.md`).

## Slide 05 — Bài toán A2: K-means & SSE (~0:45 | TV2)
- **Mục tiêu:** Trình bày SSE, khoảng cách bình phương và minh họa `km-known`.
- **Lời nói:** "K-means tìm cách cực tiểu hóa tổng bình phương sai số nội cụm SSE. Trong code, nhóm dùng trực tiếp bình phương khoảng cách Euclidean vì hàm căn bậc hai đồng biến, giúp bỏ phép tính `sqrt` đắt đỏ. Bên phải là dữ liệu fixture thật `km-known` gồm 4 điểm: tâm khởi tạo $(0,0)$ và $(10,10)$ hội tụ về $(0,1)$, $(10,11)$ với SSE bằng 4."

## Slide 06 — Thuật toán Lloyd lặp (~0:45 | TV2)
- **Mục tiêu:** Giải thích vòng lặp và chính sách `final_assignment`, tie-breaking, empty cluster.
- **Lời nói:** "Thuật toán Lloyd lặp lại bước gán nhãn và cập nhật tâm đến khi dịch chuyển lớn nhất của các tâm không vượt quá `tol = 1e-4` hoặc chạm `max_iter`. Điểm quan trọng là sau khi kết thúc vòng lặp, nhóm luôn thực hiện thêm một lượt `final_assignment` để nhãn và SSE khớp chính xác với bộ tâm cuối. Phần `seq`, Random và K-means++ hiện chờ hoàn thiện và tích hợp trên `main`."

## Slide 07 — Tại sao cần song song hóa? (~0:40 | TV1)
- **Mục tiêu:** Cho thấy quy mô phép tính trên SIFT10M.
- **Lời nói:** "Với SIFT10M gồm 10 triệu điểm, 128 chiều và 8 cụm, chỉ một vòng gán nhãn đã phải duyệt hơn 10,24 tỷ phép tính chiều; khi hội tụ 377 vòng là gần 3,86 nghìn tỷ lượt tính. Nhóm cũng tránh cấp phát ma trận khoảng cách $N \times K$ và giữ dữ liệu gốc ở dạng `uint8` (1,28 GB) thay vì `double` (10,24 GB)."

## Slide 08 — Thiết kế PCAM (~0:50 | TV1)
- **Mục tiêu:** Trình bày rõ 4 bước của Foster.
- **Lời nói:** "Nhóm áp dụng mô hình PCAM: Partitioning theo điểm dữ liệu $i$ vì mỗi điểm độc lập khi đọc bảng tâm chung; Communication chỉ phát sinh khi cộng dồn `sums` và `counts`; Agglomeration gom 128 điểm mỗi tile và gộp pha gán-cộng dồn; Mapping gán các tile qua `schedule(runtime)` và merge song song theo cụm $K$."

## Slide 09 — Race condition (~0:40 | TV1)
- **Mục tiêu:** Minh họa trực quan lost update.
- **Lời nói:** "Nếu hai luồng cùng gán điểm vào cụm $c$ và cùng tăng `counts[c]` mà không đồng bộ, hiện tượng *lost update* sẽ làm mất lượt đếm và sai tọa độ tâm. Đây là lý do nhóm khảo sát ba hướng đồng bộ: khóa/vùng găng, atomic, và tách bộ đệm riêng."

## Slide 10 — Atomic vs Local Reduction (~0:45 | TV1)
- **Mục tiêu:** So sánh chi phí đồng bộ và bộ nhớ phụ.
- **Lời nói:** "Atomic chỉ tốn bộ nhớ phụ $O(1)$ nhưng phát sinh $N(D+1)$ phép nguyên tử mỗi vòng, gây cache-line bouncing nặng. Ngược lại, các phương pháp bộ đệm riêng chỉ tốn $O(PKD)$ bộ nhớ — với $K=8, D=128, P=8$ chỉ khoảng 64,5 KiB — nhưng loại bỏ hoàn toàn khóa trong vòng lặp nóng."

## Slide 11 — Tổng quan 14 phương pháp (~0:45 | TV1)
- **Mục tiêu:** Giúp hội đồng nắm bức tranh tổng thể qua 4 họ kỹ thuật.
- **Lời nói:** "Nhóm cài đặt và kiểm chứng đủ 14 phương pháp song song chia thành 4 họ: đồng bộ trực tiếp (P01–P04), reduction riêng và persistent team (P05–P08), tối ưu cache/SIMD/blocking/lai ghép (P09–P12), và mô hình thực thi khác bằng `std::thread` và OpenMP tasks (P13–P14)."

## Slide 12 — Kiến trúc P12 Hybrid (~0:55 | TV1)
- **Mục tiêu:** Giải thích luồng xử lý một điểm trong `hybrid.cpp`.
- **Lời nói:** "P12 là ứng viên chính nhờ kết hợp 6 kỹ thuật: tile 128 điểm, đường đọc trực tiếp `uint8 AoS`/`double`, hàm template `closest<T>` có `#pragma omp simd` theo chiều $D$, gộp pha gán-cộng dồn, scratch căn lề 64 byte tái sử dụng qua các vòng, và merge song song theo $K$. Điểm hạn chế là khi $P > K$, bước merge dư luồng và chưa có cắt tỉa khoảng cách kiểu Elkan."

## Slide 13 — Dữ liệu & môi trường (~0:35 | TV1)
- **Mục tiêu:** Nêu rõ cấu hình phần cứng và provenance.
- **Lời nói:** "Thực nghiệm chạy trên máy Rocky Linux CPU-only: Core i9-11900H 8 lõi / 16 luồng, khoảng 30 GiB RAM (giới hạn cgroup 20 GiB, swap 0), GCC 14.4.1. Lưu ý trung thực: benchmark gốc chạy từ working tree trên nền commit `0a26571`, toàn bộ patch và binary hash đều đã lưu snapshot."

## Slide 14 — Phương pháp thực nghiệm (~0:40 | TV1)
- **Mục tiêu:** Chứng minh quy trình đo đáng tin cậy.
- **Lời nói:** "Mỗi cấu hình đều chạy 1 warmup riêng rồi đo 5 lượt (nhóm affinity là 10 lượt), báo cáo median và IQR. Script audit độc lập đã kiểm tra 24/24 SHA-256, 1.769 bản ghi thô và đối chiếu với ba bảng CSV — kết quả 0 lỗi thực thi và 0 sai lệch. Tất cả 289 cấu hình đều dùng tâm cố định là $K$ dòng đầu."

## Slide 15 — So sánh 14 phương pháp R1 (~0:45 | TV1)
- **Mục tiêu:** Nêu bật sự phân hóa rõ ràng giữa các phương pháp.
- **Lời nói:** "Trên cả ba workload R1 tại $P=4$, P12 Hybrid đạt thời gian thấp nhất: 0,911 ms trên `km-small`, 13,271 ms trên `km-medium` và 44,547 ms trên `sift-100k`. Theo trung bình nhân tỷ số so với nhanh nhất, P12 đạt 1,000, kế đến là P09 (2,778) và P06 (2,781)."

## Slide 16 — Chi phí đồng bộ (~0:35 | TV1)
- **Mục tiêu:** Kết nối lý thuyết Slide 10 với số liệu thực tế.
- **Lời nói:** "`[MỞ RỘNG]` Biểu đồ thang log cho thấy rõ các biến thể khóa/atomic chậm hơn rất nhiều trên dữ liệu nhiều chiều `sift-100k`. Bộ đệm riêng giải quyết dứt điểm tranh chấp ở vòng lặp nóng."

## Slide 17 — Strong scaling SIFT10M (~0:50 | TV1)
- **Mục tiêu:** Giải thích runtime và **Internal speedup**.
- **Lời nói:** "Trên SIFT10M cho 1 cập nhật cộng gán nhãn cuối, P12 giảm từ 9.637,8 ms ($P=1$) xuống 2.095,6 ms ($P=8$, tăng tốc nội bộ 4,599×) và 1.656,5 ms ($P=16$, 5,818×). Nhóm nhấn mạnh đây là *internal speedup* so với P12 chạy 1 luồng, không thay thế speedup so với bản tuần tự độc lập."

## Slide 18 — Internal efficiency & SMT (~0:40 | TV1)
- **Mục tiêu:** Lý giải vì sao $P=16$ không đạt 16×.
- **Lời nói:** "Hiệu suất giữ rất tốt ở 2 luồng (92,7%) và 4 luồng (81,1%), giảm còn 57,5% ở 8 lõi vật lý do băng thông bộ nhớ và đồng bộ. Lên 16 luồng SMT, thời gian vẫn giảm nhưng hiệu suất còn 36,36% và IQR tăng vọt từ 43,6 lên 184,6 ms."

## Slide 19 — Ảnh hưởng N và K (~0:35 | TV1)
- **Mục tiêu:** Chỉ ra hai quan sát thú vị về số vòng lặp và P03.
- **Lời nói:** "`[MỞ RỘNG]` Với P12 hội tụ, chi phí mỗi vòng tăng gần tuyến tính theo $N$ nhưng số vòng hội tụ không đơn điệu (SIFT1M cần 497 vòng, SIFT10M chỉ 377 vòng). Khi quét $K$ từ 4 lên 64, P12 tăng 9,27 lần; riêng P03 Atomic ở $K=4$ lại chậm hơn $K=8$, có thể do dồn tranh chấp vào ít cụm hơn."

## Slide 20 — Ablation & Tile size (~0:50 | TV1)
- **Mục tiêu:** Xác định đúng yếu tố tạo khác biệt vượt ngoài nhiễu IQR.
- **Lời nói:** "Khi tắt từng yếu tố một trong P12, chỉ việc bỏ pragma SIMD cho tín hiệu vượt rõ IQR: thời gian tăng từ 58,67 lên 107,84 ms (+83,79%), số lệnh trong lượt `perf` riêng tăng hơn gấp đôi. Với tile size, tile 32 chỉ nhanh hơn 128 khoảng 1,3% — quá nhỏ so với IQR 15 ms nên nhóm giữ mặc định 128."

## Slide 21 — Hội tụ 1M, SSE & Silhouette (~0:40 | TV1)
- **Mục tiêu:** Phân biệt hội tụ đầy đủ và chất lượng cụm thăm dò.
- **Lời nói:** "`[MỞ RỘNG]` Ở bài toán hội tụ đầy đủ trên 1 triệu điểm, P12 nhanh nhất trong 5 phương pháp (7,584 s trên Syn1M và 57,097 s trên SIFT1M). Về Silhouette thăm dò trên mẫu 2.048 điểm, $K=4$ nhỉnh hơn $K=8$ dù SSE của $K=64$ thấp hơn nhiều — chứng tỏ SSE giảm không đồng nghĩa chất lượng cụm tốt hơn."

## Slide 22 — SIFT10M hội tụ đầy đủ (~0:40 | TV1)
- **Mục tiêu:** Đưa ra điểm nhấn quy mô lớn nhất đồ án.
- **Lời nói:** "Trên dữ liệu lớn nhất SIFT10M (10 triệu điểm × 128 chiều), cả 5/5 lượt P12 đều hội tụ tại đúng 377 vòng trong **431,964 giây** (~7,2 phút), IQR chỉ 1,449 giây, Peak RSS khoảng 1,27 GiB. Nhóm phân biệt rõ số 1,811 giây là một update + gán cuối, còn 431,964 giây là toàn bộ quá trình hội tụ."

## Slide 23 (tương ứng Slide 21 deck) — Sequential vs Parallel PENDING (~0:30 | TV2)
- **Mục tiêu:** Giữ trung thực khoa học tuyệt đối.
- **Lời nói:** "Công thức tăng tốc chính thức cần bản tuần tự độc lập không dùng OpenMP. Do mục này đang PENDING trên `main`, nhóm tuyệt đối không lấy P12 chạy 1 luồng thay thế cho $T_{\text{seq}}$ và sẽ cập nhật ngay khi TV2 hoàn tất đối chứng cùng host."

## Slide 24 (tương ứng Slide 22 deck) — Kết luận & hướng phát triển (~0:45 | TV1)
- **Mục tiêu:** Chốt lại đóng góp, hạn chế và mở sang Q&A.
- **Lời nói:** "Tóm lại, nhóm đã hoàn thiện và kiểm chứng 14 phương pháp song song A2 trên dữ liệu tới 10 triệu điểm, đề xuất P12 Hybrid cho các workload đã đo, đồng thời minh bạch đầy đủ các giới hạn và nội dung PENDING chờ TV2/PR #2. Hướng mở rộng tiếp theo là hoàn tất đối chứng tuần tự, thử nghiệm cắt tỉa Elkan/Hamerly, MPI và GPU. Em xin cảm ơn thầy/cô và sẵn sàng trả lời câu hỏi!"
