# Kịch bản Demo Offline — Nhóm 89 (Ngày bảo vệ 26/12/2026)

> Không chỉnh sửa thuật toán để phục vụ demo. Không chạy benchmark SIFT10M 7 phút trực tiếp trước hội đồng. Chuẩn bị sẵn bản build Release và dữ liệu cục bộ trước buổi tổng duyệt 25/12/2026.

## DEMO 1 — Dot Product với fixture `dp-known`
- **Mục đích:** Kiểm chứng bài toán A1 trả kết quả đúng biết trước (`32`).
- **Điều kiện:** Thực hiện trên bản checkout đã merge PR #2 (hoặc demo trên nhánh PR #2 nếu hội đồng yêu cầu).
- **Lệnh:**
```bash
build/dot_product \
  --left data/dot_product/samples/dp-known/left.csv \
  --right data/dot_product/samples/dp-known/right.csv \
  --format csv --n 3 --variant seq --threads 1
```
- **Output mong đợi:** JSON `status: "OK"`, `"result": 32`, `exit 0`.
- **Trạng thái hiện tại (21/12/2026):** `src/dot_product/core.cpp` trên `main` còn trả exit 78; implementation và test đã có trên **PR #2** (`feature/sequential-and-dot-product`).
- **Thời lượng:** ~30 giây.
- **Dự phòng:** Nếu chưa merge PR #2, hiển thị kết quả test trong PR #2 log (`antigravity-tv2-20261219-001213-ict.md`).

## DEMO 2 — K-means P12 Hybrid trên fixture `km-known`
- **Mục đích:** Minh họa trực tiếp output JSON, nhãn, tâm cụm và `SSE = 4` khớp tính tay.
- **Điều kiện:** Binary `build/kmeans` đã biên dịch Release.
- **Lệnh:**
```bash
build/kmeans \
  --input data/kmeans/samples/km-known/points.csv --format csv \
  --n 4 --d 2 --k 2 --variant hybrid --threads 2 \
  --initial-centers data/kmeans/samples/km-known/centers.csv \
  --centers-format csv --max-iter 100 --tol 0.0001 --emit-solution yes
```
  *(Lưu ý: kiểm tra tên tệp tâm trong `data/kmeans/samples/km-known/` trước buổi bảo vệ — có thể là `initial_centers.csv` hoặc `centers.csv`, hoặc tạo tạm từ 2 dòng `(0,0)` và `(10,10)`.)*
- **Output mong đợi:** `status: "OK"`, `labels: [0, 0, 1, 1]`, `centroids: [0, 1, 10, 11]`, `inertia: 4.0`.
- **Giải thích:** Nhấn mạnh `tie-breaking` (chọn chỉ số cụm nhỏ nhất), `final_assignment` chạy lại trên tâm cuối để nhãn khớp tuyệt đối với SSE.
- **Thời lượng:** ~45 giây.

## DEMO 3 — Replay cấu hình thực nghiệm thật `rocky89-a/213` (`km-small`)
- **Mục đích:** Chứng minh khả năng tái lập chính xác từ `results/kmeans/verified/`.
- **Lệnh:**
```bash
python3 scripts/fetch_all_data.py --only km-small
python3 scripts/replay_case.py rocky89-a/213
```
- **Output mong đợi:** `N=10000`, `D=32`, `K=8`, `threads=4`, `iterations=32`, `SSE ≈ 1044820.4802503822` (có thể chênh vài ULP tùy CPU/compiler). Thời gian chạy trên máy khác chỉ dùng đối chiếu thứ tự, không dùng để thay số đo Rocky Linux.
- **Thời lượng:** ~1 phút.
- **Dự phòng:** Lưu sẵn output JSON chụp màn hình từ lượt kiểm thử rehearsal ngày 25/12/2026.

## DEMO 4 — Sequential vs Parallel (`PENDING`)
- **Trạng thái:** **PENDING** chờ TV2 triển khai `run_kmeans(variant="seq")` và merge vào `main`.
- **Tuyệt đối KHÔNG** chạy `hybrid --threads 1` để giả làm sequential baseline.

## DEMO 5 — Trình diễn quy mô lớn SIFT10M (offline bằng chứng)
- **Mục đích:** Trình bày kết quả 10 triệu điểm × 128 chiều mà không bắt hội đồng chờ 7 phút.
- **Thao tác:** Mở Slide 20 và Phụ lục A3/A4, cộng thêm kiểm tra checksum trực tiếp trong 2 giây:
```bash
cd results/kmeans/verified && sha256sum -c SHA256SUMS | tail -n 10
```
- **Điểm nhấn:** 24/24 file khớp SHA-256; SIFT10M P12 hội tụ 377 vòng trong **431,964 s** (IQR 1,449 s), so với 1 update + final **1.811,3 ms** (`rocky89-a`) và **1.656,5 ms** ở P=16 (`phase-k/scale`).
- **Thời lượng:** ~45 giây.

## Lỗi thường gặp & xử lý nhanh
1. **Thiếu `km-small` khi không có mạng:** tải/sinh sẵn trước ngày 25/12 bằng `scripts/fetch_all_data.py --only km-small`.
2. **Exit code 78 (`NOT_IMPLEMENTED`):** xảy ra nếu quên truyền `--initial-centers` hoặc gọi `--variant seq` trên bản chưa có TV2.
3. **Exit code 2 (`ERROR`):** sai `--format`, sai `--n/--d/--k` hoặc sai đường dẫn file.
