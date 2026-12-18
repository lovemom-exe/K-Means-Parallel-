# antigravity-tv2-20261219-001213-ict

- Thời gian: 19/12/2026 00:08:37–00:12:13 ICT (+07:00), người dùng TV2, công cụ Antigravity (Gemini Helium (High)).
- Branch `feature/sequential-and-dot-product`, base `8c0d419`, working tree sạch đầu phiên, task `H-01` (kiểm chứng A1 `dot_product`).
- Phạm vi file: tạo mới `tests/correctness/test_dot_product.py`, thêm đăng ký CTest `dot_product_correctness` trong `CMakeLists.txt` (giữ nguyên `openmp_two_threads` và `io_and_cli`), tạo log phiên này. Không sửa `src/dot_product/core.cpp`, `src/kmeans/core.cpp`, hoặc bất kỳ file core/test K-means nào. Không commit/push/merge.
- Yêu cầu (Input): TV2 yêu cầu viết bộ test kiểm chứng A1 (`dot_product`) dùng 4 fixture tracked từ `manifest.json`, các trường hợp biên/số học (`N` không chia hết số luồng, cancellation, `N=10000` trên cả `csv` và `f64le`), kiểm tra hợp đồng JSON `OK`, hợp đồng lỗi exit `2` / `ERROR`, đặt `OMP_DYNAMIC=FALSE`, chạy được trên cả Linux/WSL2 lẫn Windows.
- Kết quả (Output):
  - `tests/correctness/test_dot_product.py` (chỉ dùng Python stdlib + `unittest`, tương thích trực tiếp CLI `--binary`, biến môi trường `GROUP89_DOT_PRODUCT_BIN`, CTest và `pytest`).
  - Không chép kernel dot product vào helper; dùng cấu trúc vector có công thức giải tích đóng (`PERIOD_LEFT`/`PERIOD_RIGHT`, cặp lũy thừa 2 `±2^36`, cặp `±1e8` + phần dư `42.5`) và đối chiếu chéo `critical`/`atomic`/`reduction` với `seq` bằng `atol`/`rtol` tường minh.
  - Đăng ký `dot_product_correctness` vào CTest trong `CMakeLists.txt` với `ENVIRONMENT "OMP_DYNAMIC=FALSE"`.
- Kiểm chứng & trạng thái (chạy thật trên Windows, MinGW-W64 GCC 13.2.0 từ `C:\Strawberry\c\bin`, Python 3.13.9):
  - Build Release `cmake --build --preset release --parallel`: PASS (exit `0`).
  - Chạy `.\build\dot_product.exe` không ưu tiên `C:\Strawberry\c\bin` trên `PATH`: FAIL (exit `-1073741511` / `0xC0000139` `STATUS_ENTRYPOINT_NOT_FOUND` do xung đột DLL MinGW/OpenMP với `D:\Anaconda\Library\mingw-w64\bin` đứng trước trong `PATH`).
  - `python tests/correctness/test_dot_product.py --binary build/dot_product.exe` (với `C:\Strawberry\c\bin` đầu `PATH`): PASS, 7/7 test trong `9.483s` (exit `0`).
  - `cmake --build --preset release --parallel` + `ctest --preset release --output-on-failure` (với `C:\Strawberry\c\bin` đầu `PATH`): PASS, 3/3 test (`openmp_two_threads` 0.11s, `io_and_cli` 1.10s, `dot_product_correctness` 8.80s; tổng `10.08s`, exit `0`).
  - `python -m pytest -v tests/correctness/test_dot_product.py` (với `C:\Strawberry\c\bin` đầu `PATH` và `GROUP89_DOT_PRODUCT_BIN`): PASS, 7/7 test trong `8.65s` (exit `0`).
  - WSL2/Linux và TSan với `libgomp`: SKIP (máy Windows hiện tại chưa cài WSL2 distro).
  - Test K-means: SKIP (ngoài phạm vi, `src/kmeans/core.cpp` đang là placeholder `NOT_IMPLEMENTED`).
- Phần đang chờ & blocker: Chưa commit; chờ TV2 review diff, tích hợp entry mới vào `AI_USAGE.md`, cập nhật `WORKLOG.md`, `TASKS.md`, `docs/HANDOFF.md`. Xung đột DLL MinGW trên Windows cần được lưu ý trong hướng dẫn chạy (`C:\Strawberry\c\bin` phải đứng trước `D:\Anaconda\Library\mingw-w64\bin` trên `PATH`).
- Bàn giao: TV2 (kiểm tra diff, quyết định commit, sau đó chạy xác minh lại trên Linux/WSL2 nếu dùng để benchmark/TSan; chuẩn bị H-02/H-05 và phối hợp H-03/H-06 với TV1).
