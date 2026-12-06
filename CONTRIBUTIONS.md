# CONTRIBUTIONS — Nhóm 89

Ngày khởi tạo tài liệu: 06/12/2026. Ngày thuyết trình: 28/12/2026.

Mục đích: mô tả đóng góp **thực tế** của mỗi thành viên theo yêu cầu học phần, phân biệt với kế hoạch và phần AI hỗ trợ. TV1/TV2 là mã thành viên; ánh xạ tên, STT, MSSV được giữ offline và điền bằng tay trong bản nộp thầy. Không tự suy đoán hoặc ghi công trạng chưa làm.

## 1. Phân công dự kiến — cần hai thành viên xác nhận

| Thành viên | Phạm vi đề xuất | Task ID | Trạng thái |
|---|---|---|---|
| TV1 | PCAM/contract review, OpenMP K-means atomic/local, benchmark K-means, quản lý infra | H-03/H-04/E-02 | Chờ xác nhận |
| TV2 | Dot Product, K-means tuần tự, random/K-means++, benchmark Dot Product | H-01/H-02/H-05/E-01 | Chờ xác nhận |
| TV1 + TV2 | Cross-review, correctness, tối ưu, báo cáo, slide, tổng duyệt | H-06/D-01/D-02 | Chờ xác nhận |

## 2. Đóng góp thực tế (chỉ điền khi có bằng chứng)

Chưa có đóng góp triển khai nào được xác minh trong workspace của nhóm tại thời điểm tạo mẫu. AI hỗ trợ lập kế hoạch đã ghi trong AI_USAGE.md; không quy toàn bộ mã AI tạo thành công sức tự lập trình của sinh viên.

| Ngày/giờ | Thành viên | Task | Việc thực tế đã làm / file | Commit SHA hoặc PR/issue | Kiểm thử/review và người thực hiện | AI_USAGE ID/phần AI hỗ trợ | Trạng thái |
|---|---|---|---|---|---|---|---|
| — | — | — | Chưa ghi nhận | — | — | — | PENDING |

Mỗi task có nhiều commit thì liệt kê SHA hoặc liên kết PR có danh sách commit. Nếu chưa commit, ghi pending và bổ sung SHA thật sau khi commit; không bịa SHA. Review, viết test, thiết kế, phân tích số liệu và viết tài liệu đều được ghi nhận nếu có bằng chứng. Không đếm số commit thay cho chất lượng đóng góp.

## 3. Xác nhận cuối kỳ

| Thành viên | Phần tự thực hiện | Phần AI hỗ trợ đã kiểm chứng | Phần review cho bạn | Bằng chứng | Xác nhận |
|---|---|---|---|---|---|
| TV1 | Pending | Pending | Pending | Pending | Chưa |
| TV2 | Pending | Pending | Pending | Pending | Chưa |

Cả hai xác nhận nội dung trước khi nộp, chịu trách nhiệm với code, số liệu, nguồn và báo cáo. Dùng tài khoản Git riêng, không đổi author/giả mạo lịch sử. Bản nộp thầy thêm tên và MSSV offline, không đưa roster vào AI/public repo.

## 4. Bằng chứng phiên Phase A

| Ngày | Người hoặc công cụ | Việc thực tế có bằng chứng | Kiểm tra và review | Commit |
|---|---|---|---|---|
| 06/12/2026 ICT | TV1 | Xác nhận vai trò TV1, cung cấp bộ V2 và giao phạm vi Phase A cho Codex | Scope theo yêu cầu trong phiên; nghiệm thu hạ tầng và review mã của TV1 chờ thực hiện | Chưa commit |
| 06/12/2026 ICT | Codex hỗ trợ TV1 | Tạo build/data/test/benchmark/LaTeX và cập nhật tài liệu; chỉ có placeholder thuật toán | Codex chạy setup, snapshot, build, 2 CTest, 13 pytest, data và PDF. [RUNBOOK](docs/RUNBOOK.md) | AI-20261206-007; chưa commit |
| 06/12/2026 ICT | TV2 | Chưa có việc triển khai hay review được xác nhận trong phiên này | Các task H-01/H-02/H-05 là phân công dự kiến | Chờ SHA thật |

Hai thành viên ghi chính xác phần tự viết, phần AI hỗ trợ đã duyệt, lệnh test
đã tự chạy và SHA khi có bằng chứng. Nhật ký trên không xác nhận danh tính Git
hoặc review thay cho từng thành viên.
