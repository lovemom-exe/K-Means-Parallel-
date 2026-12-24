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
| 18/12/2026 20:18–23:38 ICT | TV2 | H-01 | Triển khai `dot_seq`, `dot_critical`, `dot_atomic`, `dot_reduction` trong `src/dot_product/core.cpp` | `d1cbf1b`, `ef38967`, `790607f`, `90ffbf4` | Kiểm chứng tích hợp qua `466d47d` (Windows Release CTest 3/3 PASS trên `954f2d8`); cross-review TV1 chờ ở `H-06` | `dot_atomic`/`dot_reduction`: không dùng AI; `dot_seq` (`AI-20261218-001`, gợi ý `std::ptrdiff_t`); `dot_critical` (`AI-20261218-002`, sửa `int& threads_actual` và format) | DONE |
| 18–19/12/2026 ICT | TV2 | H-01 | Hoàn thiện `run_dot_product` (`src/dot_product/core.cpp`), bộ test `tests/correctness/test_dot_product.py` và đăng ký CTest `dot_product_correctness` trong `CMakeLists.txt` | `8c0d419`, `466d47d`, `954f2d8` | Windows Release (MinGW GCC 13.2.0, `C:\Strawberry\c\bin` đầu `PATH`): 3/3 CTest PASS (`10.55s`, exit `0`) trên `954f2d8`; sau đồng bộ `94fe6a0` các kiểm tra số học/cancellation/N=10000/19 error case PASS, 2–3 subtest `n=1..3 seq` dao động `timing_ms.compute == 0`; Linux/WSL2 & TSan: SKIP | `AI-20261218-003` (`run_dot_product`, TV2 nêu yêu cầu, AI viết & chuẩn hóa); `AI-20261219-001` (bộ test & CTest, TV2 nêu yêu cầu, AI viết) | DONE |
| 22/12/2026 ICT | TV2 | H-01 | Đồng bộ nhánh `feature/sequential-and-dot-product` lên `94fe6a0`, tích hợp tuần tự 4 log TV2 vào `AI_USAGE.md`, cập nhật `TASKS.md`, `CONTRIBUTIONS.md`, `WORKLOG.md`, `docs/HANDOFF.md` và bàn giao `H-02`/`E-01` | `febfaba` (chưa merge `main`) | Rà soát diff H-01, chạy lại build/CTest trên Windows (`954f2d8` và `94fe6a0`) | `AI-20261222-001` (hỗ trợ đồng bộ tài liệu, kiểm tra và rà soát) | DONE |
| 22/12/2026 ICT | TV2 | H-02 | Chốt 7 hạng mục thiết kế và ghi hợp đồng `docs/DESIGN.md v1.2` cho K-means tuần tự (`seq`) và initializer (`random`/`kmeans++`), cập nhật nhật ký dự án | `08416f3` (chưa merge `main`) | Đối chiếu `core.hpp` và code song song `v1.1` (TV1 cross-review pending; chưa triển khai code `H-02`) | `AI-20261222-002` (phân tích so sánh phương án, khuyến nghị và soạn thảo tài liệu) | DONE (design doc) |
| 22/12/2026 ICT | TV2 | H-02 | Bước 1 khung `seq`: tạo `include/group89/sequential.hpp` và `src/kmeans/sequential/sequential.cpp` (`point_at` hỗ trợ 2 nguồn, validation `v1.2`, placeholder P2–P3); cập nhật nhật ký | `c9764e4` (chưa merge `main`) | Compile-check `sequential.cpp` với `-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic` (MinGW GCC): **PASS** (exit `0`, 0 warning); build/CTest toàn `kmeans`: **SKIP** | `AI-20261222-003` (tạo khung header/validation/placeholder và cập nhật tài liệu) | DONE (step 1) |
| 22/12/2026 ICT | TV2 | H-02 | Bước 2–3 `seq`: TV2 tự triển khai `init_random_centers` (Sparse Partial Fisher–Yates $O(k)$ với `std::mt19937_64(seed)`) và vòng lặp Lloyd tuần tự fused 1-pass (`inertia_trace`, `final_assignment`, `timing_ms`, nhánh `kmeans++` trả `std::nullopt`) trong `src/kmeans/sequential/sequential.cpp` | `052bc32` (chưa merge `main`) | AI review 2 lượt + compile-check `-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic` (MinGW GCC): **PASS** (exit `0`, 0 warning); đã qua bộ unit test `tests/correctness/test_sequential_kmeans.cpp` 11/11 **PASS** | `AI-20261222-004` (từ chối tự code thuật toán theo `AGENTS.md`; chỉ hướng dẫn thiết kế, review 5 gợi ý tinh chỉnh và cập nhật nhật ký) | DONE (core seq) |
| 23/12/2026 ICT | TV2 | H-02 | Bộ unit test correctness C++17 độc lập `tests/correctness/test_sequential_kmeans.cpp` (11 nhóm test ban đầu; sau tích hợp `8b3d777` mở rộng thành 14 nhóm test bao phủ cả `H-05`) | `e8ddf95`, `8b3d777` (chưa merge `main`) | Windows MinGW GCC `13.2.0`: `e8ddf95` **11/11 PASS**; kiểm tra lại trên `c79b8c4` (có `8b3d777`) **14/14 PASS** (exit `0`, 0 warning). Linux/WSL2: **SKIP** ở phiên Windows | `AI-20261223-001` (viết harness 11 test gốc); `8b3d777` (mở rộng 14 test & nối CMake/core); không gán công AI thành code tự viết | DONE (TV2 duyệt 24/12/2026; TV1 cross-review ở `H-06`) |
| 24/12/2026 ICT | TV2 + Antigravity (hỗ trợ review) | H-02 | Cross-review kỹ thuật (a)–(i) đối chiếu `docs/DESIGN.md v1.2` với `sequential.hpp`, `sequential.cpp`, `core.cpp`, `parallel/lloyd.cpp`, `test_sequential_kmeans.cpp`, `CMakeLists.txt`; chạy lại test standalone Windows; đồng bộ tài liệu đóng `H-02` | `c79b8c4`, `ebe8a25` | Audit (a)–(i) đạt (lưu ý `lloyd.cpp:21` còn mở cho `H-06`; 2 EOF newline đã xử lý ở `AI-20261224-003`); Windows MinGW **14/14 PASS** (`ebe8a25`) và **20/20 PASS** sau bổ sung test biên; Linux CTest/`check_final_cli.py` **SKIP** | `AI-20261224-001` (AI thực hiện audit, chạy test và soạn cập nhật tài liệu; không sửa code thuật toán) | DONE (TV2 duyệt 24/12/2026; TV1 cross-review ở `H-06`) |
| 23/12/2026 ICT | TV2 | H-05 | TV2 tự triển khai `init_kmeans_pp_centers` (`O(N·K·D)` thời gian, `O(N + K·D)` bộ nhớ phụ không `N×K`, `std::mt19937_64(seed)`, `copy_point_row` fast-path dùng chung, chốt chặn `last_positive_idx`, thoát sớm nhánh suy biến `sum(D(x)²) == 0` bằng partial Fisher–Yates, tách `std::invalid_argument` vs `std::runtime_error`) và nối nhánh `options.init == "kmeans++"` trong `include/group89/sequential.hpp` + `src/kmeans/sequential/sequential.cpp`; tích hợp dùng chung `core.cpp`/`parallel/lloyd.cpp`/`compare_kmeans`/`check_final_cli.py`/`CMakeLists.txt` và 4 test `pp_*` do TV1 + Hermes hỗ trợ ở `8b3d777` | `61a3dc2`, `8b3d777` (chưa merge `main`) | `61a3dc2` compile 0 warning & 10/11 test `H-02` cũ (`kmeans_pp_returns_nullopt` FAIL đúng kỳ vọng); `8b3d777` trên Rocky lịch sử: CTest 6/6 & CLI 27/27 (`docs/FINAL_INTEGRATION.md`); Windows MinGW GCC `13.2.0` ngày 24/12: **14/14 PASS** rồi **20/20 PASS** (exit `0`, 0 warning); Linux/WSL2 phiên này & **E6 chính thức**: **SKIP** | `AI-20261223-002` (code TV2 tự viết; AI chỉ phân tích thiết kế, review 3 lượt, đề xuất 3 tối ưu và nhật ký); `AI-20261223-003`/`AI-20261223-004` (Hermes hỗ trợ nối wiring `core.cpp`/`lloyd.cpp`, CMake, test `8b3d777`); không gán công AI thành code tự viết | DONE (TV2 duyệt 24/12/2026; TV1 cross-review ở `H-06`) |
| 24/12/2026 ICT | TV2 + Antigravity (hỗ trợ review) | H-05 | Cross-review kỹ thuật (a)–(j) đối chiếu `docs/DESIGN.md v1.2` (§3, §5) với `sequential.hpp`, `sequential.cpp`, `core.cpp`, `parallel/lloyd.cpp`, `test_sequential_kmeans.cpp`, `compare_kmeans.cpp`, `check_final_cli.py`, `CMakeLists.txt`; chạy lại test standalone Windows; đồng bộ tài liệu `H-05` | `ebe8a25` (audit base, chưa commit tài liệu mới) | Audit (a)–(j) không có lỗi chặn; Windows MinGW **14/14 PASS** (exit `0`, 0 warning); Linux CTest/`check_final_cli.py` **SKIP** | `AI-20261224-002` (AI thực hiện audit, chạy test và soạn cập nhật tài liệu; không sửa code thuật toán hay file test) | DONE (TV2 duyệt 24/12/2026; TV1 cross-review ở `H-06`) |
| 24/12/2026 ICT | TV2 + Antigravity (hỗ trợ test/tài liệu) | H-02, H-05 | Theo phê duyệt TV2: thêm EOF newline cho `sequential.hpp` và `sequential.cpp` (không đổi thuật toán); bổ sung 6 nhóm unit test biên `H-05` (`pp_u8_storage_and_nan`, `pp_overflow_runtime_error`, `pp_underflow_and_tiny_weights`, `pp_d2_probability_bias`, `pp_invalid_arguments`, `pp_multicluster_convergence_replay`) vào `tests/correctness/test_sequential_kmeans.cpp`; chốt đóng `H-02`/`H-05` phía TV2 | pending (chưa commit, base `ebe8a25`) | Windows MinGW GCC `13.2.0` (`-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic`): compile **PASS** (exit `0`, 0 warning), **20/20 PASS** (exit `0`); Linux CTest & **E6 chính thức**: **SKIP** | `AI-20261224-003` (AI thêm 2 EOF newline, 6 test biên & cập nhật tài liệu theo duyệt TV2; không sửa logic thuật toán) | DONE (TV2 duyệt 24/12/2026; TV1 cross-review ở `H-06`) |
| 24/12/2026 ICT | TV2 + Antigravity (hỗ trợ audit/kiểm chứng) | E-01 | Audit môi trường Windows, kiểm tra clean checkout `d533476`, build target `dot_product`, chạy kiểm chứng `test_dot_product.py`, và kiểm tra tính tương thích của `final_matrix.py`, `capture_env.py`, `benchmark.py` trên Windows; dừng trước Bước 4–5 và ghi nhận blocker POSIX | pending (chưa commit, base `d533476`) | Windows 11 / MinGW GCC `13.2.0`: `dot_product.exe` build **PASS** (exit `0`), `test_dot_product.py` **7/7 PASS** (`9.444s`, exit `0`); `final_matrix.py` **FAIL** exit `1` (`fcntl`), `capture_env.py` **FAIL** exit `1` (`os.getloadavg`), `benchmark.py` **FAIL** exit `2` (smoke CRLF) + thiếu `.exe`/`capture_env` POSIX; benchmark E0 thật, summary, biểu đồ và ghi chú phân tích: **BLOCKED / SKIP** | `AI-20261224-004` (AI thực hiện audit, chạy build/test/probe runner và cập nhật nhật ký; không sửa code thuật toán hay runner) | BLOCKED (chờ chạy E0 trên Linux/Rocky hoặc quyết định của TV2) |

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

## 23/12/2026 · K89-FINAL-INTEGRATION-01

Actual: TV1 requested integration QA. Hermes supplied local build/test and benchmark
tooling, ran checks and pilots and documented the gap; no claim that TV1 wrote
these changes. TV2 algorithm sources and TV1 parallel kernels remain unchanged.
Planned: TV1 wires the dispatcher and shared initialization and reviews results;
TV2 handles slides/LaTeX. Neither official benchmark nor final approval is claimed.

## K89-FINAL-INTEGRATION-02 · 23/12/2026

Actual: TV1 approved narrowly scoped core integration. Hermes, not a student,
wrote the dispatcher and initializer wiring in core.cpp and parallel/lloyd.cpp,
ran regression checks and the native pilot. Student kernels and tests untouched
in this session. Planned: TV1 reviews and takes responsibility for acceptance
and official benchmarks; TV2 retains slides and LaTeX. See AI-20261223-004.

## K89-FINAL-INTEGRATION-03 · 23/12/2026

TV1 requested the review. Hermes performed regression checks, static runner review,
affinity investigation and documentation updates. No student signoff, benchmark
or publication claimed. TV1 owns the decision on P13 measurement policy.

## K89-FINAL-INTEGRATION-04/04B · TV1 · 23/12/2026

Hermes implemented worker diagnostics, per-process binding policy, benchmark
checks, resume and regression tests under TV1 authorization. TV1 reviews the
method and results; TV2 retains slides and LaTeX. No student kernel changes.
Official measurements, publication bundle and final student review are pending
at this commit; consult the separate evidence package for subsequent results.

### 24/12/2026 · K89-05/06

Actual: TV1 authorized the supplemental sequential baseline and review. Hermes ran the
supplement, checked V2 and implemented Phase 2 tooling, interrupted-record recovery,
CTest registration, fixtures and documentation. TV2's implementation and tests through
`7d1b1f9` remain intact. Planned: TV1 review; TV2 slides/report and joint sign-off.
No algorithm changes or new performance measurements in 06.

### 24/12/2026 · K89-07

Actual: TV1 specified recovery and publication boundaries. Hermes implemented the
finalization checks, synthetic fault tests, clone and recovery instructions and drafted
an English PR body. AI review identified a legacy checksum-prefix case. Planned: TV1
reviews the branch and PR text; presentation work stays separate with TV1/TV2.
