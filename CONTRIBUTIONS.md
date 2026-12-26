# CONTRIBUTIONS — Nhóm 89

Ngày khởi tạo tài liệu: 06/12/2026. Ngày bảo vệ: 26/12/2026. Hạn nội bộ: 24/12/2026.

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

## 5. Cập nhật khung thuyết trình HUST

| Ngày | Người hoặc công cụ | Việc thực tế | Kiểm tra và review | Commit |
|---|---|---|---|---|
| 07/12/2026 ICT | TV1 | Đưa bundle theme HUST vào workspace và giao dùng theme cho thuyết trình | Bundle hiện diện trên nhánh làm việc; giấy phép tái phân phối chờ xác nhận | Pending |
| 07/12/2026 ICT | Codex hỗ trợ TV1 | D-01-HUST, chuyển khung slide nhóm 89 sang theme đã cung cấp | Codex build và kiểm tra PDF 16 trang, xác nhận hai khung kết quả pending. TV1 review pending | AI-20261207-001; pending |

## 6. Danh sách thành viên nội bộ

| Ngày | Người hoặc công cụ | Việc thực tế | Kiểm tra | Commit |
|---|---|---|---|---|
| 07/12/2026 ICT | TV1 | Cung cấp thông tin của hai thành viên để lập danh sách dùng trong bản nộp riêng | Danh sách đã ghi trong vùng offline; hai thành viên đối chiếu trước khi nộp | Pending |
| 07/12/2026 ICT | Codex hỗ trợ TV1 | D-01-ROSTER, lưu danh sách offline và nối vào bản PDF riêng | Kiểm tra hai bìa PDF riêng và hai PDF công khai | AI-20261207-002; pending |

## Parallel scope amendment and implementation — 12/12/2026

| Contributor | Actual action | Verification / review | Commit |
|---|---|---|---|
| Lead member | Explicitly authorized Codex to implement lead-owned Parallel K-means and retained review/final responsibility | Instruction in session; code review not yet recorded | Pending |
| Codex | P01–P11/P13/P14 prototypes, common contract, storage/download tools and independent correctness tests | Actual commands in RUNBOOK; student review pending | AI-20261212-001; pending |
| Teammate | No new contribution verified during this session; Dot Product, sequential and official initializers preserved | No completion claimed | Pending |

These are AI implementation contributions, not student manual programming.
Hybrid, streaming, complete tournament and final report remain planned work.

## Rocky · 13/12/2026 · AI-20261213-001

TV1 supplied scope, technical requirements, budget and approval boundaries. Hermes
assisted with migration, review of 13 methods, code for hybrid/streaming, tests,
measurements, chart and documentation. No manual authorship or acceptance by TV1
is inferred. No work attributed to TV2 in this session; sequential, initializers
and Dot Product remain with TV2. Human verification and commit references pending.

## 13/12/2026 · Phase K, TV1 · conditional approval

TV1 requested independent validation and selected P12 only as a candidate. Hermes
provided local audit, supplementary experiments, control flags in hybrid.cpp,
correctness probes and Vietnamese learning materials. No external coding worker;
no student authorship or human verification inferred from this automation. TV2 keeps
sequential, initializers, Dot Product. Review, publication and commits pending.

### Phase K checkpoint 02 · TV1
AI assistance additionally included perf extraction, CPU-mask chart, matched P8
repeat and checked comparison tables. Human interpretation and review still pending.

## 14/12/2026 ICT · TV1 · K03, AI-20261214-001

TV1 conditionally selected P12 for additional evaluation, not as final winner.
Hermes assisted with independent evidence verification, reproducibility checks,
Vietnamese explanations and the checkpoint archive. The existing long job remains
responsible for outstanding measurements. No student contribution is inferred from
AI work. TV2 still owns Sequential, Dot Product and official initialization. Human
code review, design justification, attribution review and publication are pending.

## DATA-SHARE-01 · 14/12/2026 · TV1

TV1 set the release requirements, privacy limits, candidate method and conditional Git scope. Hermes assisted with K04 evidence verification, fixture and dataset packaging, code for downloading/replaying inputs, AI disclosure, release checks, Vietnamese instructions and draft LaTeX. This does not claim manual implementation or final review by TV1. TV2 owns the unfinished sequential algorithm, Dot Product and official initializers. Neither student’s final authorship review is assumed.

## K89-DOCS-01 · 25/12/2026

TV1 giao phạm vi và tiêu chí nghiệm thu. Codex thực hiện kiểm thử và thay đổi
hạ tầng LaTeX trong nhật ký phiên. TV1 và TV2 còn phải duyệt quyền phân phối,
số liệu, bố cục và bản cuối. Không quy phần tự động cho sinh viên tự thực hiện.

## K89-DOCS-01B · 25/12/2026

TV1 chọn phương án tách FRC và duyệt commit, push nhánh tài liệu. Codex
chuẩn hóa xuống dòng CSV, kiểm tra index và cập nhật hướng dẫn. TV1 sẽ
tự chuyển archive sang Rocky. Chưa ghi nhận nghiệm thu trên Rocky.

### K89-DOCS-03 · 25/12/2026
Actual: TV1 specified the flow; Hermes prepared and checked compact V2 slides.
Planned: both students review claims and rehearse.

### K89-DOCS-04/05 · 25/12/2026
TV1 specified and accepted the revised slide sequence. Hermes authored the E1 tables and transcript. Rehearsal by TV1/TV2 still planned.

### K89-HUST-01 · 26/12/2026
TV1 authorized FRC publication. Hermes packaged and checked the deck; student review remains separate.
