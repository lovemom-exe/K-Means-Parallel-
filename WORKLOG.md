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

## 07/12/2026 ICT — D-01-HUST

- Phiên `codex-tv1-20261207-135819-ict`, TV1/Codex, nhánh
  `feature/parallel-kmeans`, base `0a26571`. Khi bắt đầu, bundle HUST do TV1
  thêm là thay đổi local. Phạm vi chỉnh slide, Makefile và tài liệu liên quan.
- Thay khung mẫu bằng trang bìa nhóm 89, A1, A2, PCAM, giao thức đo, chỗ
  nhập kết quả, giới hạn, phân công, nguồn dữ liệu và hỏi đáp. Chọn biến thể
  xanh 16:9 theo cấu hình mẫu. Hai lệnh nạp kết quả A1/A2 vẫn dùng pipeline chung.
- Build thử lần đầu exit 0, có cảnh báo tên package do đường dẫn nạp.
  Chuyển đường dẫn tìm theme sang `TEXINPUTS` của target slides. Bản kiểm
  tra cuối `make -C latex check` exit 0 ở workspace và bản sao sạch,
  `pdfinfo`/ `pdftotext` exit 0, 16 trang 16:9 và hai phần chờ số liệu.
  Đối chiếu SHA style/PNG exit 0. Số liệu thật SKIP trong phiên này.
- Nhật ký AI-20261207-001. TV1 review nội dung và xác minh điều kiện phân phối
  theme. Chưa commit cho phần chỉnh slide.

## 07/12/2026 ICT — D-01-ROSTER

- Phiên `codex-tv1-20261207-142937-ict`, TV1/Codex, nhánh
  `feature/parallel-kmeans`, base `0a26571`. Tiếp tục trên working tree
  đang có thay đổi D-01-HUST.
- Ghi roster do TV1 cung cấp vào `latex/private/roster.local.tex` và thêm
  target Make riêng cho slide/report. Nhật ký công khai dùng TV1/TV2.
- `make -C latex private` và `make -C latex check` đều exit 0.
  `pdftotext`, `pdfinfo`, danh sách input `.fls` và `git check-ignore`
  xác nhận thông tin ở bản riêng và các PDF local nằm ngoài Git.
- Nhật ký AI-20261207-002, commit pending. TV1 giữ bản riêng và cùng TV2
  kiểm tra danh sách trước khi nộp.

## 12/12/2026 ICT — Parallel engineering stage

- Session `codex-lead-20261212-095333-ict`, start 09:53:33; Codex (GPT-6,
  precise variant unknown), lead-authorized parallel scope; AI-20261212-001.
- Branch `feature/parallel-kmeans`, base `0a26571`; pre-existing HUST/roster
  edits preserved, no algorithm files of the teammate modified, no Git history/index changes.
- Actual: 13 parallel prototypes (P12 pending), common Lloyd contract, fixed mode,
  independent oracle, uint8 mmap views, chunked lossless dtype/layout conversion,
  raw mmap/memory access, memory guard, bounded/resumable downloader and pilot tools.
- Release: 3/3 CTest, 702 oracle comparisons including Iris, 30 storage combinations,
  fixed mode all variants. ASan/UBSan 3/3 PASS; AVX2 3/3 PASS; portable fallback retained.
  Dynamic,3/close and guided,2/spread correctness PASS. SSE and final labels checked.
- TSan exit 66 warning; independent OpenMP reduction probe reproduces warning.
  Race gate remains unverified, no suppression or false PASS. perf absent exit 127/SKIP.
- Pilot A/B interrupted, raw retained. C fixed CPU mask 0–7, 78 configurations,
  156 OK trials, same SSE per dataset; one measured trial/config only, source download
  concurrent. Official summary rejects with exit 2; no ranking or LaTeX publication.
- Storage conversion/readback tests and source download tests in pytest; exact latest
  count and download state in RUNBOOK/HANDOFF. No full dtype copies generated by default.
- Initial long SIFT range intentionally stopped (130) after bandwidth degraded;
  resumed from verified header/tail at 997195776 bytes with 16MiB Range requests.
  Original prefix never treated as a verified final dataset while incomplete.
- Planned vs actual: full tournament, streaming and evidence-based hybrid not completed;
  no student manual coding, human review or official performance result claimed.
- Next: verify completed SIFT, representative large pilots, review contract/races,
  ablations, full tournament and clean revision; human owns commit/review/submission.

- Later refinement: P13 trace/final moved entirely to std::thread; small TSan run
  exits 0 with empty stderr. OpenMP warnings/gate remain unverified. Downloader
  switched from 16MiB sequential requests to four 1MiB bounded requests, ordered
  append and <=4MiB payload buffering; network progress improved.

- Stage closed 2026-12-12T10:21:46+07:00: SIFT10M verified; SIFT100K 26 configs/52 OK pilots;
  isolated-worker 10M/local and 5M/blocked pilots PASS (one update only), details in
  latest HANDOFF. First RSS records superseded honestly, raw preserved.
  Real u16 AoSoA SIFT equivalence PASS via mmap and memory. Infra 38 PASS.
  All active processes finished and path ownership released for next-agent claims.

## 2026-12-12T10:28:09+07:00 — PE-STATUS-REVIEW

Session `codex-lead-20261212-102737-ict` / Codex GPT-6 / lead-requested readiness clarification.
Read-only inspection verified current kernel map, dtype/layout support and saved
pilot evidence. No executable changes or new measurements. Updated task/AI log and
handoff with review map and server-transfer limits. Server CPU/OS unknown; 32GB
payload estimates are calculations, not server benchmark or memory guarantee.
AI-20261212-002; tests/server execution SKIP, commits pending; path ownership released.

## 13/12/2026 ICT · K89-ROCKY / hermes-tv1-20261213-2114
TV1 authorization: take over Parallel K-means, storage and experiments only.
Internal deadline 24/12/2026; defense 26/12/2026 (supersedes earlier planning dates).
Hermes is the only writer. No external coding workers. No commit, merge or push.
TV2 retains sequential K-means, Dot Product and official initializers.
A PASS: migration snapshot 0a26571 (feature/parallel-kmeans) retained 30 modified,
3 deleted and 88 untracked files. 635 entries compared before edits, Git fsck OK,
SIFT10M SHA256 3f92342f582ebe3aa50751be105791e11894c4caac5b9d3321999457c56b054d.
No laptop pilots imported as Rocky evidence. Official root is the HUST repository.
B PASS: fresh portable build-final, CTest 3/3, pip check and pytest infra 38/38,
702 reference comparisons for each of static and guided,4 (13 variants, Iris included).
C: see docs/PCAM.md for source review. Initial TSan probe failed to link (missing libtsan).
Next: K89-D hybrid/stream tests; K89-E build matrix; K89-F–I controlled measurements.
No official sequential speedup. Report and slides await review.

## K89-D/E · 13/12/2026 21:22 ICT

Implemented hybrid and raw block streaming. 14 methods; 756 comparisons per full
oracle invocation, 45 storage combinations on local and hybrid, multi-block tails.
CTest 3/3 per build; infra 40 passed including protocol checks. ASan with leak
checks + UBSan passed on this oracle suite. TSan/OpenMP SKIP, not PASS.
Six gated builds: final (Rocky default x86-64-v3), scalar, avx2, avx512, native,
no-simd (pragma off only). final and avx2 have identical SHA256 here.
Active single system service k89-rounds-a, job 244998383217, minhon, 20 GiB,
swap max 0. Next: K89-F–I; follow build-rocky/rocky89-a/progress.json. No concurrent
benchmark. Resume via the same runner and run ID after the service has exited.
No TV2 changes. No official sequential baseline. No LaTeX edits.

## K89-F–I · 13/12/2026 21:29 ICT · hermes-tv1-20261213-2114

Group 89, TV1. `feature/parallel-kmeans`, base 0a26571, dirty migration + Rocky
delta (no commits). Verified 7 builds × 3 CTests, independent oracle, pytest 42/42,
ASan/leak + UBSan and P13 TSan PASS; OpenMP TSan SKIP due to failing standalone
probe (66). `rocky89-a` job `244998383217` rc 0: 216 cases; `rocky89-b` job
`c5ed022a6f61` rc 0: 28 cases. Verified 174 official cells × 5 samples, 70 pilots
separate. Resume smoke skipped the completed first case and ran the second only.
P12 is proposed, not human-approved. See docs/ROCKY_RESULTS.md and docs/RUNBOOK.md.
No active benchmark or agent writer after this handoff. Do not restart runs or delete
build-rocky. TV1 review next: correctness, attribution, patch series and statistics.
TV2 must review integration of sequential and initializers when available. J: preserve
HUST theme, wait for TV1 before modifying report/slides. No push/merge/commit.

## K89-K · checkpoint 01 · 13/12/2026 23:29 ICT · hermes-tv1-20261213-K

TV1 approval is conditional, not final. One writer Hermes, no coding pool. Branch
`feature/parallel-kmeans` 0a26571, dirty/untracked; snapshot pre-K source.tar.gz
SHA256 `09fb1523c9d3f51a6dda558057b210616eee47fe2b1b66db99493b896ce5e70c`.
No commit, push, merge, new TV2 implementation or final publication.

- K1 PASS: `scripts/phase_k_audit.py` rc 0; 179 files, 7 bit-identical fresh binaries,
  174 official cases, 1044 raw incl warmup, 14 numeric table rows. Existing A/B kept.
- K2 PASS: `e3caa5ec66c0` rc 0. 4 full P12 cells (5 measured each), 7 affinity
  cells (10 each). SIFT1M pilot CAP at 300 retained; final 497/600 converged.
  P16/P8 reversal did not recur under the interleaved test. No causal claim.
- K3 PASS: all 13 controls gated, base hash identical to prior native. `66eb18410c7a`
  ablations and `03a28ac39e00` perf rc 0. 50 infrastructure tests PASS. TSan with
  Clang 22/libomp/Archer completed static, dynamic,4 and guided,4 (756 comparisons
  each); distinct from unsupported GCC probe, no proof of race freedom. Repro 210 cases.
- K4 IN PROGRESS at checkpoint: SIFT10M scale job `06e2aff13e0c`, independent unit
  `k89-k-sequence.service`, initial MainPID 2225935, 20 GiB, zero swap, one CPU
  benchmark at a time. Do not start a second writer or benchmark. Inspect live state,
  `build-k89/logs/sequence.{out,err}`, `build-k89/job-*.json`, `*/progress.json`,
  `reports/coverage.json` and `reports/measured.csv`. Sequence also requests compare,
  fixed K grid, SIFT5M and gated 10M full runs, dtype/layout/centers, K convergence,
  million controls and exploratory silhouette. Listed does NOT mean completed.
- Four learning notes under docs: ALGORITHM_WALKTHROUGH, HYBRID_EXPLAINED,
  PERFORMANCE_ANALYSIS and DEFENSE_QA. Next: inspect every group and any exceptions,
  verify raw and scale pairing, update notes based only on complete data; TV1 review.
  Sequential speedup/efficiency PENDING. No LaTeX release. Deadline 24/12, defense 26/12.

## K89-K · checkpoint 02 · 13/12/2026 23:45 ICT · hermes-tv1-20261213-K

PASS: 78 complete cells across 8 groups: 425 measured (360 uninstrumented and 65 perf),
78 warmups, 503 non-overlapping intervals. `scale` 06e2aff13e0c completed 15/15;
P12 P16 1656.480 ms (1 update + final), internal 5.818×. One P05 P8 sample coincided
with CPU15 chart rendering. Retained all records; separate P8 repeat 5e6bc67f6725
rc=0, three cells, same rank. `compare` 11bc166443fc and `kgrid` 82358112fb67 rc=0.
Inspect docs/PERFORMANCE_ANALYSIS.md §§6–7. No final winner or sequential claims.

Active as of checkpoint: independent `k89-k-sequence.service` / `five` 7a5abc1e4610,
minhon, 20 GiB max, swap disabled. Sequence checks 5M budget before 10M; later storage,
layout, K convergence, 1M controls and silhouette are not certified at this point.
Read current `reports/coverage.json`, progress, sample hashes and rc before accepting
results. The observer does not run benchmarks. Keep the project open, no generator
or writer changes during an active trial. No merge, push or changes to TV2/LaTeX.

## K89-K · checkpoint 03 · 14/12/2026 01:38 ICT (Rocky) · TV1 · hermes-tv1-20261214-K03

Approval is conditional. Continue on `feature/parallel-kmeans` base `0a26571`, dirty +
untracked. No commits, merge, push, new TV2 code or final LaTeX. Exact pre-K source,
status, history bundle and build recipes remain under `build-k89/snapshot/`.

- Replayed `scripts/phase_k_audit.py` rc 0: 179 source entries, seven matching builds,
  174 A/B cells, 1,044 stdout/JSON including warmups, 870 measured, 14 numeric table rows.
  Checked R1 geometric means and R4 extrema separately. A/B thermal clarification:
  84°C is the max snapshot including pilots, 81°C in official samples only.
- `PYTHONPATH=scripts .venv/bin/python -m pytest -q -p no:cacheprovider tests/infra`: 55 passed, rc 0.
  New independent K verifier checks markers, raw stdout, timing, trace, counters,
  exact memberships, thresholds and K masks; archive is not a final publication.
- 107/115 closed cells from 12 successful jobs; 677 disjoint intervals, 107 warmups +
  505 ordinary observations + 65 perf observations. Five/ten P12 jobs 7a5abc1e4610 /
  cb484d22584a, five valid convergence measurements each: 368 / 377 updates, median
  210.945 / 431.964 s (P8). Storage agreement on 23 cells across the three prefixes.
  Separate `kconv` + K8 full. See `docs/PERFORMANCE_ANALYSIS.md` §§8–11. New validated
  package `build-k89/phase-k-03.zip`, SHA256 8d1de621fd2ea3dc02254743d433fa808069af1791c7f4d4e82ef7bafa1d3367.
- Remains open: `million` ebb9183b8adf (8 control cases), optional silhouette and
  post-sequence validation. Some samples overlap CPU-capped read-only audit, test
  and packaging work: record this without dropping observations. The package uses
  only groups that had already finished before this continuation. Do not rerun them.
  No inference about absence of races or globally optimal K. TV2 baseline PENDING.

## 14/12/2026 ICT · K04 + DATA-SHARE-01 · hermes-tv1-20261214-share

- `feature/parallel-kmeans`, working tree on `0a26571` + pending source and untracked files. TV1 explicitly authorized conditional publication of this repository, including commits, feature push, datasets-v1, PR and merge after verification. No change to identity, no history rewrite, no TV2 work or final submission. No independent authorization to redistribute the local theme; leave its files and images offline.
- `k89-k-sequence` and `k89-k-independent04` exited successfully. `ebb9183b8adf` rc=0. `build-k89/checkpoint-04/verified.json`: deep=true, 115/115 configurations, 610 measured (incl. 65 perf), 115 warmups, 34,515 trace entries; 23 storage controls. SHA-256 of validated phase-k-04.zip: `704fa2caa2f0ec9e878d522d86a35b6e87a6cf5251cab8745e4b139ec7c70fee`. See PERFORMANCE_ANALYSIS §12. Do not rerun completed experiments.
- Preserved A/B + K evidence under `results/kmeans/verified` with 13 distinct center blobs, 289 cases, 1,480 measured samples, 1,769 raw rows including warmups; 2.048 sampled indices for exploratory SIFT100K silhouette. Host-specific absolute paths, personal identifiers, binary builds, private roster, full datasets and ZIPs are excluded from Git candidates. No TV2 baseline numbers.
- ZIP files prepared locally in `build-sharing/release/assets`. Source-only recovery (pinned generator + UCI/BIGANN), offline ZIP restore and no-network cached pass each verified. 18 datasets, 56 payload checks. GitHub Release not published. `scripts/fetch_all_data.py`, `scripts/replay_case.py`, `scripts/package_datasets.py`, `scripts/export_evidence.py` and tests are in the working tree.
- Validation: owner pytest 63 passed. Fresh anonymous checkout of main + local candidate overlay (NOT a post-merge clone), new venv, pip check, Release CTest 3/3, pytest 57 passed + 6 skipped for absent Rocky-only raw, oracle 756 comparisons. CLI dry-run 48 A1 and 69 A2 cases; not benchmark results. Replay `rocky89-a/21` matched recorded SSE. CLI seq and dot returned expected 78 (not implemented). Draft PDFs: 3-page report, 14-page public fallback and 17-page local HUST. No box overflow or missing glyphs; PDF bounds and renders checked.
- Git fetch saw main, feature/parallel-kmeans and feature/sequential-and-dot-product at the same base. GitHub CLI not authenticated, HTTPS dry-run refused without username, no configured Git name/email for owner. No Git identity changed. A protected-instruction update was not approved. No commit, push, tag, PR or merge yet. Keep the project open.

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

## 22/12/2026 ICT — Chốt task H-01 (Dot Product) sau đồng bộ `94fe6a0`

- Date/time + timezone: 22/12/2026 19:40–20:05 ICT (+07:00).
- Session ID / TV1 hoặc TV2 / tool-model: `antigravity-tv2-20261222-200133-ict` /
  TV2 / Antigravity (Gemini Helium (High)).
- Branch / base SHA / dirty state: `feature/sequential-and-dot-product`, đầu phiên
  ở `954f2d8` (sạch, chậm 3 commit so với `origin/feature/sequential-and-dot-product`),
  đã fast-forward lên `94fe6a0` (gồm PR #1 parallel K-means của TV1). Không merge `main`.
- Task ID và phạm vi file: chốt `H-01` -> `DONE`; cập nhật `AI_USAGE.md`, `TASKS.md`,
  `CONTRIBUTIONS.md`, `WORKLOG.md`, `docs/HANDOFF.md`, thêm
  `docs/ai_logs/antigravity-tv2-20261222-200133-ict.md`. Không sửa `src/dot_product/core.cpp`
  hay bất kỳ file thuật toán nào.
- Thay đổi thực tế:
  - Rà soát diff các commit `H-01` (`d1cbf1b`, `ef38967`, `790607f`, `90ffbf4`,
    `8c0d419`, `466d47d`, `954f2d8`), ghi nhận nhận xét thẩm mỹ nhỏ ở
    `src/dot_product/core.cpp` (không sửa code).
  - Tích hợp tuần tự 4 file log TV2 chưa gộp vào `AI_USAGE.md`:
    `AI-20261218-001` (`gemini-tv2-20261218-195000-ict.md`),
    `AI-20261218-002` (`gemini-tv2-20261218-231005.md`),
    `AI-20261218-003` (`gemini-tv2-20261218-235922-ict.md`),
    `AI-20261219-001` (`antigravity-tv2-20261219-001213-ict.md`),
    và thêm `AI-20261222-001` cho phiên chốt này.
  - Cập nhật `TASKS.md` (`H-01` -> `DONE`) và `CONTRIBUTIONS.md` (ghi rõ commit
    SHA thật, phân biệt tự viết vs AI hỗ trợ).
- Lệnh kiểm tra + exit code / PASS-FAIL-SKIP:
  - `git pull --ff-only`: **FAIL** (exit `1`, `schannel: SEC_E_UNTRUSTED_ROOT (0x80090325)`).
  - `git merge --ff-only origin/feature/sequential-and-dot-product`: **PASS** (exit `0`, `954f2d8..94fe6a0`).
  - Trên `954f2d8` (`C:\Strawberry\c\bin` đầu `PATH`):
    - `cmake --build --preset release --parallel`: **PASS** (exit `0`).
    - `ctest --preset release --output-on-failure`: **PASS**, 3/3 (`openmp_two_threads` 0.23s, `io_and_cli` 0.76s, `dot_product_correctness` 9.51s; tổng `10.55s`, exit `0`).
  - Trên `94fe6a0` (`C:\Strawberry\c\bin` đầu `PATH`):
    - `cmake --build --preset release --parallel`: **FAIL** tổng thể (exit `2`) vì `src/kmeans/parallel/storage.cpp:6` (từ bundle của TV1) include `<sys/mman.h>` không có trên Windows MinGW; target `dot_product.exe` build **PASS** (`[ 96%] Built target dot_product`).
    - `ctest --preset release -R "^(openmp_two_threads|dot_product_correctness)$" --output-on-failure`: `openmp_two_threads` **PASS** (0.05s); `dot_product_correctness` **FAIL** (exit `8`) ở 2 subtest (`n=3 f64le seq`, `dp-orthogonal n=2 csv seq`) chỉ do `timing_ms.compute == 0`. Chạy lại riêng `dot_product_correctness`: **FAIL** (exit `8`) ở 3 subtest (`n=1 f64le seq`, `dp-orthogonal n=2`, `dp-zero n=3`) cùng nguyên nhân `timing_ms.compute == 0` dưới độ phân giải `steady_clock` của Windows với `-O3`; mọi kiểm tra số học, cancellation, `N=10000`, đối chiếu chéo và 19 case lỗi đều **PASS**.
  - Linux/WSL2 & TSan với `libgomp`: **SKIP** (máy Windows chưa cài WSL2).
- Blocker và cách xử lý:
  - Lỗi chứng chỉ HTTPS khi `git pull`/`push` từ shell hiện tại (không bỏ qua SSL/TLS).
  - `src/kmeans/parallel/storage.cpp` chưa build được trên Windows MinGW (`<sys/mman.h>`) — giữ nguyên mã của TV1, bàn giao TV1 xử lý nếu cần build đa nền tảng hoặc chạy `kmeans` trên Linux.
  - `test_dot_product.py` dòng 187 kiểm tra `timing_ms.compute > 0` (theo `docs/DESIGN.md`) dễ dao động trên Windows với `n=1..3 seq` — giữ nguyên test, ghi rõ nguyên nhân để kiểm chứng lại trên Linux.
- AI_USAGE ID / CONTRIBUTIONS entry: `AI-20261218-001..003`, `AI-20261219-001`, `AI-20261222-001`; `CONTRIBUTIONS.md` §2.
- Commit/PR: pending trên `feature/sequential-and-dot-product` (không merge `main`).
- Bàn giao và next owner: TV2 bắt đầu `H-02` (K-means tuần tự, random init, test); TV1 hỗ trợ chạy kiểm chứng Linux/WSL2 cho `H-01` & benchmark `E-01` (nếu có Linux), đồng thời kiểm tra cổng Windows cho `storage.cpp` và cross-review `H-06`.

## 22/12/2026 ICT — Chốt hợp đồng thiết kế `v1.2` cho K-means tuần tự (H-02)

- Date/time + timezone: 22/12/2026 20:22–21:11 ICT (+07:00).
- Session ID / TV1 hoặc TV2 / tool-model: `antigravity-tv2-20261222-211034-ict` /
  TV2 / Antigravity (Gemini Helium (High)).
- Branch / base SHA / dirty state: `feature/sequential-and-dot-product`, base `febfaba` (sạch trước phiên).
- Task ID và phạm vi file: Chuẩn bị thiết kế cho `H-02` (`H-05` định hướng). Chỉnh `docs/DESIGN.md`, `AI_USAGE.md`, `WORKLOG.md`, `TASKS.md`, `CONTRIBUTIONS.md`, `docs/HANDOFF.md`, thêm `docs/ai_logs/antigravity-tv2-20261222-211034-ict.md`. Không sửa code thuật toán hay build files.
- Thay đổi thực tế:
  - Phân tích/so sánh 7 hạng mục thiết kế đối chiếu với `docs/DESIGN.md` (`v1`/`v1.1`), `include/group89/core.hpp` và code song song hiện có (`lloyd.cpp`, `iteration.hpp`, `assignment.cpp`, `local_reduction.cpp`, `main.cpp`).
  - TV2 chốt và ghi nhận mục `v1.2` vào `docs/DESIGN.md` (giữ nguyên toàn bộ lịch sử cũ): squared Euclidean + lowest-index tie, empty cluster unchanged, max displacement `<= tol` (`max_iter=100`, `tol=1e-4`, `--fixed-iterations`), `double` + `size_t` + không `N×K` + hỗ trợ `input.storage`, ưu tiên `--initial-centers` / `random` không lặp / `kmeans++` `D(x)²` với `std::mt19937_64(seed)`, `inertia_trace` sau update + `final_assignment` cuối, timer bao chứa như `v1.1` và `seq` fused 1-pass (`accumulation_ms = 0`).
  - Ghi nhận đồng bộ `AI-20261222-002` (kèm cập nhật SHA commit `febfaba` cho `AI-20261222-001` đã tồn tại).
- Lệnh kiểm tra + exit code / PASS-FAIL-SKIP:
  - `git status --short --branch` / `git diff --check`: kiểm tra sau khi ghi file (không lỗi whitespace).
  - Build/test thuật toán K-means: **SKIP** (chỉ chỉnh Markdown; `seq` vẫn `NOT_IMPLEMENTED`).
- Blocker và cách xử lý: Lưu ý lỗi chứng chỉ HTTPS (`SEC_E_UNTRUSTED_ROOT`) có thể chặn `git push` trên máy TV2; sẽ thử push bình thường (không tắt kiểm tra SSL) và báo thực tế nếu bị chặn.
- AI_USAGE ID / CONTRIBUTIONS entry: `AI-20261222-002`; `CONTRIBUTIONS.md` §2.
- Commit/PR: `docs: record TV2 design contract v1.2 for sequential K-means` trên `feature/sequential-and-dot-product` (không merge `main`).
- Bàn giao và next owner: TV1 cross-review `docs/DESIGN.md v1.2` và xác nhận quyền ghi `src/kmeans/core.cpp`; TV2 bắt đầu triển khai `H-02`.

## 22/12/2026 ICT — Bước 1 khung K-means tuần tự (`H-02`)

- Date/time + timezone: 22/12/2026 23:11–23:29 ICT (+07:00).
- Session ID / TV1 hoặc TV2 / tool-model: `antigravity-tv2-20261222-232900-ict` /
  TV2 / Antigravity (Gemini Neon (High) lượt 1; Gemini Helium (Medium) lượt 2).
- Branch / base SHA / dirty state: `feature/sequential-and-dot-product`, base `08416f3` (ahead 1 so với `origin/feature/sequential-and-dot-product`).
- Task ID và phạm vi file: `H-02` bước 1. Tạo `include/group89/sequential.hpp`, `src/kmeans/sequential/sequential.cpp`; cập nhật `AI_USAGE.md`, `CONTRIBUTIONS.md`, `TASKS.md`, `WORKLOG.md`, `docs/HANDOFF.md`, thêm `docs/ai_logs/antigravity-tv2-20261222-232900-ict.md`. Không sửa `src/kmeans/core.cpp`, `src/kmeans/main.cpp`, `src/kmeans/parallel/*` hay `CMakeLists.txt`.
- Thay đổi thực tế:
  - Khai báo `point_at`, `init_random_centers`, `run_sequential_kmeans` trong `namespace group89`.
  - Cài đặt `point_at` cho cả `input.storage` (nhánh nhanh `contiguous_u8` và `storage->value(i, j)`) và `input.points` row-major.
  - Cài đặt validation đúng `docs/DESIGN.md v1.2` (ném `std::invalid_argument`, chống tràn `size_t`, quét `std::isfinite` cho `input.points` và `input.initial_centers`).
  - Để thân `init_random_centers` và Lloyd ở dạng placeholder (`{}` / `std::nullopt`).
  - Bổ sung ghi nhận `TV2`, cập nhật SHA `08416f3` cho `AI-20261222-002`, thêm `AI-20261222-003`.
- Lệnh kiểm tra + exit code / PASS-FAIL-SKIP:
  - `g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude -c src/kmeans/sequential/sequential.cpp -o <temp>.o` (`C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, 0 warning).
  - `git diff --check`: **PASS** (exit `0`).
  - Build/CTest toàn target `kmeans`: **SKIP** (chưa nối `core.cpp`/`CMakeLists.txt`; `storage.cpp` cần Linux/WSL2 do `<sys/mman.h>`).
- Blocker và cách xử lý: `git push` có thể gặp lỗi chứng chỉ HTTPS (`SEC_E_UNTRUSTED_ROOT`) trên máy TV2; thử push bình thường và báo kết quả thực tế.
- AI_USAGE ID / CONTRIBUTIONS entry: `AI-20261222-003`; `CONTRIBUTIONS.md` §2.
- Commit/PR: `feat(kmeans): add TV2 sequential scaffold and v1.2 validation` trên `feature/sequential-and-dot-product` (không merge `main`).
- Bàn giao và next owner: TV2 triển khai tiếp `H-02` P2 (`init_random_centers`) và P3 (Lloyd fused 1-pass), rồi thống nhất với TV1 nối `src/kmeans/core.cpp` và `CMakeLists.txt`.

## 22/12/2026 ICT — TV2 hoàn thiện `init_random_centers` và Lloyd fused 1-pass (`H-02` bước 2–3)

- Date/time + timezone: 22/12/2026 23:32–23:59 ICT (+07:00).
- Session ID / TV1 hoặc TV2 / tool-model: `antigravity-tv2-20261222-235842-ict` /
  TV2 / Antigravity (Gemini Neon (High) lượt hướng dẫn/review; Gemini Helium (Medium) lượt nhật ký & commit/push).
- Branch / base SHA / dirty state: `feature/sequential-and-dot-product`, base `c9764e4` (đã đồng bộ với `origin/feature/sequential-and-dot-product`).
- Task ID và phạm vi file: `H-02` bước 2–3. Code do TV2 tự sửa/lưu trong `src/kmeans/sequential/sequential.cpp` (agent không sửa file C++). Agent cập nhật `AI_USAGE.md`, `CONTRIBUTIONS.md`, `TASKS.md`, `WORKLOG.md`, `docs/HANDOFF.md` và thêm `docs/ai_logs/antigravity-tv2-20261222-235842-ict.md`.
- Thay đổi thực tế:
  - AI từ chối tự viết code thuật toán theo `AGENTS.md`/`PROJECT_PLAN_AGENT.md`, cung cấp hướng dẫn thiết kế Sparse Partial Fisher–Yates $O(k)$ và checklist biên.
  - TV2 tự triển khai `init_random_centers` (không lặp, `std::mt19937_64(seed)`, kiểm tra `std::isfinite`, comment `libstdc++`/`libc++`), ưu tiên `input.initial_centers`, giữ `kmeans++` trả `std::nullopt`, và vòng lặp Lloyd tuần tự fused 1-pass (`for_each_point_row`, `find_nearest_center`, cụm rỗng giữ nguyên, `count_sum == n`, `inertia_trace`, `final_assignment`, `timing_ms` khớp `lloyd.cpp`).
  - TV2 áp dụng 5 góp ý review từ AI (dùng lại `group89/input.hpp`, comment STL, `std::fill` trước `assign_start`, bỏ `row_buf.resize(d)` dư, kiểm tra `non_finite_dist` ngoài vòng `K`).
- Lệnh kiểm tra + exit code / PASS-FAIL-SKIP:
  - `g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude -c src/kmeans/sequential/sequential.cpp -o <temp>.o` (`C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, 0 warning).
  - `git diff --check`: **PASS** (exit `0`).
  - Unit test correctness & build/CTest toàn target `kmeans`: **SKIP** (chưa viết test và chưa nối `core.cpp`/`CMakeLists.txt`).
- Blocker và cách xử lý: Còn 2 lưu ý nhỏ (thiếu newline cuối tệp dòng 394; biên `1e200` khớp `iteration.hpp`). `git push` có thể gặp lỗi chứng chỉ HTTPS trên máy TV2; thử push bình thường và báo kết quả thực tế.
- AI_USAGE ID / CONTRIBUTIONS entry: `AI-20261222-004` (kèm gắn `c9764e4` vào `AI-20261222-003`); `CONTRIBUTIONS.md` §2.
- Commit/PR: `feat(kmeans): implement TV2 sequential Lloyd and random init` trên `feature/sequential-and-dot-product` (không merge `main`).
- Bàn giao và next owner: TV2/AI hỗ trợ viết unit test correctness cho `H-02` (chạy trên Windows MinGW không vướng `<sys/mman.h>` của `storage.cpp`); thống nhất với TV1 trước khi nối `src/kmeans/core.cpp` và `CMakeLists.txt`.

## 23/12/2026 ICT — Bộ unit test correctness C++17 độc lập cho K-means tuần tự (`H-02`)

- Date/time + timezone: 23/12/2026 00:02–00:06 ICT (+07:00).
- Session ID / TV1 hoặc TV2 / tool-model: `antigravity-tv2-20261223-000500-ict` /
  TV2 / Antigravity (Gemini Neon (Medium)).
- Branch / base SHA / dirty state: `feature/sequential-and-dot-product`, base `052bc32` (đã đồng bộ với `origin/feature/sequential-and-dot-product`).
- Task ID và phạm vi file: `H-02` correctness tests. Tạo `tests/correctness/test_sequential_kmeans.cpp`; cập nhật `AI_USAGE.md`, `CONTRIBUTIONS.md`, `TASKS.md`, `WORKLOG.md`, `docs/HANDOFF.md`, thêm `docs/ai_logs/antigravity-tv2-20261223-000500-ict.md`. Không sửa `src/kmeans/sequential/sequential.cpp`, `src/kmeans/core.cpp`, `src/kmeans/parallel/*` hay `CMakeLists.txt`.
- Thay đổi thực tế:
  - Tạo `tests/correctness/test_sequential_kmeans.cpp` với 11 nhóm test độc lập (kèm stub test-only cho `PointStorage::value()` để link trực tiếp trên Windows MinGW không vướng `<sys/mman.h>` của `storage.cpp`): `known_clusters` (cả `emit_solution=true/false`), `k_equals_1`, `k_equals_n`, `empty_cluster_retention`, `tie_breaking_lowest_index`, `duplicate_points`, `fixed_iterations_and_tol_zero`, `init_random_centers` (không lặp cho `K=1/8/N`, quyết định theo `seed`, ưu tiên `initial_centers` ngay cả khi `init="kmeans++"`), `u8_storage` (AoS `contiguous_u8`, SoA `value()`, và `NaN` storage), `kmeans_pp_returns_nullopt`, và `invalid_arguments` (tất cả điều kiện biên `v1.2`).
  - Gắn SHA `052bc32` vào `AI-20261222-004` và `CONTRIBUTIONS.md`, bổ sung `AI-20261223-001`.
- Lệnh kiểm tra + exit code / PASS-FAIL-SKIP:
  - `g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude tests/correctness/test_sequential_kmeans.cpp src/kmeans/sequential/sequential.cpp src/common/input.cpp -o <temp>.exe` (`C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, 0 warning).
  - Chạy `<temp>.exe`: **PASS**, **11/11** (`known_clusters`, `k_equals_1`, `k_equals_n`, `empty_cluster_retention`, `tie_breaking_lowest_index`, `duplicate_points`, `fixed_iterations_and_tol_zero`, `init_random_centers`, `u8_storage`, `kmeans_pp_returns_nullopt`, `invalid_arguments`, exit `0`).
  - `git diff --check`: **PASS** (exit `0`).
  - Build/CTest toàn target `kmeans` & đối chiếu chéo trên Linux/WSL2: **SKIP** (chưa nối `core.cpp`/`CMakeLists.txt`).
- Blocker và cách xử lý: `git push` có thể gặp lỗi chứng chỉ HTTPS trên máy TV2; thử push bình thường và báo kết quả thực tế.
- AI_USAGE ID / CONTRIBUTIONS entry: `AI-20261223-001`; `CONTRIBUTIONS.md` §2.
- Commit/PR: `test(kmeans): add standalone H-02 sequential correctness unit tests` (`e8ddf95`) trên `feature/sequential-and-dot-product` (không merge `main`).
- Bàn giao và next owner: TV1 cross-review `docs/DESIGN.md v1.2` và thống nhất thời điểm nối `src/kmeans/core.cpp` + đăng ký CTest trong `CMakeLists.txt`; TV2 tiếp tục `H-05` (`kmeans++`) sau khi chốt tích hợp `H-02`.

## 23/12/2026 ICT — TV2 triển khai K-means++ (`init_kmeans_pp_centers`, `H-05`)

- Date/time + timezone: 23/12/2026 00:15–00:48 ICT (+07:00).
- Session ID / TV1 hoặc TV2 / tool-model: `antigravity-tv2-20261223-004638-ict` /
  TV2 / Antigravity (Gemini Carbon (High) lượt thiết kế; Gemini Helium (High) lượt từ chối tự viết code theo `AGENTS.md`; Gemini Neon (Medium/High) các lượt review, đề xuất tối ưu, kiểm chứng biên dịch và cập nhật nhật ký/commit/push).
- Branch / base SHA / dirty state: `feature/sequential-and-dot-product`, base `e8ddf95` (đã đồng bộ với `origin/feature/sequential-and-dot-product`).
- Task ID và phạm vi file: `H-05` (khởi tạo `init_kmeans_pp_centers`). Code do TV2 tự sửa và lưu trong `include/group89/sequential.hpp` (28 dòng) và `src/kmeans/sequential/sequential.cpp` (535 dòng); agent **không** sửa file C++. Agent cập nhật `AI_USAGE.md`, `CONTRIBUTIONS.md`, `TASKS.md`, `WORKLOG.md`, `docs/HANDOFF.md` và thêm `docs/ai_logs/antigravity-tv2-20261223-004638-ict.md`. Không sửa `AGENTS.md`, `PROJECT_PLAN_AGENT.md`, `src/kmeans/core.cpp`, `src/kmeans/main.cpp`, `src/kmeans/parallel/*`, `CMakeLists.txt` hay `tests/correctness/test_sequential_kmeans.cpp`.
- Thay đổi thực tế:
  - AI lập bản thiết kế & checklist biên `H-05` theo `docs/DESIGN.md v1.2` mục 5; từ chối yêu cầu tự code thuật toán theo `AGENTS.md` / `PROJECT_PLAN_AGENT.md` §0; review `sequential.hpp` và 2 phiên bản `sequential.cpp` kèm 3 gợi ý tối ưu (`copy_point_row` fast-path dùng chung cho cả `random` và `kmeans++`, bỏ đọc thừa `is_chosen` trong vòng roulette wheel, thoát sớm nhánh suy biến `sum_dist_sq == 0.0` bằng `remaining` + partial Fisher–Yates).
  - TV2 tự triển khai và lưu `init_kmeans_pp_centers` (và helper `copy_point_row`, `init_kmeans_pp_centers_unchecked`), nối vào nhánh `options.init == "kmeans++"` trong `run_sequential_kmeans`, giữ nguyên thứ tự ưu tiên tuyệt đối `input.initial_centers` và không cấp phát ma trận `N×K`.
  - Gắn SHA `e8ddf95` vào `AI-20261223-001` và `CONTRIBUTIONS.md`; bổ sung `AI-20261223-002` và cập nhật `H-05` sang `DOING`.
- Lệnh kiểm tra + exit code / PASS-FAIL-SKIP:
  - `g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude -c src/kmeans/sequential/sequential.cpp -o <temp>.o` (`C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, 0 warning).
  - Biên dịch & chạy bộ test `H-02` cũ `tests/correctness/test_sequential_kmeans.cpp` cùng `sequential.cpp` mới: biên dịch **PASS** (exit `0`, 0 warning); chạy **10/11 PASS**, **1 FAIL** (`kmeans_pp_returns_nullopt: CHECK FAILED at line 535: !res.has_value()`, exit `1` — đúng kỳ vọng vì `kmeans++` giờ trả `KMeansResult` hợp lệ thay vì `std::nullopt`).
  - `git diff --check`: **PASS** (exit `0`).
  - Unit test chuyên biệt cho `H-05`, build/CTest toàn target `kmeans` & đối chiếu trên Linux/WSL2: **SKIP**.
- Blocker và cách xử lý: Còn lưu ý nhỏ cả `sequential.hpp` và `sequential.cpp` thiếu newline cuối tệp; bộ test `tests/correctness/test_sequential_kmeans.cpp` cần được cập nhật ở bước tiếp theo để thay `kmeans_pp_returns_nullopt` bằng bộ test đầy đủ cho `H-05`.
- AI_USAGE ID / CONTRIBUTIONS entry: `AI-20261223-002`; `CONTRIBUTIONS.md` §2.
- Commit/PR: `feat(kmeans): implement TV2 K-means++ initializer (H-05)` trên `feature/sequential-and-dot-product` (không merge `main`).
- Bàn giao và next owner: TV2 (+ AI hỗ trợ test) cập nhật `tests/correctness/test_sequential_kmeans.cpp` cho `H-05` và chạy PASS toàn bộ trên MinGW GCC; TV1 cross-review `docs/DESIGN.md v1.2` và thống nhất thời điểm nối `src/kmeans/core.cpp` + đăng ký CTest trong `CMakeLists.txt`.

## 23/12/2026 · K89-FINAL-INTEGRATION-01 · hermes-tv1-20261223-224129-final01

TV1 requested isolated integration QA. No merge, commit or push. Standalone
10/11 → 14/14; Release, Debug, ASan+UBSan CTest each 6/6. Direct seq vs all
14 parallel variants passed. pytest 59 passed / 6 skipped. Independent CLI
gate exit 78: 6 passed / 21 blocked. A1 and A2 small pilots only; native
initializer pilot blocked. TV1 core work pending; see docs/FINAL_INTEGRATION.md.

## K89-FINAL-INTEGRATION-02 · 23/12/2026 · hermes-tv1-20261223-230127-final02

TV1-authorized Hermes integration: original release gate reproduced exit 78
(6 passed, 21 blocked); wired the existing seq API and both TV2 initializers.
Release/Debug/ASan+UBSan CTest 6/6 each; CLI gate 27/27 each. Standalone 14/14,
Dot Product 7/7, oracle 756, API 42/42, explicit CLI 42/42 identical to before.
pytest 59 passed/6 skipped. Native pilot 30 valid trials, 6 warmups. No official
run or Git publication. TV1 review pending; see AI-20261223-004 and HANDOFF.

## K89-FINAL-INTEGRATION-03 · 23/12/2026 · hermes-tv1-20261223-233524-final03

Release/Debug/ASan+UBSan CTest 6/6 and CLI 27/27 per build. Sequential 14/14,
Dot 7/7, oracle 756, direct comparison 42/42, pytest 59 passed/6 evidence skips.
Static review identified a P13 affinity problem in E1. A separate runtime CPU mask
check observed two logical CPUs of one core under spread/cores. This was not a
timing run. No algorithm, test or runner changes. No stage, commit, push or PR.

## K89-FINAL-INTEGRATION-04/04B · 23/12/2026 · TV1

Hermes runner preflight: tests initially red on missing env/replay helpers, then
63 infrastructure passes, 6 evidence skips. Three CTest builds 6/6, CLI 27/27.
P13 workers now eligible for 16 logical CPUs instead of two sibling CPUs.
Local runner validation pilots only before commit; no timing claims here.
Full run logging and final disposition external to avoid changing measured SHA.

## 24/12/2026 ICT — Audit, cross-review và đồng bộ tài liệu H-02 (`REVIEW PENDING`)

- Date/time + timezone: 24/12/2026 09:08–09:11 ICT (+07:00).
- Session ID / TV1 hoặc TV2 / tool-model: `antigravity-tv2-20261224-091029-ict` / TV2 (chủ sở hữu `H-02`; chờ TV1/TV2 ký duyệt) / Antigravity (Gemini Helium (High)).
- Branch / base SHA / dirty state: `feature/final-integration` (tracking `origin/feature/final-integration`), HEAD `c79b8c4` (sạch đầu phiên; xác minh `61a3dc2` và `8b3d777` đều là tổ tiên).
- Task ID và phạm vi file: `H-02` (chỉ đọc C++/`CMakeLists.txt`; cập nhật `docs/DESIGN.md`, `TASKS.md`, `CONTRIBUTIONS.md`, `AI_USAGE.md`, `WORKLOG.md`, `docs/HANDOFF.md`, thêm `docs/ai_logs/antigravity-tv2-20261224-091029-ict.md`). Không sửa file C++, `CMakeLists.txt` hay test.
- Thay đổi thực tế:
  - Hoàn thành audit (a)–(i) đối chiếu `docs/DESIGN.md v1.2` với `include/group89/sequential.hpp`, `src/kmeans/sequential/sequential.cpp`, `src/kmeans/core.cpp`, `src/kmeans/parallel/lloyd.cpp`, `tests/correctness/test_sequential_kmeans.cpp`, `CMakeLists.txt`. Không phát hiện lỗi chặn correctness ở `seq`/`random`.
  - Ghi nhận lưu ý nhỏ: 2 file C++ (`sequential.hpp`, `sequential.cpp`) vẫn thiếu newline cuối tệp; `lloyd.cpp:21` thiếu kiểm tra `contiguous_u8 && !u8` khi truyền tâm ngoài; kiểm tra `std::isfinite` lazy cho non-contiguous storage; hành vi `+inf` trong `find_nearest_center` khớp `iteration.hpp`; `CMakeLists.txt:82-84` (`sequential_test`) chưa đặt `-Wall -Wextra -Wpedantic` tường minh; mục `H-05` trong `TASKS.md`/`CONTRIBUTIONS.md` cần đồng bộ riêng.
  - Đồng bộ trạng thái `H-02` thành `DOING · chờ ký duyệt TV1/TV2` (`REVIEW PENDING`), giữ nguyên lịch sử cũ.
- Lệnh kiểm tra + exit code / PASS-FAIL-SKIP:
  - `git merge-base --is-ancestor 61a3dc2 HEAD` & `8b3d777 HEAD`: **PASS** (exit `0`).
  - `g++ --version` (`C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, MinGW-W64 GCC `13.2.0`).
  - Kiểm tra EOF newline bằng Python (`sequential.hpp`, `sequential.cpp`): **PASS** (exit `0`, cả hai `ends_with_nl=False`).
  - `g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude tests/correctness/test_sequential_kmeans.cpp src/kmeans/sequential/sequential.cpp src/common/input.cpp -o "$env:TEMP\test_sequential_kmeans.exe"`: **PASS** (exit `0`, 0 warning).
  - `& "$env:TEMP\test_sequential_kmeans.exe"`: **PASS** (exit `0`, **14/14 passed**).
  - `wsl --list --quiet`: WSL chưa cài trên host Windows; Linux `cmake --build`, `ctest`, `check_final_cli.py`, và build target `kmeans` tổng thể (`src/kmeans/parallel/storage.cpp:6` dùng `<sys/mman.h>`): **SKIP**.
  - `git diff --check`: chạy kiểm tra cuối phiên sau khi ghi tài liệu.
- Blocker và cách xử lý: Host Windows chưa cài WSL2 nên các test tích hợp Linux chỉ giữ trạng thái `SKIP` ở phiên này (bằng chứng Rocky lịch sử ở `docs/FINAL_INTEGRATION.md`). Chờ TV1/TV2 ký xác nhận cross-review trước khi chuyển `H-02` → `DONE`.
- AI_USAGE ID / CONTRIBUTIONS entry: `AI-20261224-001`; `CONTRIBUTIONS.md` §2.
- Commit/PR: pending (chưa tự commit, push, merge).
- Bàn giao và next owner: TV1/TV2 review, ký duyệt `H-02`/`v1.2`, quyết định sửa 2 EOF newline, đồng bộ `H-05`, ký cross-review `H-06` và cập nhật slide/LaTeX.

## 24/12/2026 ICT — Audit, cross-review và đồng bộ tài liệu H-05 (`REVIEW PENDING`)

- Date/time + timezone: 24/12/2026 09:14–09:17 ICT (+07:00).
- Session ID / TV1 hoặc TV2 / tool-model: `antigravity-tv2-20261224-091600-ict` / TV2 (chủ sở hữu `H-05`; chờ TV1/TV2 ký duyệt) / Antigravity (Gemini Helium (High)).
- Branch / base SHA / dirty state: `feature/final-integration` (tracking `origin/feature/final-integration [ahead 1]`), HEAD `ebe8a25` (sạch đầu phiên; xác minh `61a3dc2`, `8b3d777`, `c79b8c4` đều là tổ tiên; tài liệu `H-02` đã được commit ở `ebe8a25`).
- Task ID và phạm vi file: `H-05` (chỉ đọc C++, test và `CMakeLists.txt`; cập nhật `TASKS.md`, `CONTRIBUTIONS.md`, `docs/DESIGN.md`, `AI_USAGE.md`, `WORKLOG.md`, `docs/HANDOFF.md`, thêm `docs/ai_logs/antigravity-tv2-20261224-091600-ict.md`). Không sửa file C++, `CMakeLists.txt` hay `tests/correctness/test_sequential_kmeans.cpp`.
- Thay đổi thực tế:
  - Hoàn thành audit (a)–(j) đối chiếu `docs/DESIGN.md v1.2` (§3, §5) với `sequential.hpp`, `sequential.cpp`, `core.cpp`, `parallel/lloyd.cpp`, `test_sequential_kmeans.cpp`, `compare_kmeans.cpp`, `check_final_cli.py`, `CMakeLists.txt`. Không phát hiện lỗi chặn correctness.
  - Ghi nhận khoảng trống kiểm thử đề xuất (`u8`/SoA/NaN qua `init_kmeans_pp_centers`, tràn `+inf` ném `std::runtime_error`, underflow/trọng số rất nhỏ, kiểm tra định hướng xác suất $D(x)^2$, `invalid_arguments` cho `init_kmeans_pp_centers`, replay hội tụ đa vòng) và tình trạng thiếu benchmark `E6` chính thức (`results/kmeans/` chỉ có `verified`).
  - Ghi nhận lưu ý nhỏ không chặn: `sequential.hpp` và `sequential.cpp` thiếu EOF newline; `lloyd.cpp:21` thiếu check `contiguous_u8 && !u8` khi có tâm ngoài; lazy `isfinite` cho storage không liên tục; hành vi `+inf` trong `find_nearest_center` khớp `iteration.hpp`; `sequential_test` chưa gắn `-Wall -Wextra -Wpedantic`.
  - Đồng bộ `H-05` trong `TASKS.md` (giữ `DOING · chờ ký duyệt TV1/TV2 (REVIEW PENDING)`), `CONTRIBUTIONS.md` (thay `pending` bằng `61a3dc2`, `8b3d777`, tách bạch phần TV2 tự viết với phần AI hỗ trợ) và `docs/DESIGN.md` (`v1.2 §5`).
- Lệnh kiểm tra + exit code / PASS-FAIL-SKIP:
  - `git merge-base --is-ancestor 61a3dc2 HEAD` / `8b3d777 HEAD` / `c79b8c4 HEAD`: **PASS** (exit `0`).
  - `g++ --version` (`C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, MinGW-W64 GCC `13.2.0`).
  - Kiểm tra EOF newline bằng Python trên 8 file `H-05`: **PASS** (exit `0`; `sequential.hpp` và `sequential.cpp` `ends_with_nl=False`, 6 file còn lại `True`).
  - `g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude tests/correctness/test_sequential_kmeans.cpp src/kmeans/sequential/sequential.cpp src/common/input.cpp -o "$env:TEMP\test_sequential_kmeans.exe"`: **PASS** (exit `0`, 0 warning).
  - `& "$env:TEMP\test_sequential_kmeans.exe"`: **PASS** (exit `0`, **14/14 passed** gồm 4/4 `pp_*`).
  - `wsl --list --quiet`: exit `1` (chưa cài WSL2 trên host Windows); Linux `cmake --build`, `ctest`, `check_final_cli.py`, và build target `kmeans` tổng thể trên Windows (`src/kmeans/parallel/storage.cpp:6` dùng `<sys/mman.h>`): **SKIP**.
  - `git diff --check`: chạy kiểm tra cuối phiên sau khi ghi tài liệu.
- Blocker và cách xử lý: Host Windows chưa cài WSL2 nên các kiểm tra tích hợp Linux là `SKIP` ở phiên này (bằng chứng Rocky lịch sử ở `docs/FINAL_INTEGRATION.md`); benchmark `E6` chính thức chưa chạy; giữ `H-05` là `DOING · chờ ký duyệt TV1/TV2 (REVIEW PENDING)` cho đến khi có xác nhận người review.
- AI_USAGE ID / CONTRIBUTIONS entry: `AI-20261224-002`; `CONTRIBUTIONS.md` §2.
- Commit/PR: pending (chưa tự commit, push, merge).
- Bàn giao và next owner: TV1/TV2 ký duyệt `H-02`/`H-05`, duyệt có bổ sung test biên `H-05` hay không, quyết định chạy `E6` trên Linux, ký cross-review `H-06`, xử lý 2 EOF newline nếu muốn, và cập nhật slide/LaTeX.

## 24/12/2026 ICT — TV2 duyệt đóng H-02/H-05, thêm 6 test biên H-05 & EOF newline

- Date/time + timezone: 24/12/2026 09:20–09:23 ICT (+07:00).
- Session ID / TV1 hoặc TV2 / tool-model: `antigravity-tv2-20261224-092200-ict` / TV2 / Antigravity (Gemini Helium (High)).
- Branch / base SHA / dirty state: `feature/final-integration` (tracking `origin/feature/final-integration [ahead 1]`), HEAD `ebe8a25` (nối tiếp trên working tree đã có tài liệu audit `H-05` từ `antigravity-tv2-20261224-091600-ict`).
- Task ID và phạm vi file: `H-02`, `H-05`. Chỉnh `include/group89/sequential.hpp` (EOF newline), `src/kmeans/sequential/sequential.cpp` (EOF newline), `tests/correctness/test_sequential_kmeans.cpp` (+6 nhóm test biên `H-05`), `TASKS.md`, `CONTRIBUTIONS.md`, `docs/DESIGN.md`, `AI_USAGE.md`, `WORKLOG.md`, `docs/HANDOFF.md`, thêm `docs/ai_logs/antigravity-tv2-20261224-092200-ict.md`. Không sửa logic thuật toán.
- Thay đổi thực tế:
  - Thêm EOF newline (`\r\n`) cho `sequential.hpp` (950→952 B) và `sequential.cpp` (20746→20748 B).
  - Thêm helper `CHECK_RUNTIME_ERROR` và 6 nhóm test biên `H-05` vào `test_sequential_kmeans.cpp` (31768→44833 B): `pp_u8_storage_and_nan`, `pp_overflow_runtime_error`, `pp_underflow_and_tiny_weights`, `pp_d2_probability_bias`, `pp_invalid_arguments`, `pp_multicluster_convergence_replay`.
  - Cập nhật `H-02` và `H-05` sang `DONE` theo phê duyệt đóng của TV2 (ghi rõ TV1 cross-review, Linux CTest và `E6` chính thức còn chờ ở `H-06`/`E-02`).
- Lệnh kiểm tra + exit code / PASS-FAIL-SKIP:
  - Python kiểm tra EOF newline: `sequential.hpp`, `sequential.cpp`, `test_sequential_kmeans.cpp` đều `ends_with_nl=True` (exit `0`).
  - `g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude tests/correctness/test_sequential_kmeans.cpp src/kmeans/sequential/sequential.cpp src/common/input.cpp -o "$env:TEMP\test_sequential_kmeans.exe"` (`C:\Strawberry\c\bin` đầu `PATH`, GCC `13.2.0`): **PASS** (exit `0`, 0 warning).
  - `& "$env:TEMP\test_sequential_kmeans.exe"`: **PASS** (exit `0`, **20/20 passed**).
  - Linux `cmake`/`ctest`/`check_final_cli.py`: **SKIP** (host Windows chưa cài WSL2).
  - `git diff --check`: kiểm tra cuối phiên sau khi ghi tài liệu.
- Blocker và cách xử lý: TV1 cross-review, chạy lại CTest Linux cho bản 20/20 và benchmark `E6` chính thức chưa thực hiện trên host Windows này.
- AI_USAGE ID / CONTRIBUTIONS entry: `AI-20261224-003`; `CONTRIBUTIONS.md` §2.
- Commit/PR: pending (chưa tự commit, push, merge).
- Bàn giao và next owner: TV2/TV1 review diff & commit, TV1 chạy lại CTest Linux (20/20), quyết định chạy `E6`, ký cross-review `H-06` và cập nhật slide/LaTeX.

## 24/12/2026 ICT — Audit môi trường & cổng runner E-01 trên Windows (`BLOCKED`)

- Date/time + timezone: 24/12/2026 09:30–09:35 ICT (+07:00).
- Session ID / TV1 hoặc TV2 / tool-model: `antigravity-tv2-20261224-093317-ict` / TV2 / Antigravity (Gemini).
- Branch / base SHA / dirty state: `feature/final-integration` (tracking `origin/feature/final-integration`), HEAD `d533476` (sạch trước phiên, `git diff --check` exit `0`).
- Task ID và phạm vi file: `E-01` (audit & kiểm tra cổng runner). Chỉ cập nhật `docs/ai_logs/antigravity-tv2-20261224-093317-ict.md`, `AI_USAGE.md`, `WORKLOG.md`, `TASKS.md`, `CONTRIBUTIONS.md`, `docs/HANDOFF.md`. Không sửa code thuật toán, không chạm A2, không tự vá `scripts/*`, không tạo kết quả E0 giả.
- Thay đổi thực tế:
  - Audit máy Windows 11 Home (`10.0.26300`, 64-bit), CPU Intel Core i7-13620H (10 nhân vật lý / 16 luồng logic), RAM ~15.70 GiB (khả dụng ~4.61 GiB), MinGW-W64 GCC `13.2.0` (`C:\Strawberry\c\bin`), CMake `3.29.2`, Python `3.13.9` (Anaconda base, chưa có `.venv`), WSL2 chưa cài.
  - Build riêng target `dot_product` và chạy `tests/correctness/test_dot_product.py` đạt **7/7 PASS** (`9.444s`, không dao động `timing_ms.compute == 0`).
  - Xác minh thực nghiệm cả hai runner chính thức (`scripts/final_matrix.py`, `scripts/benchmark.py` + `scripts/capture_env.py`) đều bị chặn bởi phụ thuộc POSIX trên Windows nên dừng trước Bước 4–5 theo đúng chỉ thị TV2.
  - Cập nhật `TASKS.md` (`E-01` → `BLOCKED`), `CONTRIBUTIONS.md`, `AI_USAGE.md` (`AI-20261224-004`), `docs/HANDOFF.md` và log phiên.
- Lệnh kiểm tra + exit code / PASS-FAIL-SKIP:
  - `git status -sb`, `git rev-parse HEAD`, `git diff --check`: **PASS** (exit `0`, clean `d533476`).
  - `wsl --list --quiet`: **FAIL** (exit `1`, WSL chưa cài).
  - `cmake --build --preset release --target dot_product --parallel` (`C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, `-O3 -DNDEBUG -std=c++17 -Wall -Wextra -Wpedantic -fopenmp`).
  - `python tests/correctness/test_dot_product.py --binary build/dot_product.exe` (`OMP_DYNAMIC=FALSE`): **PASS 7/7** (`9.444s`, exit `0`).
  - `python scripts/final_matrix.py --study E0`: **FAIL** (exit `1`, `ModuleNotFoundError: No module named 'fcntl'`).
  - `python scripts/capture_env.py --output "$env:TEMP\e0_env_check.json" --build-dir build --host-alias win-check`: **FAIL** (exit `1`, `AttributeError: module 'os' has no attribute 'getloadavg'`).
  - `python scripts/benchmark.py --config configs/dot_product_smoke.json --dry-run` & probe `--results-root "$env:TEMP\e0_bench_probe"`: **FAIL** (exit `2`, CRLF checksum mismatch trên `dp-known/left.csv` do `core.autocrlf=true`; đồng thời đọc tĩnh xác nhận `benchmark.py:187` kiểm `build/dot_product` thiếu `.exe` và gọi `capture_env.capture`).
  - Sinh dữ liệu `dp-small`/`dp-medium`/`dp-large`, chạy E0, `summarize.py`, `plot_results.py`, tạo `results/dot_product/notes/<run-id>.md`: **SKIP / BLOCKED**.
  - `git diff --check` cuối phiên: chạy sau khi ghi tài liệu.
- Blocker và cách xử lý: Host Windows chưa cài WSL2 và runner phụ thuộc POSIX (`fcntl`, `/usr/bin/time`, `os.getloadavg`, `os.sched_getaffinity`, `platform.freedesktop_os_release`, `ldd`, `env`, đường dẫn binary không có `.exe`, cộng thêm CRLF trên fixture CSV khi `core.autocrlf=true`). Dừng và báo rõ TV2 thay vì tự vá runner hay chạy số đo không chuẩn.
- AI_USAGE ID / CONTRIBUTIONS entry: `AI-20261224-004`; `CONTRIBUTIONS.md` §2.
- Commit/PR: pending (chưa tự commit, push, merge).
- Bàn giao và next owner: TV2 quyết định phối hợp TV1 chạy `E-01` trên máy chủ Linux/Rocky (khuyến nghị, clean checkout cùng SHA), hoặc cài WSL2, hoặc mở task riêng duyệt vá cổng Windows cho `capture_env.py`/`benchmark.py`.

## 24/12/2026 · K89-FINAL-INTEGRATION-05/06 · TV1 + Hermes

05: verified V2 at `c79b8c4` (24 studies, 361 configurations, 1,805 valid samples).
06: isolated review from `7d1b1f9`. Expanded 31 plans, matched 361 measured cells and
recomputed the three SIFT10M medians. Added recovery fixtures and CTest CLI gate.
At 15:12 ICT all three builds passed 7/7. CLI 27/27, sequential 20/20, A1 7/7,
API 42/42. Oracle 672 before restoring Iris, 756 after. See docs/HANDOFF.md.

15:14 ICT: added seven guards following independent review. Infra 128 passed, 6 skipped;
runner subset 71 passed. All three CTest reruns 7/7. Synthetic exit 78 fails CTest as required.
Recomputed SIFT10M CSV identical to pre-fix CSV. No official raw file edited.

## 24/12/2026 · 23:41–23:48 ICT · K89-FINAL-INTEGRATION-07

TV1 + Hermes (AI-20261224-006). Reproduced a truncated CSV blocking resume, added
verified atomic publication and read-only checks. Clean Release, Debug and ASan/UBSan
CTest: 7/7 each. Reproduced the independent review finding on a temporary legacy
checksum prefix containing recovery artifacts. No fault injection on historical data.

23:49 ICT: both legacy artifact checks passed after correction, including the changed-log
rejection. Finalization 42 passed, recovery subset 83 passed, infra 170 passed with the same
six skips; CTest 7/7 on all three reruns. No authenticated PR body API; English draft external.
