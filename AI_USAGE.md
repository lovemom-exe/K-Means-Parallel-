# AI_USAGE — Nhóm 89 | K-means song song

> Bản nháp nhật ký bắt đầu ngày 06/12/2026. Mỗi entry cần được sinh viên kiểm tra và cập nhật phần đã sử dụng/chỉnh sửa/kiểm chứng theo thực tế. TV1/TV2 là mã thay cho tên trên repo công khai; mapping giữ nội bộ. Không chứa MSSV, thông tin riêng tư, bí mật hoặc nguyên đề chưa công bố.

## Lịch sử

### AI-20261206-001 — Lập định hướng và kế hoạch project

- Thời gian: 06/12/2026, ICT (UTC+7); giờ chính xác của prompt đầu chưa xác định.
- Người sử dụng: TV1.
- Công cụ/mô hình: ChatGPT (GPT-6.2).
- Mục đích: hiểu yêu cầu học phần, lập kế hoạch chủ đề 6 và đề xuất module phù hợp.
- Prompt hoặc tóm tắt prompt: Lên kế hoạch project K-means song song và gợi ý các phần nên thực hiện.
- Kết quả: ChatGPT đề xuất C++/OpenMP, tuần tự và song song, PCAM, atomic và thread-local reduction, các nhóm thực nghiệm, cấu trúc repo và roadmap. Có đề xuất mở rộng MPI/SIMD/dashboard; không phải yêu cầu bắt buộc.
- Phần đã sử dụng: Chưa xác nhận việc áp dụng; kế hoạch tiếp theo giữ hướng C++/OpenMP và thu hẹp phạm vi cho 2 sinh viên, 3 tuần.
- Chỉnh sửa của nhóm: Chưa ghi nhận; sinh viên bổ sung sau khi duyệt.
- Kiểm chứng: Đã đối chiếu nội dung checklist với tài liệu giảng viên trong cuộc trao đổi; chưa triển khai/test thuật toán, chưa có số liệu thực nghiệm.
- Commit/issue liên quan: Chưa có commit cho nội dung AI hỗ trợ.
- Trạng thái: PROPOSED.

### AI-20261206-002 — Kế hoạch hạ tầng, log và LaTeX cho Codex

- Thời gian: 06/12/2026, khoảng 21:49 ICT (UTC+7), thời điểm yêu cầu.
- Người sử dụng: TV1.
- Công cụ/mô hình: ChatGPT (GPT-6.2), GitHub connector để kiểm tra repo.
- Mục đích: lập kế hoạch 3 tuần đến buổi thuyết trình 28/12/2026; phân định phần agent hỗ trợ và core do nhóm tự viết; thiết kế pipeline benchmark và slide/báo cáo LaTeX cập nhật theo kết quả thật; bắt đầu khai báo AI.
- Prompt hoặc tóm tắt prompt: Tạo file kế hoạch Markdown và prompt cho Codex dựng khung repo, sinh dữ liệu, setup môi trường, hướng dẫn chạy, tạo folder LaTeX và ghi log AI từ phiên này. Hai sinh viên tự code và tối ưu thuật toán. Thông tin định danh thành viên đã được loại khỏi bản giao agent.
- Kết quả: ChatGPT kiểm tra repo công khai, nhánh main chỉ có LICENSE, initial commit `8aace17750cbd0d0933c6055a6e245ad21805d7d`; tạo bản kế hoạch nội bộ, bản kế hoạch giao agent đã bỏ roster, bản nháp AI_USAGE và prompt khởi động. Đề xuất Phase A hạ tầng, Phase B core do sinh viên, Phase C benchmark/báo cáo; không tạo kernel thuật toán, không đo benchmark, không sửa GitHub.
- Phần đã sử dụng: Chờ TV1 tải về và duyệt; chưa xác nhận file đã được đưa vào workspace.
- Chỉnh sửa của nhóm: Chưa ghi nhận; TV1 cập nhật sau khi kiểm tra.
- Kiểm chứng: Checklist dựa trên tài liệu giảng viên; hiện trạng repo đọc qua GitHub. Chưa chạy CMake, generator, LaTeX hay benchmark trên máy nhóm; các command trong kế hoạch là giao diện mục tiêu. Cần Codex audit và sinh viên review/test trước khi xác nhận.
- Commit/issue liên quan: Chưa commit nội dung AI hỗ trợ; SHA trên chỉ là initial commit đã tồn tại, không phải commit của phiên này.
- Trạng thái: PROPOSED.

### AI-20261206-003 — Làm rõ bài chung Dot Product

- Thời gian: 06/12/2026, ICT; giờ chính xác chưa xác định.
- Người sử dụng: TV1.
- Công cụ/mô hình: ChatGPT (GPT-6.2).
- Mục đích: xác định phạm vi A1 và A2, tách dữ liệu và benchmark.
- Prompt hoặc tóm tắt prompt: Hỏi về bài chung tính tích vô hướng hai vector.
- Kết quả: Đề xuất Dot Product tuần tự, critical, atomic, reduction; PCAM, benchmark riêng, cấu trúc tách A1/A2 và prompt bổ sung.
- Phần đã sử dụng: Chưa xác nhận; đưa các đề xuất vào kế hoạch cập nhật.
- Chỉnh sửa của nhóm: Chưa ghi nhận.
- Kiểm chứng: Đối chiếu yêu cầu thầy; chưa chạy thuật toán.
- Commit/issue liên quan: Chưa có.
- Trạng thái: PROPOSED.

### AI-20261206-004 — Dataset catalog và chuẩn bị bootstrap

- Thời gian: 06/12/2026, khoảng 22:53 ICT (thời điểm yêu cầu).
- Người sử dụng: TV1.
- Công cụ/mô hình: ChatGPT (GPT-6.2), web tra cứu UCI.
- Mục đích: chọn tối thiểu ba kích thước dữ liệu cho mỗi bài, đề xuất ba dataset công khai, chuẩn bị agent tải/sinh dữ liệu.
- Prompt hoặc tóm tắt prompt: Gợi ý ít nhất ba data theo yêu cầu giảng viên để chuẩn bị tối nay trước khi commit Git.
- Kết quả: catalog synthetic cho cả hai bài, Iris/Pendigits/Covertype, cập nhật kế hoạch và log; đề xuất float64 thống nhất contract, phân phối và seed; hướng dẫn tải, manifest, gitignore và kiểm thử.
- Phần đã sử dụng: Chờ TV1 duyệt và chạy Codex.
- Chỉnh sửa của nhóm: Chưa ghi nhận.
- Kiểm chứng: Đối chiếu số mẫu/số đặc trưng từ UCI và yêu cầu tối thiểu ba kích thước; chưa tải dataset, chưa sinh dữ liệu, chưa kiểm thử trên máy nhóm, chưa có benchmark.
- Commit/issue liên quan: Chưa có; bổ sung SHA thật sau khi commit.
- Trạng thái: PROPOSED.

### AI-20261206-005 — Bàn giao đa agent và phân công nhóm

- Thời gian: 06/12/2026, ICT; giờ chính xác chưa xác định.
- Người sử dụng: TV1.
- Công cụ/mô hình: ChatGPT (GPT-6.2), web đối chiếu nguồn UCI.
- Mục đích: đóng gói kế hoạch, quy tắc dùng chung cho Codex/Claude Code/Antigravity, phân công hai sinh viên, catalog dữ liệu và prompt khởi động.
- Prompt hoặc tóm tắt prompt: bàn giao toàn bộ file cần đặt vào repo, nguồn dataset, môi trường hoặc hướng dẫn để agent cài, prompt cuối; hỗ trợ nhiều coding agent và công việc của TV2.
- Kết quả: bộ bootstrap Markdown/ZIP, bổ sung quy tắc nhiều agent, task board và handoff; ba nguồn UCI chính thức được đối chiếu. Không triển khai core hoặc sửa GitHub.
- Phần đã sử dụng: Chưa xác nhận; TV1/TV2 duyệt trước khi dùng.
- Chỉnh sửa của nhóm: Chưa ghi nhận.
- Kiểm chứng: Kiểm tra file và danh mục ZIP ở phiên ChatGPT; chưa setup máy nhóm, tải/sinh dữ liệu, build, test hoặc benchmark.
- Commit/issue liên quan: Chưa có.
- Trạng thái: PROPOSED.

### AI-20261206-006 — Bổ sung tài liệu bắt buộc và cổng tái lập

- Thời gian: 06/12/2026 ICT; giờ chính xác chưa được xác minh.
- Người sử dụng: TV1.
- Công cụ/mô hình: ChatGPT (GPT-6.2).
- Mục đích: rà soát bộ bootstrap theo yêu cầu B.1/B.2 của giảng viên, bổ sung CONTRIBUTIONS và README tái lập ngay từ đầu.
- Prompt hoặc tóm tắt prompt: xử lý lại gói bàn giao vì thiếu file contribution và README hướng dẫn tái lập được giảng viên lưu ý.
- Kết quả: ZIP V2 gồm các mẫu tài liệu bắt buộc, WORKLOG, THIRD_PARTY, .gitignore, ma trận R01–R12 và RUNBOOK; cập nhật quy tắc/prompt, kế hoạch, task board, handoff.
- Phần đã sử dụng: Chờ nhóm duyệt, chưa xác nhận đã đưa vào repo.
- Chỉnh sửa của nhóm: Chưa ghi nhận.
- Kiểm chứng: Đối chiếu yêu cầu đã trích từ đề; kiểm tra danh mục ZIP và sự tồn tại của các file trong môi trường tạo tài liệu. Chưa chạy setup, build, clean clone, tải dữ liệu hoặc benchmark trên máy nhóm.
- Commit/issue liên quan: Pending, bổ sung SHA thật sau khi nhóm commit.
- Trạng thái: PROPOSED.

### AI-20261206-007 — Codex triển khai và kiểm chứng hạ tầng Phase A V2

- Thời gian: bắt đầu 06/12/2026 23:37:56 ICT theo audit đầu phiên.
- Session: `codex-tv1-20261206-233756-ict`.
- Người sử dụng: TV1.
- Công cụ/mô hình: Codex (GPT-6; biến thể cụ thể chưa xác định), shell/CMake/pytest và web để đối chiếu UCI, CTAN, giấy phép.
- Mục đích và yêu cầu: thực hiện INFRA-00..07 theo BOOTSTRAP_PROMPT V2, có bằng chứng tái lập và bàn giao A1/A2.
- Kết quả: khung C++/CLI, setup local, generator/downloader, test, schema/benchmark/statistics/LaTeX và tài liệu. Hai core chỉ có placeholder exit 78.
- Phần đã sử dụng: thư mục root của working tree chứa phần hạ tầng đề xuất; TV1 chưa xác nhận dùng trong bản nộp.
- Chỉnh sửa của nhóm: chưa ghi nhận chỉnh sửa trên phần hạ tầng Codex sau phiên này. LICENSE đổi xuống dòng trước phiên và đã được bảo toàn.
- Kiểm chứng: setup 0, configure/build 0, 2 CTest và 13 pytest exit 0, 22 manifest qua verify 0, dry-run 39/63 exit 0. CLI/runner pending exit 78, summary/plot/publication từ chối exit 2. Hai PDF compile exit 0. Xem [RUNBOOK](docs/RUNBOOK.md) và [log phiên](docs/ai_logs/codex-tv1-20261206-233756-ict.md).
- Commit/issue liên quan: chưa commit, chưa có SHA cho phần hạ tầng; base `8aace17750cb`.
- Trạng thái: VERIFIED cho infra đã kiểm thử bởi Codex; TV1/TV2 review pending, correctness và benchmark thật SKIP.

## Mẫu entry tiếp theo (điền theo phiên thực tế)

### AI-YYYYMMDD-NNN
- Thời gian:
- Người sử dụng:
- Công cụ/mô hình:
- Mục đích:
- Prompt hoặc tóm tắt prompt:
- Kết quả:
- Phần đã sử dụng:
- Chỉnh sửa của nhóm:
- Kiểm chứng:
- Commit/issue liên quan:
- Trạng thái:

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp. Nhóm phải hiểu các dòng mã đã sử dụng, kiểm thử và rà soát race condition, deadlock, sai số, rò rỉ tài nguyên theo phạm vi áp dụng. Không sử dụng AI để tạo số liệu, biểu đồ, log hoặc trích dẫn giả; không che giấu việc sử dụng AI.
