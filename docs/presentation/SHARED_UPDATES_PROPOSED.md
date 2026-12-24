# Đề xuất cập nhật cho các file dùng chung (KHÔNG tự sửa trong phiên K89-DOCS-FINAL-V1)

Để tránh xung đột với **Hermes Agent** (đang xử lý PR #2 trên Rocky Linux) và **TV2**, phiên này chỉ đề xuất các nội dung cập nhật sau. TV1 rà soát và tự tích hợp khi thuận tiện:

## 1. `README.md`
- Cập nhật ngày bảo vệ thống nhất: **26/12/2026** (thay cho mốc lịch sử 28/12/2026 ở phần đầu).
- Thêm mục nhỏ liên kết tới bộ tài liệu V1:
  - `docs/presentation/README.md`
  - `docs/presentation/PENDING_TV2.md`
  - `docs/presentation/DEMO_RUNBOOK.md`
  - Lệnh build: `bash scripts/presentation/build_documents.sh`

## 2. `AI_USAGE.md`
- Ghi thêm 1 mục nhật ký mới tham chiếu session log `docs/ai_logs/antigravity-tv1-20261221-docs-v1.md`:
  - Nhiệm vụ: kiểm chứng lại `results/kmeans/verified/`, xây dựng script sinh 19 biểu đồ + 11 bảng + 49 macro, soạn thảo Beamer HUST slides V1, báo cáo A4 tiếng Việt V1, speaker notes, 40 câu hỏi phản biện và demo runbook.
  - Phần người thật cần review: kiểm tra lại toàn bộ số liệu, câu hỏi phản biện, lời thuyết trình, và ký xác nhận cuối.

## 3. `TASKS.md` / `WORKLOG.md` / `docs/HANDOFF.md`
- Ghi nhận hoàn thành bản thảo V1 tài liệu (`K89-DOCS-FINAL-V1`) tại nhánh làm việc docs riêng, chưa commit/push, không đụng `src/`, `include/`, hoặc dữ liệu benchmark gốc.
- Liên kết tới `docs/presentation/PENDING_TV2.md` để TV2 theo dõi các mục cần bàn giao trước ngày rehearsal 25/12/2026.

## 4. `CONTRIBUTIONS.md`
- Chờ TV1 và TV2 xác nhận đóng góp thực tế sau khi merge PR #2 và hoàn tất phần sequential/initializer.
