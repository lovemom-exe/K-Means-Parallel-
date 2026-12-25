# Phiên `antigravity-tv2-20261222-211034-ict`

- **Ngày giờ:** 22/12/2026 20:22–21:11 ICT (+07:00).
- **Thành viên:** TV2.
- **Công cụ / model hiển thị:** Antigravity (Gemini Helium (High)).
- **Branch / base SHA:** `feature/sequential-and-dot-product`, base `febfabaec810c9294c0e0fe17868d5592be7e39e` (sạch trước khi chỉnh sửa tài liệu).
- **Task ID & phạm vi file:** Chuẩn bị hợp đồng thiết kế cho `H-02` (và định hướng `H-05`). Chỉ cập nhật tài liệu: `docs/DESIGN.md`, `AI_USAGE.md`, `WORKLOG.md`, `TASKS.md`, `CONTRIBUTIONS.md`, `docs/HANDOFF.md` và file log này. Không sửa code thuật toán hay file C++/Python/CMake.
- **Mục đích & tóm tắt yêu cầu:**
  1. Lượt 1 (read-only): TV2 yêu cầu đọc `docs/DESIGN.md` và `include/group89/core.hpp`, phân tích, so sánh ưu/nhược điểm và khuyến nghị 7 hạng mục thiết kế trước khi triển khai K-means tuần tự (`H-02`), kèm checklist tự chọn.
  2. Lượt 2: TV2 đồng ý ghi các phương án khuyến nghị vào các file Markdown tương ứng, commit và push với thông điệp đúng mẫu.
- **Kết quả & phần được dùng / bị loại:**
  - Đối chiếu thực tế với `docs/DESIGN.md` (`v1`/`v1.1`), `include/group89/core.hpp`, `src/kmeans/main.cpp`, `src/kmeans/core.cpp`, `src/kmeans/parallel/lloyd.cpp`, `src/kmeans/parallel/common/iteration.hpp`, `src/kmeans/parallel/assignment.cpp`, `src/kmeans/parallel/local_reduction.cpp`.
  - Đã ghi hợp đồng thiết kế `v1.2` vào `docs/DESIGN.md` (giữ nguyên toàn bộ lịch sử `v1`, `v1.1`, `Rocky K89-D/E`).
  - Phương án được TV2 chấp nhận ghi nhận: squared Euclidean + lowest-index tie, empty cluster unchanged, max Euclidean displacement `<= tol` (`max_iter=100`, `tol=1e-4`, `--fixed-iterations`), `double` + `size_t` + không cấp phát `N×K` + hỗ trợ `input.storage`, ưu tiên `--initial-centers` / `random` không lặp / `kmeans++` `D(x)²` với `std::mt19937_64(seed)`, `inertia_trace` sau update + luôn chạy `final_assignment`, bao chứa timer như `v1.1` và cấu trúc `seq` fused 1-pass (`accumulation_ms = 0`).
  - Phương án bị loại được ghi rõ trong `docs/DESIGN.md` (có `sqrt`, `float32`, farthest-point/RNG cho cụm rỗng, `ΔSSE`, ma trận `N×K`, 2-pass `seq`).
- **Sửa đổi của thành viên & điều đang chờ:** TV2 duyệt trực tiếp lựa chọn khuyến nghị và yêu cầu ghi/commit/push; **TV1 cross-review `v1.2` và thống nhất writer duy nhất cho `src/kmeans/core.cpp` đang chờ**.
- **Kiểm chứng:** Chỉ chỉnh sửa Markdown (không sửa code C++/Python); sẽ chạy `git diff --check`, `git status --short --branch` và kiểm tra kết quả `git commit`/`git push` thực tế. Build/test thuật toán K-means: **SKIP** (`seq` vẫn `NOT_IMPLEMENTED`).
- **Commit / PR:** Pending khi ghi log (sẽ được commit ngay trên `feature/sequential-and-dot-product`, không merge `main`; kết quả push phụ thuộc lỗi chứng chỉ HTTPS đã biết trên máy TV2).
- **Bàn giao & blocker:** TV2 bắt đầu triển khai `H-02` sau khi thống nhất phạm vi file với TV1; TV1 cross-review `docs/DESIGN.md v1.2`.
