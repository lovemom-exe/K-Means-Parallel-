# AI-20261224-002 — H-05 (`kmeans++`) — `antigravity-tv2-20261224-091600-ict`

- **Thời gian:** 24/12/2026 09:14–09:17 ICT (+07:00)
- **Người sử dụng:** TV2 (chủ sở hữu `H-05`; đang chờ TV1/TV2 ký xác nhận cross-review cuối)
- **Công cụ / mô hình:** Antigravity (Gemini Helium (High))
- **Branch / base SHA / trạng thái:** `feature/final-integration` (tracking `origin/feature/final-integration [ahead 1]`), HEAD `ebe8a25` (sạch đầu phiên; chứa tổ tiên `61a3dc2`, `8b3d777`, `c79b8c4`; bản H-02 doc đã nằm trong commit `ebe8a25`)
- **Task ID / phạm vi file:** `H-05` (chỉ đọc mã C++, test và `CMakeLists.txt` để audit & cross-review; cập nhật `TASKS.md`, `CONTRIBUTIONS.md`, `docs/DESIGN.md`, `AI_USAGE.md`, `WORKLOG.md`, `docs/HANDOFF.md` và thêm file log này). Không sửa file C++, `CMakeLists.txt` hay `tests/correctness/test_sequential_kmeans.cpp`.
- **Mục đích và tóm tắt yêu cầu:** Audit & cross-review `H-05` (`init_kmeans_pp_centers` và kiểm tra hội tụ) theo 10 hạng mục (a)–(j) đối chiếu `docs/DESIGN.md v1.2` (§3, §5); chạy lại kiểm chứng standalone trên Windows MinGW; đồng bộ tài liệu `H-05` dựa trên bằng chứng thật (`61a3dc2`, `8b3d777`, 14/14 test, trạng thái E6 và giới hạn Linux/Windows), giữ nguyên lịch sử và phần `H-02`.
- **Kết quả chính:**
  - Hoàn thành audit (a)–(j) không phát hiện lỗi chặn correctness trong `init_kmeans_pp_centers` và nhánh `options.init == "kmeans++"` của `run_sequential_kmeans`.
  - Xác nhận: validation đầu vào & chống tràn `size_t` (`N*D`, `K*D`), chọn tâm đầu đều bằng `std::mt19937_64(seed)` + nhánh `K == 1` trả ngay, cập nhật tăng dần `min_dist_sq` dài `N` (không `N×K`, bộ nhớ phụ $O(N + K·D)$), roulette wheel tỉ lệ $D(x)^2$ kèm `last_positive_idx` & `!(min_dist_sq[i] > 0.0)`, nhánh suy biến `sum_dist_sq == 0` thoát sớm bằng `remaining` + partial Fisher–Yates, tách lỗi non-finite đầu vào (`std::invalid_argument`) vs tràn `+inf` (`std::runtime_error`), ưu tiên tuyệt đối `--initial-centers` > `"kmeans++"`, hỗ trợ `input.storage` (`contiguous_u8` fast-path + non-contiguous qua `storage.value()`, lazy `isfinite`), và wiring dùng chung trong `src/kmeans/core.cpp` + `src/kmeans/parallel/lloyd.cpp`.
  - Ghi nhận khoảng trống kiểm thử đề xuất (chưa sửa file test do chưa có xác nhận người dùng):
    1. `u8` AoS/SoA/`nan_test` đi trực tiếp qua `init_kmeans_pp_centers` và `run_sequential_kmeans(init="kmeans++")`.
    2. Tràn `+inf` trong `d2` và trong `sum_dist_sq` ném `std::runtime_error`.
    3. Underflow / trọng số rất nhỏ (vd. khoảng cách khiến `d2` underflow về `0.0` và rơi vào nhánh suy biến an toàn).
    4. Kiểm tra định hướng xác suất tỉ lệ $D(x)^2$ qua nhiều seed (điểm xa có tần suất chọn áp đảo).
    5. Mở rộng `test_invalid_arguments` gọi trực tiếp `init_kmeans_pp_centers` (shape/overflow/`storage` bất biến).
    6. Replay hội tụ đa vòng trên dataset nhiều cụm với `init="kmeans++"` và **benchmark E6 chính thức** (`random` vs `kmeans++`, `>=5` seed ghép cặp, `seq`/`local`/`hybrid`): chưa có raw/summary E6 chính thức trong repo (`results/kmeans/` chỉ có `verified`).
  - Ghi nhận lỗi nhỏ không chặn (không tự sửa C++):
    1. `include/group89/sequential.hpp` (950 bytes, dòng 28) và `src/kmeans/sequential/sequential.cpp` (20746 bytes, dòng 535) thiếu newline cuối tệp (`ends_with_nl=False`).
    2. `src/kmeans/parallel/lloyd.cpp:21` thiếu kiểm tra `(x.storage->contiguous_u8 && !x.storage->u8)` khi truyền `--initial-centers` ngoài.
    3. Storage không liên tục kiểm tra `std::isfinite` theo kiểu lazy khi đọc từng điểm thay vì eager.
    4. `find_nearest_center` (`sequential.cpp:315-330`) và `iteration.hpp` cùng bỏ qua cụm `+inf` nếu có cụm hữu hạn (lưu ý `H-06`).
    5. `CMakeLists.txt:82-84` (`sequential_test`) chưa khai báo tường minh `-Wall -Wextra -Wpedantic` và compile lại `sequential.cpp`.
    6. Ghi chú số học: `d2` underflow về `0.0` khiến `cur_min == 0.0` và rơi vào nhánh suy biến đều (an toàn, không crash); khác biệt tiềm ẩn của `std::uniform_*_distribution` giữa `libstdc++`/`libc++`/MSVC STL đã được chú thích trong code và `DESIGN.md v1.2 §5`.
- **Phần được dùng / bị loại / chỉnh sửa của nhóm:** Dùng làm biên bản cross-review (a)–(j), bằng chứng test Windows MinGW mới và đồng bộ tài liệu `H-05`. Không sửa code thuật toán hay file test. Chờ TV1/TV2 ký duyệt, quyết định bổ sung unit test biên, quyết định chạy E6 trên Linux và xử lý 2 EOF newline.
- **Lệnh kiểm chứng và exit code:**
  - `git status -sb; git branch -a; git log -n 10 --oneline; git show --stat 61a3dc2 8b3d777 c79b8c4` → exit `0` (HEAD `ebe8a25`, branch `feature/final-integration`).
  - `git merge-base --is-ancestor 61a3dc2 HEAD` / `8b3d777 HEAD` / `c79b8c4 HEAD` → exit `0` cả ba.
  - `g++ --version` (`C:\Strawberry\c\bin` đầu `PATH`) → exit `0` (MinGW-W64 GCC `13.2.0`).
  - Python kiểm tra EOF newline trên 8 file liên quan `H-05` → exit `0` (`sequential.hpp` và `sequential.cpp` `ends_with_nl=False`; 6 file còn lại `True`).
  - `g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude tests/correctness/test_sequential_kmeans.cpp src/kmeans/sequential/sequential.cpp src/common/input.cpp -o "$env:TEMP\test_sequential_kmeans.exe"` → **PASS**, exit `0` (0 warning).
  - `& "$env:TEMP\test_sequential_kmeans.exe"` → **PASS**, exit `0` (**14/14 passed**; gồm `pp_centers`, `pp_zero_weight`, `pp_override_and_stop`, `pp_end_to_end`).
  - `wsl --list --quiet` → exit `1` (WSL chưa cài trên host Windows). Linux `cmake --build build-release`, `ctest`, `check_final_cli.py`, và build target `kmeans` tổng thể trên Windows (`storage.cpp:6` dùng `<sys/mman.h>`): **SKIP**.
  - Bằng chứng Linux Rocky lịch sử (CTest 6/6, CLI 27/27) chỉ được tham chiếu tại `docs/FINAL_INTEGRATION.md`, không chạy lại trong phiên này.
  - `git diff --check` → xem báo cáo kết thúc phiên.
- **Reviewer / Commit / PR:** Reviewer TV1/TV2 **PENDING**. Không tự commit, push, merge hay đổi Git identity.
- **Bàn giao & việc tiếp theo:** TV1/TV2 ký duyệt `H-02`/`H-05` (`v1.2`), quyết định cho phép bổ sung unit test biên `H-05` vào `test_sequential_kmeans.cpp`, quyết định chạy benchmark `E6` chính thức trên Linux, ký cross-review `H-06`, xử lý 2 EOF newline nếu muốn, và cập nhật slide/LaTeX.
