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
