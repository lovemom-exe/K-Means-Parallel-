# WORKLOG — Technical development history

## 06/12/2026 — Khởi tạo bộ bàn giao tài liệu
- Người yêu cầu: TV1; AI hỗ trợ: ChatGPT; liên kết AI_USAGE.md, entry 001–006.
- Đã chuẩn bị kế hoạch, catalog dữ liệu, task board, quy tắc multi-agent, mẫu README/CONTRIBUTIONS/requirements/runbook và các log.
- Chưa xác minh cài đặt, tải dataset, build, core, benchmark hoặc commit trong workspace sinh viên. Các task INFRA chưa được nghiệm thu.

## Mẫu phiên (append, không xóa lịch sử)
- Date/time + timezone:
- Session ID / TV1 hoặc TV2 / tool-model (nếu có):
- Branch / base SHA / dirty state:
- Task ID và phạm vi file:
- Thay đổi thực tế:
- Lệnh kiểm tra + exit code / PASS-FAIL-SKIP:
- Blocker và cách xử lý:
- AI_USAGE ID / CONTRIBUTIONS entry nếu có:
- Commit/PR (pending nếu chưa commit):
- Bàn giao và next owner:

## 06/12/2026 ICT — Bootstrap Phase A V2

- Session `codex-tv1-20261206-233756-ict`, bắt đầu 23:37:56 ICT, TV1/Codex
  (GPT-6, biến thể chưa xác định). Claim INFRA-00..07. Xem AI-20261206-007 và
  mục 4 của CONTRIBUTIONS.
- Git `main`, base `8aace17750cbd0d0933c6055a6e245ad21805d7d`, remote HEAD
  cùng base. Giữ đổi xuống dòng của LICENSE và bộ V2 gốc; đưa bản làm việc
  lên root. Không đổi history hoặc stage vào index làm việc.
- Cài 25 dependency pin vào venv, TeX Live project-local, xác minh compiler,
  OpenMP và font. Thử tlmgr bằng đường dẫn tương đối exit 1; sửa PATH tuyệt đối.
  Lần kế tiếp exit 1 vì package l3backend đã tích hợp trong bộ mới; script
  bỏ tên đó và cài được XeLaTeX/latexmk/Beamer với exit 0.
- Tạo fixture/manifest/generator và tải UCI ID 53/81/31. Sinh ba cỡ mỗi bài và
  sweeps, check finite/shape/hash và repeat seed. XLarge theo nhu cầu.
- [RUNBOOK](docs/RUNBOOK.md) ghi đầy đủ lệnh/exit. Smoke A1/A2 trả 78, duplicate
  run ID và công cụ dùng raw pending trả 2 theo kỳ vọng. CTest 2/2, pytest 12/12,
  dry-run 39/63, dữ liệu và hai PDF đều PASS. Chẩn đoán local ở
  `build/phase-a.log` và `build/phase-a.*/`. Kết quả thật và test core SKIP.
- Bàn giao TV1 review commit, H-03 rồi H-04; TV2 H-01/H-02/H-05; cùng
  review H-06, benchmark E-01/E-02 và nghiệm thu R01–R12. [HANDOFF](docs/HANDOFF.md)
- Một lượt tải độc lập bị UCI ngắt Covertype giữa chừng (downloader exit 1 tại thời
  điểm đó). Snapshot khác tải đủ và khớp toàn bộ 22 manifest với workspace.
  Bổ sung retry khi lỗi HTTP đọc nguồn và một pytest hồi quy cho stream bị ngắt.
- Review patch bằng index tạm: `git diff --cached --check` và
  `git apply --reverse --check build/phase-a-review.patch` exit 0.
  Rà mẫu secret/email/đường dẫn riêng và file lớn trong nội dung đề xuất.
  LICENSE, dữ liệu lớn, venv, TeX Live cài local và PDF build nằm ngoài patch.
- Kiểm tra cuối 23:57 ICT: workspace và snapshot độc lập chạy QA exit 0,
  2/2 CTest, 13/13 pytest, 22/22 manifest khớp giữa hai workspace.
  Lượt tải thêm tại snapshot đầu bị ngắt exit 143 khi đọc Covertype.
  [RUNBOOK](docs/RUNBOOK.md) lưu các log local và phạm vi tái lập.

## 19/12/2026 ICT — Kiểm chứng A1 dot_product (H-01)

- Session `antigravity-tv2-20261219-001213-ict`, 00:08:37–00:12:13 ICT (+07:00),
  TV2 / Antigravity (Gemini Helium).
- Branch `feature/sequential-and-dot-product`, base `8c0d419` (đã có core
  `run_dot_product`), sau phiên đã commit và push tại `466d47d`
  (`test: add dot_product correctness and contract tests`).
- Task `H-01`, phạm vi file: thêm `tests/correctness/test_dot_product.py` và
  đăng ký CTest `dot_product_correctness` trong `CMakeLists.txt` (giữ nguyên
  `openmp_two_threads`, `io_and_cli`). Không sửa core hay test K-means.
- Thay đổi thực tế: bộ test Python stdlib (`unittest`, hỗ trợ `--binary`,
  `GROUP89_DOT_PRODUCT_BIN`, CTest và `pytest`) kiểm tra 4 fixture tracked từ
  `manifest.json`, `N` không chia hết số luồng (`1, 3, 5, 7, 1003`), cancellation
  (lũy thừa 2 `±2^36` và thập phân `±1e8`), dữ liệu lớn `N=10000` trên cả `csv`
  và `f64le`, đối chiếu chéo với `seq` bằng `atol`/`rtol` tường minh, hợp đồng
  JSON `OK` (`docs/DESIGN.md`) và 19 case lỗi exit `2` / `ERROR`; luôn đặt
  `OMP_DYNAMIC=FALSE`.
- Lệnh kiểm tra thật (Windows, MinGW-W64 GCC 13.2.0 `C:\Strawberry\c\bin`,
  Python 3.13.9, `pytest 8.4.2`):
  - `.\build\dot_product.exe` không ưu tiên `C:\Strawberry\c\bin` trong `PATH`:
    **FAIL**, exit `-1073741511` (`0xC0000139`, `STATUS_ENTRYPOINT_NOT_FOUND`
    do xung đột DLL MinGW/OpenMP với `D:\Anaconda\Library\mingw-w64\bin`).
  - `cmake --build --preset release --parallel`: **PASS**, exit `0`.
  - `python tests/correctness/test_dot_product.py --binary build/dot_product.exe`
    (ưu tiên `C:\Strawberry\c\bin` đầu `PATH`): **PASS**, 7/7 test (`9.483s`), exit `0`.
  - `ctest --preset release --output-on-failure` (ưu tiên `C:\Strawberry\c\bin`
    đầu `PATH`): **PASS**, 3/3 test (`openmp_two_threads` 0.11s, `io_and_cli`
    1.10s, `dot_product_correctness` 8.80s; tổng `10.08s`), exit `0`.
  - `python -m pytest -v tests/correctness/test_dot_product.py` (ưu tiên
    `C:\Strawberry\c\bin` đầu `PATH` + `GROUP89_DOT_PRODUCT_BIN`): **PASS**,
    7/7 test (`8.65s`), exit `0`.
  - WSL2/Linux và TSan với `libgomp`: **SKIP** (máy Windows chưa cài WSL2).
  - Test thuật toán K-means: **SKIP** (core vẫn là placeholder `NOT_IMPLEMENTED`).
- Blocker & xử lý: xung đột DLL trên Windows được khắc phục khi chạy bằng cách
  đặt `C:\Strawberry\c\bin` lên đầu `PATH`.
- Log AI: [antigravity-tv2-20261219-001213-ict.md](docs/ai_logs/antigravity-tv2-20261219-001213-ict.md)
  (chờ tích hợp tuần tự vào `AI_USAGE.md`).
- Commit/PR: `466d47d` (đã push lên `origin/feature/sequential-and-dot-product`);
  core `dot_product` ở `8c0d419`.
- Bàn giao & next owner: TV2 review kết quả `H-01`, tích hợp `AI_USAGE.md`, quyết
  định kiểm chứng thêm trên Linux/WSL2 cho `E-01` và phối hợp TV1 ở `H-03`/`H-06`.
