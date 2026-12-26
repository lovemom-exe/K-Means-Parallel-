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

### AI-20261225-001 · TV1 · K89-DOCS-01

Codex / GPT-6 hỗ trợ kiểm tra và đóng gói LaTeX, sửa quy trình build và
đối chiếu V1/V2. Xem [nhật ký và kết quả](docs/ai_logs/codex-tv1-20261225-002719.md).
Chưa duyệt phát hành hay có commit mới.

### AI-20261225-002 · TV1 · codex-tv1-20261225-004222

25/12/2026 từ 00:42 ICT, Codex / GPT-6. TV1 yêu cầu K89-DOCS-01B, duyệt
commit và push source không có FRC trên docs/final-presentation. Đã áp dụng
thay đổi index, README, latex/README, .gitignore, sáu CSV và log. Không đổi
nội dung học thuật. git restore --staged giới hạn đúng bundle, sha256sum -c,
so sánh từng trường CSV bằng Python và git diff --cached --check đều trả 0.
TV1 duyệt phạm vi, chưa ghi nhận sửa tay. Commit và kiểm thử sau push đang
chờ tại thời điểm ghi log. TV1 và TV2 duyệt nội dung sau trên Rocky.

### AI-20261225-003 · TV1 · K89-DOCS-03
[Compact V2 slide implementation, evidence and checks](docs/ai_logs/hermes-tv1-20261225-083554-slides.md). Student review pending.

### AI-20261225-004 · K89-DOCS-04 · 25/12/2026 08:51 ICT · TV1 · hermes-tv1-20261225-085018-variants · Hermes Agent gpt-6.3-astra
Requested mechanisms, numeric comparison then selection. AI wrote compact_v2.tex changes using c79b8c4 and V2 E1/E3/E4. make -C latex slides public private-slides (0), python3 scripts/presentation/validate_documents.py (0); verified 58 E1 numbers per deck. No manual changes observed; acceptance, human review and commit pending.

### AI-20261225-005 · TV1 · K89-DOCS-05
[Transcript and publication scope](docs/ai_logs/hermes-tv1-20261225-090220-transcript.md).

### AI-20261226-001 · hermes-tv1-20261226-105832-hust · TV1 · 10:58–11:00 ICT
Hermes Agent (model unknown): TV1 confirmed FRC distribution and requested final HUST PDF and transcript. Published candidate uses unchanged assets and existing script. make -C latex slides (0); 27 titles matched, zero overflow. Human edits not observed, final student review and SHA pending.
