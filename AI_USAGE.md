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

### AI-20261207-001 — Chuyển khung thuyết trình sang theme HUST

- Thời gian: 07/12/2026, bắt đầu khoảng 13:58 ICT.
- Session: `codex-tv1-20261207-135819-ict`. Người sử dụng: TV1.
- Công cụ/mô hình: Codex (GPT-6; biến thể cụ thể chưa xác định), shell, XeLaTeX/latexmk và công cụ kiểm tra PDF.
- Yêu cầu: dùng theme HUST TV1 đã đưa vào latex và đổi nội dung mẫu thành khung thuyết trình nhóm 89.
- Kết quả: tích hợp `Slide_HUST.tex`, chuyển các section vào theme, dựng 16 trang và giữ hai điểm nhận kết quả tự động.
- Phần đã sử dụng/chỉnh sửa của nhóm: TV1 cung cấp bundle. Bản tích hợp ở working tree, chờ hai thành viên duyệt nội dung.
- Kiểm chứng: `make -C latex check` exit 0 ở workspace và bản sao sạch, `pdfinfo` và `pdftotext` exit 0, so checksum style/PNG exit 0. Update từ dữ liệu thật SKIP. [RUNBOOK](docs/RUNBOOK.md)
- Commit/issue: pending. Trạng thái: VERIFIED cho build/khung slide; human review pending.

### AI-20261207-002 — Ghi danh sách thành viên nội bộ

- Thời gian: 07/12/2026, bắt đầu khoảng 14:29 ICT.
- Session: `codex-tv1-20261207-142937-ict`. Người sử dụng: TV1.
- Công cụ/mô hình: Codex (GPT-6; biến thể cụ thể chưa xác định), shell, XeLaTeX/latexmk và công cụ kiểm tra PDF.
- Yêu cầu: lưu danh sách TV1 và TV2 cho LaTeX và ghi sự việc ở các nhật ký cần duy trì.
- Kết quả và phần đã dùng: duy trì một danh sách offline để xuất bìa slide/report riêng cho giảng viên. Log công khai dùng mã TV1/TV2.
- Chỉnh sửa của nhóm: TV1 cung cấp thông tin; nhóm sẽ đối chiếu bìa trước khi nộp.
- Kiểm chứng: build riêng và công khai exit 0; kiểm tra văn bản PDF, input LaTeX và Git ignore PASS. [RUNBOOK](docs/RUNBOOK.md)
- Commit/issue: pending. Trạng thái: VERIFIED cho lưu offline và build; xác nhận nội dung cuối kỳ pending.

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

### AI-20261212-001 — Explicit parallel implementation scope and first engineering stage

- Time: 12/12/2026, start 09:53:33 ICT; session `codex-lead-20261212-095333-ict`.
- User: lead member (TV1 public code); tool/model: Codex, GPT-6, precise variant unknown.
- Prompt: authorize AI implementation only for lead-owned Parallel K-means;
  audit, bounded SIFT10M, P01–P14, storage, correctness, tournament and honest disclosure.
- Scope amendment: AGENTS and plan now permit parallel implementation; Dot Product,
  sequential K-means and official initializers remain teammate-owned. Student
  understanding, review, verification and final responsibility remain mandatory.
- Actual output: P01–P11/P13/P14 prototypes, shared Lloyd dispatch/contract,
  correctness oracle, bounded downloader, storage converter/views, pilot tools and docs.
  Full hybrid/tournament/streaming remain pending. No official benchmark or fabricated result.
- Used portion: working tree proposal; human acceptance/review and human modifications pending.
- Evidence: [session log](docs/ai_logs/codex-lead-20261212-095333-ict.md), RUNBOOK/HANDOFF.
  No manual programming contribution is attributed to the student for Codex code.
- Commit/issue: pending; no commit/push/merge/identity/system change.

- Follow-up in this session: lead requested durable handoff for coordinating later
  coding agents. Added live checkpoint, task/path routing proposals and the standing
  checkpoint rule in AGENTS; proposals are not recorded as actual agent claims.

- Later actual evidence: SIFT10M/header/checksum + five logical views verified;
  SIFT-100K pilot 26 configs/52 OK trials and real u16 AoSoA mmap/memory SSE equivalence.
  P13-only TSan matrix PASS (54 oracle, 30 storage combinations, fixed mode).
  Infra suite grew to 38 PASS. Large-pilot RSS counter inheritance was detected;
  old raw retained/superseded and helper corrected with fresh-fork isolation before rerun.

### AI-20261212-002 — Readiness / review map and server portability clarification

- Time: 2026-12-12T10:28:09+07:00; session `codex-lead-20261212-102737-ict`; user: lead member (TV1 public code).
- Tool/model: Codex, GPT-6; precise deployed variant unknown.
- Prompt summary: which datasets/storage types have actually run, whether coding is
  complete, source locations for review, and whether a 32GB mini-PC can run the work.
- Output: inspected current code, Git state and saved pilot/conversion evidence;
  clarified small correctness vs actual SIFT runs, unfinished scope, review order,
  payload-size estimates and portable rebuild/transfer boundaries in HANDOFF/chat.
- Accepted portion: documentation/status clarification only; human code review pending.
- Human changes: none recorded. Verification: read-only shell/JSON inspection exit 0;
  no tests rerun or server run, because no executable code changed and server unavailable.
- New benchmark/server validation: SKIP; no server CPU/OS/affinity measured.
- Commit/issue: pending; no commit/push/merge, no algorithm or existing data changes.

### AI-20261213-001 · TV1 · hermes-tv1-20261213-2114

- 13/12/2026 21:14–21:29 ICT (execution; documentation follows). Hermes Desktop,
  `gpt-6.3-astra-900k`, `openai-codex`. Local execution as project owner. No external coding worker.
- Prompt summary: preserve the laptop workspace, audit and complete parallel Lloyd P01–P14,
  streaming, storage, correctness and a controlled CPU tournament. Do not implement
  TV2 algorithms, invent measurements, publish commits or change LaTeX before review.
- AI output: reviewed 13 kernels, implemented P12 and block reader, fixed raw option
  validation and local team count, extended oracle, CMake and scripts/rocky_*, generated
  measured tables/chart and reproducibility notes. Alternative rejected: clone alone or
  replay laptop numbers. Development RED tests: missing hybrid, stream, ignored backend,
  protocol/report modules. No fake result inserted. Early 6-method screen was not ranked.
- Verification (rc=0 except noted): `bash scripts/rocky_build.sh`, portable branch,
  `ctest --test-dir build-final --output-on-failure`, `PYTHONPATH=scripts .venv/bin/python -m pytest -q tests/infra`,
  `tests/correctness/check_parallel.py` with instrumented binaries via Python, tournament
  and report scripts per RUNBOOK. System TSan initially could not link (rc=1); project-local
  verified runtimes enabled ASan, UBSan, P13 TSan. OpenMP diagnostic false-positive risk
  (probe rc=66): SKIP. See ROCKY_RESULTS for limits and run IDs in WORKLOG.
- AI-generated changes applied to local working tree for review. Human acceptance,
  manual edits, independent reviewer, final commit/issue and submission: PENDING.

### AI-20261213-002 · TV1 · hermes-tv1-20261213-K

13/12/2026 23:10–23:29 ICT checkpoint; Hermes Desktop, openai-codex,
`gpt-6.3-astra-900k` as displayed. Prompt summary: conditionally accept P12,
verify A/B independently, continue bounded CPU convergence, strong scaling,
profiling, representations, correctness and four Vietnamese study notes. Do not
publish or replace TV2. Hermes alone used local owner-scoped services, CMake/GCC,
Python, perf and project-local signed LLVM RPMs. No worker API or Git publication.
Changes: P12 experimental switches, scripts/phase_k*, tests/infra/test_{phase_k,k_*},
four docs and task logs. Applied to local dirty tree for review. Verification rc=0:
`.venv/bin/python scripts/phase_k_audit.py`, `PYTHONPATH=scripts .venv/bin/python -m pytest -q tests/infra`,
Archer probe + 3 schedules, `scripts/phase_k_repro.py check`, controls and jobs per
WORKLOG. First tests intentionally failed before implementation. Corrected report
N/repetition naming conflict. Retained unconverged 300-iteration pilot, did not
interpret previous P16 result as causal. SIFT10M scaling and later groups unfinished
at this entry. TV1 changes/reviewer/acceptance, independent review and commit: pending.

### AI-20261213-003 · TV1 · hermes-tv1-20261213-K · 23:29–23:45 ICT
Same Hermes Desktop model as entry 002. Scope: present verified data, check P8
sensitivity and update reviewer material. Added phase_k_plots.py and phase_k_repeat.py,
tests and phase-k.png. RED then targeted pytest PASS; scale, repeat, convergence
comparators and K-grid completed rc=0 (WORKLOG checkpoint 02). Preserved original
P05 sample, disclosed concurrent post-processing, did not replace medians. Later
groups still in progress. TV1 acceptance and any commit/issue remain pending.

### AI-20261214-001 · TV1 · hermes-tv1-20261214-K03 · 01:26–01:38 ICT (Rocky)

Hermes Desktop, gpt-6.3-astra-900k / openai-codex. Prompt: continue conditional
Phase K, prioritize independent checks, convergence, scaling, storage and defense
notes, preserve unfinished data and TV2 scope. Resumed an existing service rather
than launching a second tournament. New scripts/phase_k_verify.py and regression
tests, four Vietnamese teaching notes extended and measured evidence ZIP. RED:
missing module then missing emit_review; GREEN 55 infra tests, independent A/B
replay, 107-cell K verification, digest-checked packaging all rc=0. No acceptance
of incomplete million or silhouette results. Logs in build-k89/logs/ck03-*.
Applied locally for review only. No human edits, authorship approval, independent
student review, final choice or commit inferred. All pending.

### AI-20261214-002 · TV1 · hermes-tv1-20261214-share · 02:04–02:48 ICT

Hermes Desktop / gpt-6.3-astra-900k / openai-codex. TV1 requested K04 completion, common dataset delivery with verified licenses/checksums, LaTeX update and gated GitHub integration. AI checked the existing jobs without rerunning them; added release packaging, resume/retry, fixed-center replay, sanitized evidence export and documentation. Kept the supplied theme private and built a public fallback. Initial tests failed before each feature. Corrected the XeLaTeX variable font issue by using a static Liberation font. Verification: `scripts/export_evidence.py`, pytest, CTest, downloader checksums, CLI dry runs, XeLaTeX and visual checks as in WORKLOG; test commands passed except explicitly unimplemented TV2 paths and host-only skips. Auth and protected-file gates not passed. No fabricated baseline, no publication claimed. Independent review requested. Human acceptance, changes, attribution review and commits pending.

### AI-20261218-001 — Review `dot_seq` trong `src/dot_product/core.cpp` (H-01)

- Thời gian: 18/12/2026 19:50:00 ICT (+07:00).
- Session: `gemini-tv2-20261218-195000-ict`.
- Người sử dụng: TV2.
- Công cụ/mô hình: Gemini (phiên bản cụ thể không ghi nhận trong log gốc).
- Mục đích: Review code hàm `dot_seq` trong `src/dot_product/core.cpp`.
- Prompt hoặc tóm tắt prompt: Nhờ AI review code hàm `dot_seq` do TV2 viết.
- Kết quả: AI gợi ý sử dụng kiểu dữ liệu `std::ptrdiff_t` cho chỉ số vòng lặp trong `dot_seq`.
- Phần đã sử dụng: TV2 chấp nhận và áp dụng `std::ptrdiff_t` vào `src/dot_product/core.cpp`. Không có phần bị loại.
- Chỉnh sửa của nhóm: TV2 tự tích hợp gợi ý vào `dot_seq` và commit riêng.
- Kiểm chứng: Chưa chạy build/test trong phiên gốc; đã kiểm chứng tích hợp cùng chuỗi test `H-01` ở `466d47d` (Windows CTest 3/3 PASS trên `954f2d8`, xem [log phiên](docs/ai_logs/gemini-tv2-20261218-195000-ict.md)).
- Commit/issue liên quan: `d1cbf1b` (branch `feature/sequential-and-dot-product`, base `0a26571`).
- Trạng thái: VERIFIED (qua bộ test `H-01` trên Windows; Linux/WSL2 SKIP).

### AI-20261218-002 — Review và định dạng lại `dot_critical` (H-01)

- Thời gian: 18/12/2026 23:10:05 ICT (+07:00).
- Session: `gemini-tv2-20261218-231005`.
- Người sử dụng: TV2.
- Công cụ/mô hình: Antigravity (Gemini 4 Hydrogen).
- Mục đích: Rà soát và trình bày lại hàm `dot_critical` do TV2 tự viết.
- Prompt hoặc tóm tắt prompt: TV2 đưa hàm `dot_critical` để AI rà soát lỗi và định dạng lại cho dễ đọc.
- Kết quả: AI phát hiện và sửa tham số `threads_actual` thành truyền tham chiếu (`int&`) để cập nhật giá trị ra ngoài, đồng thời định dạng lại code (giữ nguyên logic thuật toán).
- Phần đã sử dụng: Áp dụng bản sửa `int& threads_actual` và định dạng vào `src/dot_product/core.cpp`.
- Chỉnh sửa của nhóm: TV2 rà soát, commit và tiếp tục viết `dot_atomic` (`790607f`), `dot_reduction` (`90ffbf4`) không dùng AI log.
- Kiểm chứng: Chưa chạy build/test trong phiên gốc; đã kiểm chứng tích hợp cùng chuỗi test `H-01` ở `466d47d` (Windows CTest 3/3 PASS trên `954f2d8`, xem [log phiên](docs/ai_logs/gemini-tv2-20261218-231005.md)).
- Commit/issue liên quan: `ef38967` (branch `feature/sequential-and-dot-product`, base `d1cbf1b`).
- Trạng thái: VERIFIED (qua bộ test `H-01` trên Windows; Linux/WSL2 SKIP).

### AI-20261218-003 — Triển khai có AI hỗ trợ `run_dot_product` (H-01)

- Thời gian: 18/12/2026 23:59:22 ICT (+07:00).
- Session: `gemini-tv2-20261218-235922-ict`.
- Người sử dụng: TV2.
- Công cụ/mô hình: Antigravity (Gemini 4 Hydrogen).
- Mục đích: Hoàn thiện hàm điều phối `run_dot_product` kết nối 4 biến thể `seq`/`critical`/`atomic`/`reduction`.
- Prompt hoặc tóm tắt prompt: TV2 mô tả yêu cầu chức năng của `run_dot_product` để AI viết code, sau đó rà soát và tinh chỉnh/chuẩn hóa.
- Kết quả: Hoàn thiện `run_dot_product` kiểm tra đầu vào (non-empty, equal length, `threads >= 1`, `seq` cần `threads == 1`), gọi `omp_set_dynamic(0)` cho nhánh song song, đo `compute_ms`, kiểm tra `std::isfinite(sum)` và `threads_actual == options.threads`, trả về `DotResult`.
- Phần đã sử dụng: Toàn bộ hàm `run_dot_product` trong `src/dot_product/core.cpp`.
- Chỉnh sửa của nhóm: TV2 rà soát, commit và tiếp tục kiểm chứng bằng bộ test `466d47d`.
- Kiểm chứng: Biên dịch `g++ -std=c++17 -O3 -DNDEBUG -fopenmp -Wall -Wextra -Wpedantic` exit `0` (0 warning); chạy thử 40/40 case trên 4 fixture (`dp-known`, `dp-negative`, `dp-orthogonal`, `dp-zero`) exit `0` với `C:\Strawberry\c\bin` đầu `PATH`. Xem [log phiên](docs/ai_logs/gemini-tv2-20261218-235922-ict.md).
- Commit/issue liên quan: `8c0d419` (branch `feature/sequential-and-dot-product`, base `90ffbf4`).
- Trạng thái: VERIFIED (Windows; Linux/WSL2 SKIP; cross-review TV1 chờ ở `H-06`).

### AI-20261219-001 — Bộ test kiểm chứng và hợp đồng A1 `dot_product` (H-01)

- Thời gian: 19/12/2026 00:08:37–00:12:13 ICT (+07:00).
- Session: `antigravity-tv2-20261219-001213-ict`.
- Người sử dụng: TV2.
- Công cụ/mô hình: Antigravity (Gemini Helium (High)).
- Mục đích: Viết bộ test kiểm chứng A1 (`dot_product`) theo hợp đồng `docs/DESIGN.md`, không sửa core.
- Prompt hoặc tóm tắt prompt: Tạo bộ test kiểm tra 4 fixture tracked từ `manifest.json`, biên/số học (`N` không chia hết số luồng, cancellation, `N=10000` trên `csv`/`f64le`), đối chiếu chéo với `seq`, JSON schema `OK`, 19 case lỗi exit `2` / `ERROR`, luôn đặt `OMP_DYNAMIC=FALSE`, chạy được trên Linux/WSL2 và Windows.
- Kết quả: Tạo `tests/correctness/test_dot_product.py` (Python stdlib + `unittest`, hỗ trợ `--binary`, `GROUP89_DOT_PRODUCT_BIN`, CTest, `pytest`) và đăng ký `dot_product_correctness` trong `CMakeLists.txt`. Không chép lại kernel dot product.
- Phần đã sử dụng: Toàn bộ file test và đăng ký CTest trong `CMakeLists.txt`.
- Chỉnh sửa của nhóm: TV2 rà soát, commit và ghi lại xung đột DLL MinGW trên Windows trong tài liệu.
- Kiểm chứng: `build` exit `0`; chạy thiếu `C:\Strawberry\c\bin` FAIL exit `-1073741511` (`0xC0000139`); ưu tiên `C:\Strawberry\c\bin`: `test_dot_product.py` PASS 7/7 (`9.483s`, exit `0`), `ctest --preset release --output-on-failure` PASS 3/3 (`10.08s`, exit `0`), `pytest -v tests/correctness/test_dot_product.py` PASS 7/7 (`8.65s`, exit `0`). Linux/WSL2 & TSan: SKIP. Xem [log phiên](docs/ai_logs/antigravity-tv2-20261219-001213-ict.md).
- Commit/issue liên quan: `466d47d` (và doc handoff `954f2d8`, branch `feature/sequential-and-dot-product`).
- Trạng thái: VERIFIED (Windows; Linux/WSL2 & TSan SKIP).

### AI-20261222-001 — Chốt tài liệu H-01, tích hợp log TV2 và kiểm chứng sau đồng bộ `94fe6a0`

- Thời gian: 22/12/2026 19:40–20:05 ICT (+07:00).
- Session: `antigravity-tv2-20261222-200133-ict`.
- Người sử dụng: TV2.
- Công cụ/mô hình: Antigravity (Gemini Helium (High)).
- Mục đích: Đồng bộ nhánh `feature/sequential-and-dot-product`, rà soát diff `H-01` (không sửa core), tích hợp tuần tự 4 file log TV2 vào `AI_USAGE.md`, chốt `H-01` -> `DONE`, cập nhật `TASKS.md`, `CONTRIBUTIONS.md`, `WORKLOG.md`, `docs/HANDOFF.md`.
- Prompt hoặc tóm tắt prompt: Thực hiện Bước 1 chốt `H-01` trên `feature/sequential-and-dot-product`, ghi chú rõ Linux/WSL2 & TSan là SKIP, bàn giao `H-02` và `E-01` phối hợp TV1; sau đó cho phép chạy lệnh git (không merge vào `main`).
- Kết quả: Fast-forward nhánh lên `94fe6a0`, rà soát diff `d1cbf1b..954f2d8` (chỉ nhận xét review, không sửa `src/dot_product/core.cpp`), tích hợp 4 log TV2 thành `AI-20261218-001..003` và `AI-20261219-001`, cập nhật các tài liệu quản lý và tạo [log phiên](docs/ai_logs/antigravity-tv2-20261222-200133-ict.md).
- Phần đã sử dụng: Toàn bộ cập nhật tài liệu chốt `H-01` và ghi nhận giới hạn Windows.
- Chỉnh sửa của nhóm: Chờ TV2 review diff cuối cùng và TV1 cross-review ở `H-06`.
- Kiểm chứng: `git pull --ff-only` FAIL exit `1` (`SEC_E_UNTRUSTED_ROOT`); `git merge --ff-only origin/feature/sequential-and-dot-product` PASS exit `0` (`954f2d8..94fe6a0`). Trên `954f2d8`: build PASS exit `0`, CTest 3/3 PASS (`10.55s`, exit `0`). Trên `94fe6a0`: build tổng FAIL exit `2` (`src/kmeans/parallel/storage.cpp:6` thiếu `<sys/mman.h>` trên Windows; riêng `dot_product.exe` build PASS); `ctest -R "^(openmp_two_threads|dot_product_correctness)$"` có `openmp_two_threads` PASS (`0.05s`) và `dot_product_correctness` FAIL exit `8` ở 2–3 subtest `n=1/2/3 seq` chỉ do `timing_ms.compute == 0` trên Windows `steady_clock` (mọi kiểm tra số học/cancellation/N=10000/19 error case đều PASS). Linux/WSL2 & TSan: SKIP.
- Commit/issue liên quan: `febfaba` (branch `feature/sequential-and-dot-product`, không merge `main`).
- Trạng thái: VERIFIED cho phần tài liệu/kiểm tra đã chạy; TV1 cross-review & Linux/WSL2 verification pending.

### AI-20261222-002 — Phân tích và chốt hợp đồng thiết kế `v1.2` cho K-means tuần tự (H-02)

- Thời gian: 22/12/2026 20:22–21:11 ICT (+07:00).
- Session: `antigravity-tv2-20261222-211034-ict`.
- Người sử dụng: TV2.
- Công cụ/mô hình: Antigravity (Gemini Helium (High)).
- Mục đích: Phân tích, so sánh các phương án thiết kế trong `docs/DESIGN.md` và `include/group89/core.hpp` trước khi triển khai `H-02` (K-means tuần tự) và định hướng `H-05` (`kmeans++`); sau khi TV2 xác nhận, ghi các quyết định khuyến nghị vào tài liệu, commit và push.
- Prompt hoặc tóm tắt prompt: (1) Đọc `docs/DESIGN.md` và `include/group89/core.hpp`, chỉ phân tích/so sánh/đề xuất 7 hạng mục thiết kế (distance/tie, empty cluster, convergence, dtype/memory, init, final SSE/trace, timing scope) kèm checklist xác nhận, không sửa file; (2) Chấp nhận phương án khuyến nghị, yêu cầu ghi vào các file markdown tương ứng, commit và push đúng template message.
- Kết quả: Lượt 1 trả bảng phân tích 7 hạng mục đối chiếu với code song song `v1.1` (`lloyd.cpp`, `iteration.hpp`, `assignment.cpp`, `local_reduction.cpp`, `main.cpp`) và checklist tự chọn; lượt 2 ghi mục `v1.2` vào `docs/DESIGN.md` (giữ nguyên lịch sử `v1`, `v1.1`, `Rocky K89-D/E`), cập nhật `AI_USAGE.md`, `WORKLOG.md`, `TASKS.md`, `CONTRIBUTIONS.md`, `docs/HANDOFF.md` và tạo [log phiên](docs/ai_logs/antigravity-tv2-20261222-211034-ict.md). Không sửa file code thuật toán nào.
- Phần đã sử dụng: Toàn bộ 7 phương án khuyến nghị được TV2 chấp nhận ghi nhận vào `docs/DESIGN.md` (`v1.2`).
- Chỉnh sửa của nhóm: TV2 rà soát và duyệt lựa chọn khuyến nghị; TV1 cross-review `v1.2` đang chờ.
- Kiểm chứng: Chỉ thay đổi Markdown; `git diff --check` và trạng thái commit/push ghi nhận trong `WORKLOG.md` và báo cáo phiên. Build/test K-means: SKIP (chưa triển khai `H-02`).
- Commit/issue liên quan: `08416f3` (base `febfaba`, branch `feature/sequential-and-dot-product`, không merge `main`).
- Trạng thái: VERIFIED cho tài liệu hóa/phân tích; TV1 cross-review & triển khai `H-02` pending.

### AI-20261222-003 — Khung K-means tuần tự bước 1 cho H-02 (`sequential.hpp`, `sequential.cpp`)

- Thời gian: 22/12/2026 23:11–23:29 ICT (+07:00).
- Session: `antigravity-tv2-20261222-232900-ict`.
- Người sử dụng: TV2.
- Công cụ/mô hình: Antigravity (Gemini Neon (High) lượt 1 tạo khung mã; Gemini Helium (Medium) lượt 2 cập nhật thông tin TV2, nhật ký và commit/push).
- Mục đích: Thực hiện bước 1 của `H-02` tuân thủ `docs/DESIGN.md v1.2` (khai báo API, `point_at`, kiểm tra đầu vào, placeholder rõ ràng cho P2–P3), không sửa `core.cpp`, `main.cpp`, `parallel/*` hay `CMakeLists.txt`.
- Prompt hoặc tóm tắt prompt: (1) Tạo `include/group89/sequential.hpp` và `src/kmeans/sequential/sequential.cpp` với `run_sequential_kmeans`, `init_random_centers`, `point_at` hỗ trợ cả `input.storage` và `input.points`, kiểm tra đầu vào `v1.2` chống tràn `size_t` và quét `std::isfinite`, để placeholder `std::nullopt`; (2) Xác nhận người dùng là TV2, bổ sung thông tin TV2 vào các file vừa sửa, commit và push chuẩn template.
- Kết quả: Tạo `include/group89/sequential.hpp`, `src/kmeans/sequential/sequential.cpp`; bổ sung chú thích header `TV2` và cập nhật `AI_USAGE.md`, `CONTRIBUTIONS.md`, `TASKS.md`, `WORKLOG.md`, `docs/HANDOFF.md`, `docs/ai_logs/antigravity-tv2-20261222-232900-ict.md`.
- Phần đã sử dụng: Toàn bộ 2 file khung bước 1 và cập nhật nhật ký.
- Chỉnh sửa của nhóm: Chờ TV2 review diff và triển khai/kiểm chứng tiếp P2–P3; TV1 cross-review đang chờ.
- Kiểm chứng: `g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude -c src/kmeans/sequential/sequential.cpp -o <temp>.o` (MinGW GCC, `C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, 0 warning). `git diff --check`: **PASS** (exit `0`). Build/CTest toàn target `kmeans`: **SKIP** (chưa nối `core.cpp`/`CMakeLists.txt`; `storage.cpp` cần Linux/WSL2 do `<sys/mman.h>`). Xem [log phiên](docs/ai_logs/antigravity-tv2-20261222-232900-ict.md).
- Commit/issue liên quan: `c9764e4` (base `08416f3`, branch `feature/sequential-and-dot-product`, không merge `main`).
- Trạng thái: VERIFIED (đã biên dịch kiểm tra đơn vị biên dịch; phần bước 2–3 được tiếp nối ở `AI-20261222-004`).

### AI-20261222-004 — Hướng dẫn thiết kế, review và kiểm tra biên dịch `sequential.cpp` (`H-02` bước 2–3)

- Thời gian: 22/12/2026 23:32–23:59 ICT (+07:00).
- Session: `antigravity-tv2-20261222-235842-ict`.
- Người sử dụng: TV2.
- Công cụ/mô hình: Antigravity (Gemini Neon (High) lượt hướng dẫn/review; Gemini Helium (Medium) lượt cập nhật nhật ký và commit/push).
- Mục đích: Hỗ trợ thiết kế (không tự viết code thuật toán theo `AGENTS.md`/`PROJECT_PLAN_AGENT.md`), review mã `src/kmeans/sequential/sequential.cpp` do TV2 tự triển khai, kiểm tra biên dịch và cập nhật nhật ký.
- Prompt hoặc tóm tắt prompt: (1) Yêu cầu làm bước 2 (`init_random_centers`); AI từ chối tự viết code thuật toán và cung cấp thiết kế Sparse Partial Fisher–Yates $O(k)$ cùng checklist biên; (2) TV2 tự viết và gửi mã gồm `init_random_centers` + thân Lloyd fused 1-pass để AI review 2 lượt; (3) Yêu cầu cập nhật `AI_USAGE.md`, `WORKLOG.md`, `CONTRIBUTIONS.md`, `docs/HANDOFF.md`, commit và push.
- Kết quả:
  - Không tự sửa file C++ hay `AGENTS.md`/`PROJECT_PLAN_AGENT.md`.
  - Gợi ý 5 điểm tinh chỉnh (dùng lại `group89/input.hpp` cho `Clock`/`elapsed_ms`, comment `libstdc++`/`libc++`, đưa `std::fill` trước `assign_start` khớp `lloyd.cpp`, bỏ `row_buf.resize(d)` dư thừa, cân nhắc vị trí kiểm tra `std::isfinite` trong vòng `K`) — TV2 tự áp dụng và lưu vào `src/kmeans/sequential/sequential.cpp` (394 dòng).
  - Review bản đã lưu và cập nhật nhật ký phiên.
- Phần đã sử dụng: Hướng dẫn thiết kế Sparse Partial Fisher–Yates, 5 gợi ý tinh chỉnh khi review, và cập nhật tài liệu quản lý.
- Phần bị từ chối: AI từ chối tự viết code `init_random_centers` và từ chối tự ghi đè `src/kmeans/sequential/sequential.cpp` theo quy tắc `AGENTS.md`.
- Chỉnh sửa của nhóm: TV2 tự triển khai và lưu toàn bộ logic `init_random_centers` + Lloyd fused 1-pass trong `src/kmeans/sequential/sequential.cpp`. Còn 2 lưu ý nhỏ: thiếu newline cuối tệp (dòng 394) và biên `1e200` khớp `iteration.hpp`.
- Kiểm chứng: `g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude -c src/kmeans/sequential/sequential.cpp -o <temp>.o` (MinGW GCC, `C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, 0 warning). `git diff --check`: **PASS** (exit `0`). Unit test & build toàn target `kmeans`: **SKIP**. Xem [log phiên](docs/ai_logs/antigravity-tv2-20261222-235842-ict.md).
- Commit/issue liên quan: `052bc32` (base `c9764e4`, branch `feature/sequential-and-dot-product`, không merge `main`).
- Trạng thái: VERIFIED (đã qua bộ unit test `AI-20261223-001` 11/11 PASS trên Windows MinGW; cross-review TV1 & tích hợp `core.cpp` pending).

### AI-20261223-001 — Bộ unit test correctness C++17 độc lập cho K-means tuần tự (`H-02`)

- Thời gian: 23/12/2026 00:02–00:06 ICT (+07:00).
- Session: `antigravity-tv2-20261223-000500-ict`.
- Người sử dụng: TV2.
- Công cụ/mô hình: Antigravity (Gemini Neon (Medium)).
- Mục đích: Viết bộ unit test correctness C++17 cho `H-02` chạy trực tiếp trên Windows MinGW không vướng `<sys/mman.h>` của `src/kmeans/parallel/storage.cpp`, chạy kiểm chứng, cập nhật nhật ký và commit/push.
- Prompt hoặc tóm tắt prompt: Viết bộ unit test correctness cho `H-02` kiểm tra cụm biết trước, `K=1`, `K=N`, cụm rỗng, tie-breaking chỉ số nhỏ nhất, điểm trùng, `fixed_iterations`, `tol=0`, `init_random_centers` không lặp & quyết định theo `seed`, `u8` storage, `kmeans++` trả `std::nullopt`, và toàn bộ case lỗi `std::invalid_argument`; cập nhật `AI_USAGE.md`, `WORKLOG.md`, `CONTRIBUTIONS.md`, `docs/HANDOFF.md`, commit và push.
- Kết quả: Tạo `tests/correctness/test_sequential_kmeans.cpp` (11 nhóm test + stub test-only cho `PointStorage::value()` hỗ trợ SoA `u8` và `nan_test`, không chứa code thuật toán), chạy kiểm chứng 11/11 PASS, cập nhật `AI_USAGE.md`, `CONTRIBUTIONS.md`, `TASKS.md`, `WORKLOG.md`, `docs/HANDOFF.md` và `docs/ai_logs/antigravity-tv2-20261223-000500-ict.md`. Không sửa `src/kmeans/sequential/sequential.cpp`, `core.cpp`, `parallel/*` hay `CMakeLists.txt`.
- Phần đã sử dụng: Toàn bộ file test và cập nhật tài liệu quản lý.
- Chỉnh sửa của nhóm: Chờ TV2 review bộ test và thống nhất với TV1 để đăng ký CTest / nối `core.cpp`.
- Kiểm chứng: `g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude tests/correctness/test_sequential_kmeans.cpp src/kmeans/sequential/sequential.cpp src/common/input.cpp -o <temp>.exe` (`C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, 0 warning); chạy `<temp>.exe`: **PASS**, **11/11** test (exit `0`); `git diff --check`: **PASS** (exit `0`). Linux/WSL2 & tích hợp target `kmeans`: **SKIP**. Xem [log phiên](docs/ai_logs/antigravity-tv2-20261223-000500-ict.md).
- Commit/issue liên quan: `e8ddf95` (base `052bc32`, branch `feature/sequential-and-dot-product`, không merge `main`).
- Trạng thái: VERIFIED (Windows MinGW 11/11 PASS trên `e8ddf95`; TV1 cross-review & tích hợp `core.cpp`/Linux CTest pending).

### AI-20261223-002 — Thiết kế, review và đề xuất tối ưu `init_kmeans_pp_centers` (`H-05`)

- Thời gian: 23/12/2026 00:15–00:48 ICT (+07:00).
- Session: `antigravity-tv2-20261223-004638-ict`.
- Người sử dụng: TV2.
- Công cụ/mô hình: Antigravity (Gemini Carbon (High) lượt thiết kế & checklist biên; Gemini Helium (High) lượt từ chối tự viết code theo `AGENTS.md`; Gemini Neon (Medium) lượt review `sequential.hpp`; Gemini Neon (High) các lượt review/tối ưu `sequential.cpp`, kiểm chứng biên dịch và cập nhật nhật ký/commit/push).
- Mục đích: Chuẩn bị thiết kế và checklist kiểm tra biên cho `H-05` (`init_kmeans_pp_centers` theo `docs/DESIGN.md v1.2` mục 5), review mã C++ do TV2 tự triển khai, kiểm tra biên dịch, cập nhật tài liệu quản lý, commit và push.
- Prompt hoặc tóm tắt prompt: (1) Yêu cầu phân tích thiết kế, cấu trúc dữ liệu không `N×K`, độ phức tạp, ca biên/an toàn số học và danh sách unit test cho `H-05` (không tự sửa code C++); (2) Yêu cầu AI code giúp theo thiết kế — AI từ chối theo `AGENTS.md` và `PROJECT_PLAN_AGENT.md` §0; (3) TV2 tự viết `sequential.hpp` và 2 phiên bản `sequential.cpp` gửi AI review và gợi ý tối ưu; (4) Yêu cầu cập nhật các file Markdown tiến độ/lịch sử AI, commit và push có ý nghĩa.
- Kết quả:
  - Không tự chỉnh sửa file C++ hay `AGENTS.md`/`PROJECT_PLAN_AGENT.md`/`core.cpp`/`main.cpp`/`parallel/*`/`CMakeLists.txt`.
  - Cung cấp bản thiết kế `H-05` (`O(N·K·D)` thời gian, `O(N + K·D)` bộ nhớ phụ, chốt chặn `last_positive_idx`, tách lỗi non-finite vs tràn `+inf`, ưu tiên `initial_centers`, danh sách 5 nhóm unit test) và 3 đề xuất tối ưu khi review (`copy_point_row` fast-path dùng chung, bỏ đọc `is_chosen` trong roulette wheel, thoát sớm nhánh suy biến `sum_dist_sq == 0.0` bằng `remaining` + partial Fisher–Yates).
  - TV2 tự triển khai và lưu `include/group89/sequential.hpp` (28 dòng) và `src/kmeans/sequential/sequential.cpp` (535 dòng); agent cập nhật `AI_USAGE.md`, `CONTRIBUTIONS.md`, `TASKS.md`, `WORKLOG.md`, `docs/HANDOFF.md` và `docs/ai_logs/antigravity-tv2-20261223-004638-ict.md`.
- Phần đã sử dụng: Bản thiết kế, checklist ca biên, 3 gợi ý tối ưu khi review và cập nhật tài liệu quản lý.
- Phần bị từ chối: AI từ chối yêu cầu tự viết/ghi đè code thuật toán `kmeans++` theo quy tắc `AGENTS.md` và `PROJECT_PLAN_AGENT.md` §0.
- Chỉnh sửa của nhóm: TV2 tự triển khai và lưu toàn bộ `init_kmeans_pp_centers` + `copy_point_row` + nhánh `options.init == "kmeans++"` trong `sequential.hpp` và `sequential.cpp` (còn lưu ý nhỏ: cả 2 file C++ thiếu newline cuối tệp).
- Kiểm chứng:
  - `g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude -c src/kmeans/sequential/sequential.cpp -o <temp>.o` (`C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, 0 warning).
  - Biên dịch & chạy bộ test `H-02` cũ `tests/correctness/test_sequential_kmeans.cpp`: biên dịch **PASS** (exit `0`, 0 warning); chạy **10/11 PASS**, **1 FAIL** (`kmeans_pp_returns_nullopt`, exit `1` — đúng kỳ vọng vì `kmeans++` nay trả kết quả hợp lệ thay vì `std::nullopt`).
  - `git diff --check`: **PASS** (exit `0`).
  - Unit test chuyên biệt cho `H-05`, build toàn target `kmeans` & Linux/WSL2: **SKIP**. Xem [log phiên](docs/ai_logs/antigravity-tv2-20261223-004638-ict.md).
- Commit/issue liên quan: pending khi ghi entry (base `e8ddf95`, branch `feature/sequential-and-dot-product`, không merge `main`).
- Trạng thái: VERIFIED cho biên dịch & hồi quy 10/10 test `H-02` cũ; chờ cập nhật unit test `H-05`, TV1 cross-review & tích hợp `core.cpp`/Linux CTest.

### AI-20261223-003 · TV1 · hermes-tv1-20261223-224129-final01

23/12/2026 22:41–22:52 ICT · Hermes Desktop / gpt-6.3-astra-900k / openai-codex.
TV1 requested final integration scaffolding, tests, audit and pilots, not algorithm
edits. AI authored CMake, tests, initializer exporter calling TV2 APIs, benchmark
plan/runner and technical handoff. Local only; acceptance, human changes, reviewer
and commit pending. No production dispatcher or algorithm changes. See
docs/ai_logs/hermes-tv1-20261223-224129-final01.md for verification and limitations.

### AI-20261223-004 · TV1 · hermes-tv1-20261223-230127-final02

23/12/2026 23:01–23:04 ICT · Hermes Desktop / gpt-6.3-astra-900k / openai-codex.
TV1 explicitly authorized AI wiring in two files. Hermes implemented the seq
dispatch in `src/kmeans/core.cpp` and initializer selection/validation and transfer
to State in `src/kmeans/parallel/lloyd.cpp`. Existing student implementations
were called, not rewritten. See [verification](docs/ai_logs/hermes-tv1-20261223-230127-final02.md).
Human review, acceptance, edits and commit/issue pending; no official timings.

### AI-20261223-005 · TV1 · hermes-tv1-20261223-233524-final03

23/12/2026 23:35–23:39 ICT. Hermes Desktop / gpt-6.3-astra-900k / openai-codex.
TV1 requested review of sessions 01 and 02 and publication conditional on no
unresolved HIGH/CRITICAL findings. Hermes reviewed with a second read-only AI
reviewer, verified correctness and corrected documentation. HIGH P13 affinity
issue confirmed at runtime startup; release stopped before staging. No benchmark,
pilot or code changes. See [review log](docs/ai_logs/hermes-tv1-20261223-233524-final03.md).
Human review, acceptance, edits and commit/issue pending.

### AI-20261223-006 · TV1 · hermes-tv1-20261223-235159-final04

23/12/2026 23:51–23:56 ICT (pre-publication). TV1 authorized Hermes Desktop
gpt-6.3-astra-900k / openai-codex to fix runner issues, verify, publish the feature
only and measure two phases after clean rebuild. Hermes implemented tooling and
tests; external analysis and figures also AI-assisted. No algorithm edits. See
docs/ai_logs/hermes-tv1-20261223-235159-final04.md. Human review and approval
of results pending. Actual SHAs, measurement outcomes and failures belong in the
external run log, not in this pre-run snapshot.

### AI-20261224-001 — Audit, cross-review và kiểm chứng hoàn thiện H-02 trên `feature/final-integration`

- Thời gian: 24/12/2026 09:08–09:11 ICT (+07:00).
- Session: `antigravity-tv2-20261224-091029-ict`.
- Người sử dụng: TV2 (chủ sở hữu `H-02`; chờ TV1/TV2 ký xác nhận cross-review cuối).
- Công cụ/mô hình: Antigravity (Gemini Helium (High)).
- Mục đích: Rà soát đối chiếu `docs/DESIGN.md v1.2` với code `H-02` (`sequential.hpp`, `sequential.cpp`), wiring (`core.cpp`, `parallel/lloyd.cpp`), `test_sequential_kmeans.cpp` và `CMakeLists.txt` theo 9 hạng mục (a)–(i); kiểm chứng lại test `H-02` trên môi trường hiện tại; đồng bộ tài liệu giữ nguyên lịch sử (không tự chuyển `DONE` khi chưa có xác nhận người review).
- Prompt hoặc tóm tắt prompt: Audit chỉ đọc 9 hạng mục (a)–(i) của `H-02` (không sửa thuật toán/C++, kiểm tra EOF newline); chạy test `H-02` trên Windows MinGW (hoặc Linux nếu có); cập nhật `AI_USAGE.md`/session log, `docs/DESIGN.md v1.2`, `TASKS.md`, `CONTRIBUTIONS.md`, `WORKLOG.md`, `docs/HANDOFF.md`; chạy `git diff --check`, không tự commit/push/merge.
- Kết quả:
  - Không sửa file C++, `CMakeLists.txt` hay test.
  - Hoàn thành audit (a)–(i): khớp `docs/DESIGN.md v1.2`, không có lỗi chặn correctness ở `seq`/`random`; ghi nhận 6 lưu ý nhỏ (2 file C++ thiếu EOF newline; thiếu kiểm tra `contiguous_u8 && !u8` ở `lloyd.cpp:21` khi có tâm ngoài; kiểm tra `isfinite` lazy cho non-contiguous storage; hành vi `+inf` trong `find_nearest_center` khớp `iteration.hpp`; `sequential_test` chưa đặt `-Wall -Wextra -Wpedantic` tường minh; mục `H-05` trong `TASKS.md`/`CONTRIBUTIONS.md` cần đồng bộ ở bước riêng).
  - Cập nhật tài liệu `docs/DESIGN.md` (`v1.2`), `TASKS.md` (`H-02` giữ `DOING · chờ ký duyệt TV1/TV2`), `CONTRIBUTIONS.md` (dòng `H-02`), `WORKLOG.md`, `docs/HANDOFF.md` và tạo [log phiên](docs/ai_logs/antigravity-tv2-20261224-091029-ict.md).
- Phần đã sử dụng: Biên bản review (a)–(i), kết quả test Windows MinGW và đồng bộ tài liệu `H-02`.
- Chỉnh sửa của nhóm: Chưa có; chờ TV1/TV2 xác nhận ký duyệt `H-02`/`v1.2` và quyết định sửa EOF newline ở 2 file C++.
- Kiểm chứng:
  - `git merge-base --is-ancestor 61a3dc2 HEAD` & `8b3d777 HEAD` (HEAD `c79b8c4`, branch `feature/final-integration`): **PASS** (exit `0`).
  - Windows MinGW-W64 GCC `13.2.0` (`C:\Strawberry\c\bin` đầu `PATH`): biên dịch `test_sequential_kmeans.cpp` + `sequential.cpp` + `input.cpp` với `-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic`: **PASS** (exit `0`, 0 warning); chạy test: **PASS 14/14** (exit `0`).
  - Linux `cmake`/`ctest`/`check_final_cli.py` & build target `kmeans` trên Windows: **SKIP** (host Windows chưa cài WSL2; `src/kmeans/parallel/storage.cpp:6` dùng `<sys/mman.h>`).
  - Bằng chứng Linux Rocky trước đó trên `c79b8c4` (CTest 6/6, CLI 27/27) chỉ được tham chiếu là lịch sử, không chạy lại trong phiên này.
- Commit/issue liên quan: Chưa commit (HEAD `c79b8c4`, branch `feature/final-integration`).
- Trạng thái: VERIFIED cho audit & kiểm thử độc lập trên Windows; **REVIEW PENDING** (chờ TV1/TV2 ký duyệt đóng `H-02`).

### AI-20261224-002 — Audit, cross-review và đồng bộ tài liệu H-05 (`kmeans++`) trên `feature/final-integration`

- Thời gian: 24/12/2026 09:14–09:17 ICT (+07:00).
- Session: `antigravity-tv2-20261224-091600-ict`.
- Người sử dụng: TV2 (chủ sở hữu `H-05`; chờ TV1/TV2 ký xác nhận cross-review cuối).
- Công cụ/mô hình: Antigravity (Gemini Helium (High)).
- Mục đích: Audit & cross-review `H-05` (`init_kmeans_pp_centers` và kiểm tra hội tụ) theo 10 hạng mục (a)–(j) đối chiếu `docs/DESIGN.md v1.2` (§3, §5); chạy lại test standalone trên Windows MinGW; đồng bộ `TASKS.md`, `CONTRIBUTIONS.md`, `docs/DESIGN.md`, `WORKLOG.md`, `docs/HANDOFF.md` giữ nguyên lịch sử và phần `H-02` (không tự chuyển `DONE` khi chưa có xác nhận người review).
- Prompt hoặc tóm tắt prompt: Đọc đủ bộ tài liệu quản trị & `DESIGN.md v1.2` (§3, §5), `FINAL_INTEGRATION.md`, `HANDOFF.md`; kiểm tra Git (bảo toàn mọi thay đổi local); chỉ đọc code C++/test/`CMakeLists.txt` (không sửa thuật toán và không sửa file test khi chưa được phép) để review (a)–(j); chạy test Windows MinGW; cập nhật log/tài liệu `H-05`; chạy `git diff --check`, không tự commit/push/merge.
- Kết quả:
  - Không sửa file C++, `CMakeLists.txt` hay `tests/correctness/test_sequential_kmeans.cpp`.
  - Hoàn thành audit (a)–(j): không phát hiện lỗi chặn correctness trong `init_kmeans_pp_centers` và nhánh `kmeans++` của `run_sequential_kmeans`; xác nhận đủ validation/`size_t` overflow/`mt19937_64`/`K==1`/incremental `min_dist_sq`/roulette wheel + `last_positive_idx`/degenerate early exit/tách ngoại lệ/ưu tiên `--initial-centers`/hỗ trợ `input.storage`/wiring `core.cpp` + `parallel/lloyd.cpp`.
  - Ghi nhận khoảng trống kiểm thử đề xuất (`u8` AoS/SoA/NaN qua `init_kmeans_pp_centers`, tràn `+inf` ném `std::runtime_error`, underflow/trọng số rất nhỏ, kiểm tra định hướng xác suất $D(x)^2$, `invalid_arguments` cho `init_kmeans_pp_centers`, replay hội tụ đa vòng và thiếu benchmark `E6` chính thức trong `results/kmeans/`).
  - Ghi nhận lưu ý nhỏ không chặn: `sequential.hpp` và `sequential.cpp` thiếu EOF newline; `lloyd.cpp:21` thiếu kiểm tra `contiguous_u8 && !u8` khi có tâm ngoài; lazy `isfinite` cho storage không liên tục; hành vi `+inf` trong `find_nearest_center` khớp `iteration.hpp`; `sequential_test` chưa khai báo `-Wall -Wextra -Wpedantic` tường minh.
  - Cập nhật `TASKS.md` (dòng `H-05` giữ `DOING · chờ ký duyệt TV1/TV2 (REVIEW PENDING)`), `CONTRIBUTIONS.md` (thay SHA `pending` bằng `61a3dc2`, `8b3d777`), `docs/DESIGN.md` (`v1.2 §5`), `WORKLOG.md`, `docs/HANDOFF.md` và tạo [log phiên](docs/ai_logs/antigravity-tv2-20261224-091600-ict.md).
- Phần đã sử dụng: Biên bản review (a)–(j), kết quả chạy lại test Windows MinGW và đồng bộ tài liệu `H-05`.
- Chỉnh sửa của nhóm: Chưa có; chờ TV1/TV2 ký duyệt `H-02`/`H-05`, duyệt bổ sung test biên (nếu cần), quyết định chạy `E6` trên Linux và quyết định sửa 2 EOF newline.
- Kiểm chứng:
  - `git merge-base --is-ancestor` xác nhận `61a3dc2`, `8b3d777`, `c79b8c4` đều là tổ tiên của HEAD `ebe8a25` (`feature/final-integration`): **PASS** (exit `0`).
  - Python kiểm tra EOF newline: `sequential.hpp` (950 bytes) và `sequential.cpp` (20746 bytes) đều `ends_with_nl=False`; 6 file liên quan còn lại `True` (exit `0`).
  - Windows MinGW-W64 GCC `13.2.0` (`C:\Strawberry\c\bin` đầu `PATH`): biên dịch `test_sequential_kmeans.cpp` + `sequential.cpp` + `input.cpp` với `-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic`: **PASS** (exit `0`, 0 warning); chạy test: **PASS 14/14** (exit `0`, gồm 4 test `pp_*`).
  - `wsl --list --quiet` exit `1` (chưa cài WSL2); Linux `cmake --build`, `ctest`, `check_final_cli.py`, và build target `kmeans` tổng thể trên Windows (`storage.cpp:6` dùng `<sys/mman.h>`): **SKIP**.
  - Bằng chứng Linux Rocky lịch sử ở `docs/FINAL_INTEGRATION.md` (CTest 6/6, CLI 27/27) chỉ được tham chiếu, không chạy lại trong phiên này.
- Commit/issue liên quan: Chưa commit (HEAD `ebe8a25`, branch `feature/final-integration`; thay đổi `H-05` thực tế nằm ở `61a3dc2` và `8b3d777`).
- Trạng thái: VERIFIED cho audit & kiểm thử standalone trên Windows; **REVIEW PENDING** (chờ TV1/TV2 ký duyệt đóng `H-05`).

### AI-20261224-003 — TV2 duyệt đóng H-02/H-05, bổ sung 6 test biên H-05 và EOF newline

- Thời gian: 24/12/2026 09:20–09:23 ICT (+07:00).
- Session: `antigravity-tv2-20261224-092200-ict`.
- Người sử dụng: TV2 (chủ sở hữu `H-02` và `H-05`).
- Công cụ/mô hình: Antigravity (Gemini Helium (High)).
- Mục đích: Thực hiện phê duyệt của TV2: đóng `H-02` & `H-05`, thêm EOF newline cho `sequential.hpp`/`sequential.cpp` (không đổi thuật toán), và bổ sung 6 nhóm unit test biên `H-05` vào `tests/correctness/test_sequential_kmeans.cpp`.
- Prompt hoặc tóm tắt prompt: TV2 duyệt đóng `H-02`, `H-05`; duyệt bổ sung 6 nhóm unit test biên `H-05` đề xuất vào `tests/correctness/test_sequential_kmeans.cpp` và duyệt thêm EOF newline cho `include/group89/sequential.hpp` và `src/kmeans/sequential/sequential.cpp`.
- Kết quả:
  - Thêm EOF newline (`\r\n`) cho `include/group89/sequential.hpp` (950→952 B) và `src/kmeans/sequential/sequential.cpp` (20746→20748 B); không đổi logic thuật toán.
  - Bổ sung 6 nhóm unit test biên `H-05` (kèm helper `CHECK_RUNTIME_ERROR`) vào `tests/correctness/test_sequential_kmeans.cpp` (31768→44833 B): `pp_u8_storage_and_nan`, `pp_overflow_runtime_error`, `pp_underflow_and_tiny_weights`, `pp_d2_probability_bias`, `pp_invalid_arguments`, `pp_multicluster_convergence_replay`.
  - Cập nhật `TASKS.md` (`H-02`, `H-05` → `DONE`, ghi rõ TV1 cross-review/E6/Linux CTest còn chờ ở `H-06`/`E-02`), `CONTRIBUTIONS.md`, `docs/DESIGN.md`, `WORKLOG.md`, `docs/HANDOFF.md` và tạo [log phiên](docs/ai_logs/antigravity-tv2-20261224-092200-ict.md).
- Phần đã sử dụng: Toàn bộ 6 unit test biên, 2 EOF newline và cập nhật đóng tài liệu `H-02`/`H-05`.
- Chỉnh sửa của nhóm: TV2 trực tiếp duyệt đóng `H-02`, `H-05` và duyệt phạm vi chỉnh sửa trên; TV1 cross-review chờ ở `H-06`.
- Kiểm chứng:
  - Python kiểm tra EOF newline: `sequential.hpp`, `sequential.cpp`, `test_sequential_kmeans.cpp` đều `ends_with_nl=True` (exit `0`).
  - Windows MinGW-W64 GCC `13.2.0` (`C:\Strawberry\c\bin` đầu `PATH`): biên dịch `-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic` **PASS** (exit `0`, 0 warning); chạy `test_sequential_kmeans.exe`: **PASS 20/20** (exit `0`).
  - Linux `cmake`/`ctest`/`check_final_cli.py`: **SKIP** (host Windows chưa cài WSL2).
- Commit/issue liên quan: Chưa commit (HEAD `ebe8a25`, branch `feature/final-integration`).
- Trạng thái: VERIFIED (Windows MinGW 20/20 PASS); TV2 đã duyệt đóng `H-02`/`H-05`, chờ TV1 cross-review & chạy lại CTest Linux/`E6`.

### AI-20261224-004 — Audit môi trường, build/test A1 và kiểm tra cổng runner E-01 trên Windows (`BLOCKED`)

- Thời gian: 24/12/2026 09:30–09:35 ICT (+07:00).
- Session: `antigravity-tv2-20261224-093317-ict`.
- Người sử dụng: TV2 (chủ sở hữu `E-01`).
- Công cụ/mô hình: Antigravity (Gemini).
- Mục đích: Thực hiện kiểm tra đầu vào cho `E-01` (Dot Product benchmark E0): kiểm tra clean checkout, audit môi trường, build target `dot_product`, chạy `tests/correctness/test_dot_product.py` và kiểm tra khả năng chạy sạch của `scripts/benchmark.py` / `scripts/final_matrix.py` trên Windows trước khi đo chính thức; dừng và báo blocker nếu runner vướng phụ thuộc POSIX.
- Prompt hoặc tóm tắt prompt: Đọc ngữ cảnh quản trị & `configs/dot_product.json`/`results/README.md`, kiểm tra clean checkout; audit OS/CPU/RAM/compiler/venv; trên Windows đặt `C:\Strawberry\c\bin` đầu `PATH`, build riêng `dot_product`, chạy `test_dot_product.py --binary build/dot_product.exe`, kiểm tra `scripts/benchmark.py` (nếu vướng phụ thuộc POSIX thì dừng báo blocker, không tự vá bừa hay đo không chuẩn); cập nhật nhật ký và bàn giao.
- Kết quả:
  - Không sửa code thuật toán (`src/dot_product/*`, `src/kmeans/*`), không chạm A2 (`configs/kmeans.json`, `results/kmeans/*`), không tự vá runner (`scripts/*`), không tạo raw/summary/figure/notes giả.
  - Xác nhận checkout sạch trên `feature/final-integration` HEAD `d533476`; build `dot_product.exe` **PASS** (exit `0`, MinGW GCC `13.2.0`, `-O3 -DNDEBUG -std=c++17 -Wall -Wextra -Wpedantic -fopenmp`); `test_dot_product.py` **PASS 7/7** (`9.444s`, exit `0`).
  - Phát hiện và xác minh thực nghiệm blocker trên Windows (chưa cài WSL2, `wsl --list --quiet` exit `1`): `scripts/final_matrix.py` lỗi `ModuleNotFoundError: No module named 'fcntl'` (exit `1`, kèm phụ thuộc `/usr/bin/time`, `os.sched_getaffinity`, `os.killpg`); `scripts/capture_env.py` lỗi `AttributeError: module 'os' has no attribute 'getloadavg'` (exit `1`, kèm `platform.freedesktop_os_release()`, `ldd`, `env`, đường dẫn binary thiếu `.exe`); `scripts/benchmark.py` yêu cầu `build/dot_product` thiếu `.exe` và gọi `capture_env.capture(...)` (cùng lỗi phụ khi thử fixture CSV `dp-known/left.csv`: checksum mismatch exit `2` do `core.autocrlf=true` trên Windows).
  - Dừng trước Bước 4–5 theo chỉ thị TV2; cập nhật `TASKS.md` (`E-01` → `BLOCKED`), `CONTRIBUTIONS.md`, `WORKLOG.md`, `docs/HANDOFF.md` và tạo [log phiên](docs/ai_logs/antigravity-tv2-20261224-093317-ict.md).
- Phần đã sử dụng: Báo cáo audit môi trường, kết quả build/test `dot_product` 7/7, chẩn đoán blocker POSIX của các runner và cập nhật tài liệu quản lý.
- Chỉnh sửa của nhóm: Chưa có; chờ TV2 quyết định chạy `E-01` trên Linux/Rocky (hoặc WSL2) hay phê duyệt task hạ tầng riêng cho runner Windows.
- Kiểm chứng:
  - `git status -sb` / `git rev-parse HEAD` / `git diff --check`: **PASS** (exit `0`, clean `d533476`).
  - `cmake --build --preset release --target dot_product --parallel`: **PASS** (exit `0`).
  - `python tests/correctness/test_dot_product.py --binary build/dot_product.exe` (`OMP_DYNAMIC=FALSE`): **PASS 7/7** (`9.444s`, exit `0`).
  - `python scripts/final_matrix.py --study E0`: **FAIL** (exit `1`, `ModuleNotFoundError: No module named 'fcntl'`).
  - `python scripts/capture_env.py --output "$env:TEMP\e0_env_check.json" --build-dir build --host-alias win-check`: **FAIL** (exit `1`, `AttributeError: module 'os' has no attribute 'getloadavg'`).
  - `python scripts/benchmark.py --config configs/dot_product_smoke.json --dry-run` & probe `--results-root "$env:TEMP\e0_bench_probe"`: **FAIL** (exit `2`, CRLF checksum mismatch trên `dp-known/left.csv`).
  - Sinh dữ liệu `dp-small`/`dp-medium`/`dp-large`, chạy E0, `summarize.py`, `plot_results.py`, tạo `results/dot_product/notes/<run-id>.md`: **SKIP / BLOCKED**.
- Commit/issue liên quan: Chưa commit (HEAD `d533476`, branch `feature/final-integration`).
- Trạng thái: VERIFIED cho audit môi trường, build/test A1 7/7 và xác minh blocker; `E-01` **BLOCKED** trên Windows (chờ chạy trên Linux/Rocky hoặc quyết định của TV2).

## AI-20261224-005 · 24/12/2026 ICT · TV1 · Hermes

[K89-05/06: phiên đo bổ sung, tooling, review, kiểm thử và tài liệu](docs/ai_logs/hermes-tv1-20261224-145314-final06.md).
Không thay đổi thuật toán. Bằng chứng bên ngoài Git; TV1 chưa nghiệm thu PR #3.

## AI-20261224-006 · 24/12/2026 ICT · TV1 · Hermes

[K89-07: atomic publication, recovery tests, clone instructions and PR draft](docs/ai_logs/hermes-tv1-20261224-234107-final07.md).
Changes assisted by AI; student review pending. No performance runs or algorithm edits.
