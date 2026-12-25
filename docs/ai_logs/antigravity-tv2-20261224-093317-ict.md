# AI-20261224-004 — E-01 — `antigravity-tv2-20261224-093317-ict`

- **Thời gian:** 24/12/2026 09:30–09:35 ICT (+07:00)
- **Người sử dụng:** TV2 (chủ sở hữu `E-01`)
- **Công cụ / mô hình:** Antigravity (Gemini)
- **Branch / base SHA / trạng thái:** `feature/final-integration` (tracking `origin/feature/final-integration`), HEAD `d533476a5e29bd14db3db39c71cf7899153d3140` (working tree **sạch** lúc bắt đầu phiên, `git diff --check` exit `0`).
- **Task ID / phạm vi file:** `E-01` (Dot Product benchmark E0 và phân tích kết quả). Chỉ cập nhật tài liệu quản lý/bàn giao: `docs/ai_logs/antigravity-tv2-20261224-093317-ict.md`, `AI_USAGE.md`, `WORKLOG.md`, `TASKS.md`, `CONTRIBUTIONS.md`, `docs/HANDOFF.md`. **Không** sửa code thuật toán (`src/dot_product/core.cpp`, `src/kmeans/*`), không chạm cấu hình/kết quả A2 (`configs/kmeans.json`, `results/kmeans/*`), không tự vá runner (`scripts/*`), không tạo raw/summary/figure/notes giả.
- **Mục đích và tóm tắt yêu cầu:** Đọc ngữ cảnh & kiểm tra cổng clean checkout, audit môi trường Windows/Linux, build target `dot_product`, chạy `tests/correctness/test_dot_product.py`, kiểm tra khả năng chạy sạch của `scripts/benchmark.py` / `scripts/final_matrix.py` trước khi sinh dữ liệu chuẩn A1 và chạy benchmark chính thức E0; dừng và báo blocker nếu runner gặp phụ thuộc POSIX thay vì tự vá hoặc đo không chuẩn.
- **Kết quả chính:**
  - **Cổng clean checkout (Bước 1):** PASS — HEAD `d533476` trên `feature/final-integration` sạch trước khi cập nhật log.
  - **Audit môi trường (Bước 3):**
    - OS: Microsoft Windows 11 Home Single Language (`10.0.26300`, 64-bit); **WSL2 chưa cài** (`wsl --list --quiet` exit `1`).
    - CPU: `13th Gen Intel(R) Core(TM) i7-13620H`, 10 nhân vật lý, 16 luồng logic, `MaxClockSpeed 2400 MHz`.
    - RAM: `16,857,817,088` bytes (~15.70 GiB); khả dụng lúc đo ~4.61 GiB.
    - Toolchain: MinGW-W64 GCC `13.2.0` (`C:\Strawberry\c\bin\g++.exe`), CMake `3.29.2`, Python `3.13.9` (Anaconda base, chưa có `.venv`; `psutil 7.0.0`, `numpy 2.3.5`, `matplotlib 3.10.0`).
  - **Build & correctness A1 (Bước 3):**
    - Build riêng target `dot_product` (`cmake --build --preset release --target dot_product --parallel` với `C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`), cờ biên dịch `-O3 -DNDEBUG -std=c++17 -Wall -Wextra -Wpedantic -fopenmp` (lưu ý preset `release` chưa gắn `-ffp-contract=off` như lệnh Linux chính thức trong `docs/FINAL_INTEGRATION.md`).
    - Chạy `python tests/correctness/test_dot_product.py --binary build/dot_product.exe` (`OMP_DYNAMIC=FALSE`): **PASS 7/7** (`9.444s`, exit `0`; không xảy ra dao động `timing_ms.compute == 0` ở lần chạy này).
  - **Kiểm tra cổng runner trên Windows (Bước 3 — PHÁT HIỆN BLOCKER, DỪNG THEO CHỈ THỊ):**
    1. `scripts/final_matrix.py --study E0`: **FAIL** (exit `1`) — `ModuleNotFoundError: No module named 'fcntl'` tại dòng 4; ngoài ra còn phụ thuộc cứng `/usr/bin/time` (dòng 151), `os.getloadavg()` / `os.sched_getaffinity(0)` (dòng 51–52, 279), `start_new_session`/`os.killpg` (dòng 153–158), đường dẫn binary không có `.exe` (dòng 117, 290).
    2. `scripts/capture_env.py`: **FAIL** (exit `1`) — `AttributeError: module 'os' has no attribute 'getloadavg'` tại dòng 107 (`except OSError` không bắt `AttributeError` trên Windows); tiếp theo dòng 114 gọi `platform.freedesktop_os_release()` (chỉ có trên Linux), dòng 77–88 gọi `build / target` thiếu `.exe`, `ldd` và `env`.
    3. `scripts/benchmark.py`:
       - Kiểm tra đọc tĩnh xác nhận không chạy được sạch trên Windows: dòng 187–189 yêu cầu `build/dot_product` (thiếu `.exe`), dòng 191 gọi `capture_env.capture(...)` (lỗi như mục 2), và Windows không có `os.sched_getaffinity(0)` để kiểm soát affinity chuẩn.
       - Khi thử `configs/dot_product_smoke.json` (`--dry-run` và probe ghi ra `$env:TEMP`): **FAIL** (exit `2`) — `ERROR: size or checksum mismatch` trên `data/dot_product/samples/dp-known/left.csv` do `git config core.autocrlf = true` trên Windows chuyển LF→CRLF (`b'1\r\n2\r\n3\r\n'`, 9 bytes thay vì 6 bytes; chuẩn hóa về LF khớp đúng SHA-256 `14c5e74c...` trong manifest).
  - **Bước 4 & Bước 5 (sinh dữ liệu E0, đo benchmark chính thức, `summarize.py`, `plot_results.py`, `notes/<run-id>.md`):** **BLOCKED / SKIP** theo đúng yêu cầu của TV2 (dừng báo blocker, không tự vá runner và không chạy số đo không chuẩn).
- **Phần được dùng / bị loại / chỉnh sửa của nhóm:** Toàn bộ kết quả kiểm tra và ghi nhận blocker là thực tế trong phiên; không sửa code thuật toán hay runner.
- **Lệnh kiểm chứng và exit code:**
  - `git status -sb`, `git rev-parse HEAD`, `git diff --check` → **PASS** (exit `0`, clean tree `d533476`).
  - Audit OS/CPU/RAM/WSL/toolchain → `wsl --list --quiet` exit `1` (chưa cài WSL2); `g++ --version` exit `0` (`13.2.0`); `python --version` exit `0` (`3.13.9`).
  - `cmake --build --preset release --target dot_product --parallel` (`C:\Strawberry\c\bin` đầu `PATH`) → **PASS** (exit `0`).
  - `python tests/correctness/test_dot_product.py --binary build/dot_product.exe` (`OMP_DYNAMIC=FALSE`) → **PASS 7/7** (`9.444s`, exit `0`).
  - `python scripts/final_matrix.py --study E0` → **FAIL** (exit `1`, `ModuleNotFoundError: No module named 'fcntl'`).
  - `python scripts/capture_env.py --output "$env:TEMP\e0_env_check.json" --build-dir build --host-alias win-check` → **FAIL** (exit `1`, `AttributeError: module 'os' has no attribute 'getloadavg'`).
  - `python scripts/benchmark.py --config configs/dot_product_smoke.json --dry-run` → **FAIL** (exit `2`, CRLF checksum mismatch trên `dp-known/left.csv`).
  - `python scripts/benchmark.py --config configs/dot_product_smoke.json --run-id win-probe-check --results-root "$env:TEMP\e0_bench_probe" --build-dir build` → **FAIL** (exit `2`, cùng lỗi CRLF checksum mismatch trước khi vào `run()`).
  - Python kiểm tra byte/SHA-256 `data/dot_product/samples/dp-known/left.csv` & `git config --get core.autocrlf` → **PASS** (exit `0`, xác nhận `core.autocrlf=true`, LF-normalized SHA khớp `manifest.json`).
  - Sinh dữ liệu `dp-small`/`dp-medium`/`dp-large`, chạy benchmark E0, `summarize.py`, `plot_results.py`, tạo `results/dot_product/notes/<run-id>.md`: **SKIP / BLOCKED**.
  - `git diff --check` cuối phiên → kiểm tra sau khi ghi xong tài liệu.
- **Reviewer / Commit / PR:** Chờ TV2 xem báo cáo blocker và quyết định phương án thực thi `E-01`. Chưa commit, push hay merge.
- **Bàn giao & việc tiếp theo:** TV2 chọn một trong hai hướng: (1) chạy `E-01` trên máy Linux/Rocky ổn định (khuyến nghị, đồng nhất giao thức `final_matrix.py` / `benchmark.py` và tránh giới hạn Windows/hybrid P+E core/không affinity), hoặc (2) cài WSL2 (Ubuntu) trên máy Windows này để chạy sạch chuẩn Linux, hoặc (3) phê duyệt riêng một task hạ tầng vá tương thích Windows cho `capture_env.py` + `benchmark.py` (chỉ nếu TV2 chấp nhận đo E0 trên Windows có ghi rõ giới hạn affinity/CRLF).
