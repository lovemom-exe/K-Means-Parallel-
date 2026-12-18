# Handoff — Group 89

## Lịch sử trước Phase A — bootstrap pending

- Date: 06/12/2026; group 89; presentation 28/12/2026.
- Prior observed remote: main, initial commit with LICENSE (recheck actual local/remote state).
- Current branch/SHA/dirty state: unknown; first agent audits.
- Active task: INFRA-00..07, not yet claimed/executed.
- Core: not implemented or inspected in current workspace. Human-owned.
- Actual setup/tests/downloads/benchmark: none verified by this handoff.
- Next: read shared rules and plan, audit repo and environment, claim bootstrap task, complete verified infra tasks only, hand back to TV1/TV2.
- At each session end append actual session ID, user code, tool/model, branch/SHA, tasks/files, commands and exit codes, PASS/FAIL/SKIP, blockers, next owner and handoff. Preserve other sessions and link AI_USAGE entry; do not overwrite human work.

## V2 documentation handoff
The package now includes the required contribution ledger, README and runbook, worklog, license/source register, requirement traceability, PCAM/design/experiment templates and initial .gitignore. These are real files but not proof of completed implementation. All infra tasks remain pending until verified on the group workspace. Next agent must preserve earlier entries, fill actual commands and evidence, and report R01–R12 status.

## 06/12/2026 ICT — Phase A, phiên codex-tv1-20261206-233756-ict

- Người dùng TV1, Codex (GPT-6; biến thể hiển thị cụ thể chưa xác định).
  Một phiên giữ INFRA-00..07, không có agent khác ghi đồng thời.
- `main` và HEAD của remote cùng base `8aace17750cbd0d0933c6055a6e245ad21805d7d`.
  Khi bắt đầu có LICENSE đổi LF → CRLF và bộ V2 local. Giữ nguyên cả hai;
  làm việc trên bản sao V2 ở root vì root chưa có các file tương ứng.
  `GROUP89_BOOTSTRAP_V2/` được ignore để tránh stage trùng. Chưa commit/push/merge.
- Build, test hạ tầng, ba cỡ mỗi bài, bộ sweep, ba UCI, dry-run và hai PDF đã kiểm tra.
  Chi tiết lệnh và exit ở [RUNBOOK](RUNBOOK.md); dữ liệu và hash ở
  [manifest](../data/manifests/phase-a.json). Cả hai core trả exit 78.
  Tài liệu đã có cổng thống kê và pin kết quả; hiện chưa có benchmark thật,
  correctness core hoặc pin LaTeX từ run thật.
- C++/Python và thiết kế CLI là đề xuất để hai thành viên duyệt.
  Kiểm tra chính sách hội tụ, tie, cụm rỗng, timer và sai số trong
  [DESIGN](DESIGN.md) trước khi sửa core. Quy định một người viết một file tại
  một thời điểm áp dụng cho `src/kmeans/core.cpp` giữa TV1 và TV2.
- Xem [REQUIREMENTS](REQUIREMENTS.md) để hoàn thiện R01–R12. Chưa xác nhận ngày giao
  đề hoặc lịch sử hai tài khoản riêng. Hai bản PDF Phase A chỉ dùng mã TV1/TV2.

### Chủ việc tiếp theo

| Chủ việc đề xuất | Task và vùng ghi | Cổng kế tiếp |
|---|---|---|
| TV1 | Review diff Phase A và thống nhất với TV2; H-03 ở `docs/{DESIGN,PCAM}.md`; sau H-02 thực hiện H-04 trên phần K-means OpenMP của TV1 | API/PCAM có ngày và reviewer, atomic/local qua test cùng tâm đầu; E-02 sau H-06 |
| TV2 | H-01 trong `src/dot_product/`; H-02/H-05 phần tuần tự/initializer trong `src/kmeans/`; viết test trong `tests/correctness/` | Bốn fixture A1, biết đáp án A2, sai số và edge cases; E-01 sau H-06 |
| TV1 + TV2 | H-06 review chéo, correctness/công cụ phân tích và pilot; D-01/D-02 update ghi chú, clean clone, PDF/roster và tổng duyệt | Gắn run ID, SHA, reviewer; dùng Git riêng; thuyết trình 28/12/2026 |

### Một quy trình cho Codex, Claude Code và Antigravity

Mở root của workspace được giao. Dùng lời nhắc chung sau với task ID thật:

> Đọc AGENTS.md, PROJECT_PLAN_AGENT.md, TASKS.md, AI_USAGE.md, WORKLOG.md, README.md,
> THIRD_PARTY.md, docs/REQUIREMENTS.md, docs/RUNBOOK.md và mục mới nhất docs/HANDOFF.md.
> Audit Git, xác nhận task ID, branch/worktree, phạm vi file và người đang giữ task.
> Chỉ hỗ trợ hạ tầng, giải thích hoặc review theo quyền trong AGENTS.md.
> Chạy lệnh phù hợp và ghi exit thực tế. Cập nhật AI_USAGE, WORKLOG, TASKS, HANDOFF
> trước khi bàn giao.

Mỗi session tạo ID duy nhất `<tool>-<tv>-<yyyymmdd>-<hhmmss>-<tz>`. Phiên chạy
song song dùng worktree riêng, file khác nhau, ghi `docs/ai_logs/<session-id>.md`.
Khi nhóm hợp nhất thông tin, tích hợp tuần tự vào AI_USAGE và lấy ID trống kế tiếp.
Viết review, phần được dùng và chỉnh sửa của người thật khi đã có chứng cứ.
Mẫu nằm trong [ai_logs](ai_logs/README.md). TV1/TV2 duyệt việc nộp và tự thực hiện Git.

### Review Git

Patch review `build/phase-a-review.patch` chỉ gồm nội dung Phase A đề xuất.
TV1 xem file mới/chỉnh, đối chiếu exit trong RUNBOOK, giữ LICENSE CRLF ngoài phạm vi commit.
Thông điệp đề xuất `chore: bootstrap group 89 Phase A infrastructure`.
Bổ sung nội dung commit: `AI-assisted infrastructure, evidence in AI-20261206-007.`

## 19/12/2026 ICT — Kiểm chứng A1 dot_product (H-01), phiên antigravity-tv2-20261219-001213-ict

- Người dùng TV2, công cụ Antigravity (Gemini Helium).
- Branch `feature/sequential-and-dot-product` (đã đồng bộ với `origin/feature/sequential-and-dot-product`):
  - Core `dot_product` (`run_dot_product` + 4 biến thể `seq`/`critical`/`atomic`/`reduction`): commit `8c0d419`.
  - Bộ test kiểm chứng `tests/correctness/test_dot_product.py` + đăng ký CTest `dot_product_correctness` trong `CMakeLists.txt` + log [antigravity-tv2-20261219-001213-ict.md](ai_logs/antigravity-tv2-20261219-001213-ict.md): commit `466d47d`.
- Core `src/kmeans/core.cpp` vẫn là placeholder `NOT_IMPLEMENTED`; chưa viết test thuật toán K-means.
- **Lệnh chạy test (Windows PowerShell — lưu ý `PATH`)**:
  Do `build/` được cấu hình với `C:/Strawberry/c/bin/c++.exe` (MinGW-W64 GCC 13.2.0) còn `D:\Anaconda\Library\mingw-w64\bin` đứng trước trong `PATH` mặc định, chạy trực tiếp `build\dot_product.exe` sẽ lỗi DLL exit `-1073741511` (`0xC0000139`, `STATUS_ENTRYPOINT_NOT_FOUND`). Cần ưu tiên `C:\Strawberry\c\bin` đầu `PATH`:
  ```powershell
  $env:PATH = "C:\Strawberry\c\bin;$env:PATH"
  cmake --build --preset release --parallel
  ctest --preset release --output-on-failure
  ```
  Hoặc chạy riêng test Python:
  ```powershell
  $env:PATH = "C:\Strawberry\c\bin;$env:PATH"
  python tests/correctness/test_dot_product.py --binary build/dot_product.exe
  ```
- **Kết quả kiểm chứng đã chạy**:
  - `cmake --build --preset release --parallel`: **PASS** (exit `0`).
  - `ctest --preset release --output-on-failure`: **PASS**, 3/3 (`openmp_two_threads` 0.11s, `io_and_cli` 1.10s, `dot_product_correctness` 8.80s; tổng `10.08s`, exit `0`).
  - `python -m pytest -v tests/correctness/test_dot_product.py` (với `GROUP89_DOT_PRODUCT_BIN`): **PASS**, 7/7 (`8.65s`, exit `0`).
  - Linux/WSL2 và TSan với `libgomp`: **SKIP** (máy Windows hiện chưa cài WSL2).
- **Bước tiếp theo**:
  1. TV2 review diff `466d47d` và `8c0d419`, tích hợp các log `docs/ai_logs/*-tv2-*.md` tuần tự vào `AI_USAGE.md`, quyết định chuyển `H-01` sang `DONE`.
  2. Chạy lại correctness test và đo chính thức `E-01` trên cùng một máy Linux/WSL2 ổn định (ghi nhận giới hạn TSan với `libgomp` nếu chạy race check).
  3. Phối hợp với TV1 thực hiện `H-03` (PCAM/contract review) và `H-06` (review chéo, correctness tổng thể).
