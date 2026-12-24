# Group 89 — Task board

Current milestones: functionality 24/12/2026, benchmarks 25/12/2026, presentation 28/12/2026. TV1 = project lead, TV2 = teammate; private mapping kept offline. Both confirm assignments and review each other's work. Status values: TODO / DOING / BLOCKED / DONE (DONE only with evidence).

The original assignments and dates below are historical. See the latest checkpoints for current ownership: TV1 integration and benchmarks, TV2 slides and LaTeX.

| ID | Owner | Deliverable | Target | Status |
|---|---|---|---|---|
| INFRA-00 | Codex + TV1 review | Audit local/remote/toolchain, [RUNBOOK](docs/RUNBOOK.md) | 06–09/12 | DONE · audit PASS |
| INFRA-01 | Codex + TV1 review | Tích hợp template V2, log, nguồn và giấy phép | 06–09/12 | DONE · giữ lịch sử; human review pending |
| INFRA-02 | Codex + TV1 review | Build Release, CLI/API, placeholder | 06–09/12 | DONE · build 0, smoke 78 |
| INFRA-03 | Codex + TV1 review | Venv, TeX Live local, capture env/OpenMP | 06–09/12 | DONE · setup/probe PASS |
| INFRA-04 | Codex + TV1 review | Fixture, standard/sweeps, UCI và manifest | 06–09/12 | DONE · 22 manifest PASS; XLarge tùy nhu cầu |
| INFRA-05 | Codex + TV1 review | Runner, schema, summary/figures, E0–E6 | 06–09/12 | DONE · dry-run và cổng pending PASS; số đo thật chờ H-06 |
| INFRA-06 | Codex + TV1 review | Beamer/report, pending và publication gate | 06–09/12 | DONE · hai PDF PASS; pin dữ liệu thật chờ E-01/E-02 |
| INFRA-07 | Codex + TV1 review | Snapshot, diff, privacy scan và handoff | 06–09/12 | DONE · xem [RUNBOOK](docs/RUNBOOK.md); commit chưa duyệt |
| H-01 | TV2 | Dot Product sequential, critical, atomic, reduction + correctness | 10/12 | DONE · core `d1cbf1b`..`8c0d419`, test `466d47d`, doc `954f2d8` (Windows Release CTest 3/3 PASS trên `954f2d8`; sau đồng bộ `94fe6a0` target `dot_product` build PASS nhưng `kmeans` lỗi `<sys/mman.h>` trên Windows và `dot_product_correctness` dao động `timing_ms.compute == 0` ở `n=1..3 seq`; Linux/WSL2 & TSan với `libgomp`: **SKIP**, bàn giao TV1 chạy kiểm chứng/benchmark `E-01` nếu có Linux) |
| H-02 | TV2 | Sequential K-means, random initialization, test cases | 12/12 | DONE (TV2 duyệt đóng 24/12/2026; TV1 cross-review chờ ở `H-06`) · core `052bc32`, test gốc `e8ddf95` (11/11), tích hợp `core.cpp`/`lloyd.cpp`/CTest và mở rộng test `8b3d777` (trên `feature/final-integration`, HEAD `ebe8a25`). Audit `v1.2` `AI-20261224-001` đạt; `AI-20261224-003` đã thêm EOF newline cho `sequential.hpp`/`sequential.cpp`; Windows MinGW GCC `13.2.0` `-Wall -Wextra -Wpedantic` **PASS** (0 warning) & standalone **20/20 PASS** (exit `0`); Linux CTest/`check_final_cli.py` cho bản test mới: **SKIP** (host Windows chưa cài WSL2; tham chiếu lịch sử Rocky 6/6 & 27/27 ở `docs/FINAL_INTEGRATION.md`) |
| H-03 | TV1 | PCAM and shared contract review for both problems | 12/12 | TODO |
| H-04 | TV1 | K-means OpenMP atomic and thread-local reduction; assignment-only optional | 16/12 | TODO |
| H-05 | TV2 | K-means++ and convergence checks | 16/12 | DONE (TV2 duyệt đóng 24/12/2026; TV1 cross-review chờ ở `H-06`) · core `61a3dc2` (`init_kmeans_pp_centers` + nối `options.init == "kmeans++"` trong `sequential.hpp`/`sequential.cpp`, `AI-20261223-002`), tích hợp `core.cpp`/`lloyd.cpp`/CTest/CLI gate/`compare_kmeans` & 4 test `pp_*` trong `8b3d777`. `AI-20261224-002` audit `v1.2 §3, §5` (a)–(j) không lỗi chặn; `AI-20261224-003` đã thêm EOF newline cho `sequential.hpp`/`sequential.cpp` và bổ sung 6 test biên `H-05` (`pp_u8_storage_and_nan`, `pp_overflow_runtime_error`, `pp_underflow_and_tiny_weights`, `pp_d2_probability_bias`, `pp_invalid_arguments`, `pp_multicluster_convergence_replay`); Windows MinGW GCC `13.2.0` `-Wall -Wextra -Wpedantic` **PASS** (0 warning) & standalone **20/20 PASS** (exit `0`); Linux CTest/`check_final_cli.py` cho bản test mới & **benchmark `E6` chính thức**: **SKIP/chờ ở `H-06`/`E-02`** |
| H-06 | TV1 + TV2 | Cross-review, correctness, race/safety, pilot and optimization | 18/12 | TODO |
| E-01 | TV2 | Dot Product benchmark and verified analysis | 22/12 | BLOCKED · Audit 24/12/2026 trên `feature/final-integration` HEAD `d533476` (clean): build `dot_product.exe` (MinGW GCC `13.2.0`) **PASS** (exit `0`) và `test_dot_product.py` **7/7 PASS** (`9.444s`, exit `0`, không dao động `compute == 0`). **Blocker chạy E0 trên Windows:** chưa cài WSL2 (`wsl --list` exit `1`), `scripts/final_matrix.py` lỗi `fcntl` (exit `1`, còn phụ thuộc `/usr/bin/time`, `sched_getaffinity`, `killpg`), `scripts/capture_env.py` lỗi `os.getloadavg` (exit `1`, kèm `freedesktop_os_release`, `ldd`, `env`, binary thiếu `.exe`), và `scripts/benchmark.py` yêu cầu `build/dot_product` thiếu `.exe` + gọi `capture_env` (smoke CSV còn vướng CRLF do `core.autocrlf=true`). Chưa sinh dữ liệu/chưa chạy E0/chưa tạo summary/plot/notes (`AI-20261224-004`); chờ TV2 quyết định chạy trên Linux/Rocky (khuyến nghị) hoặc WSL2 |
| E-02 | TV1 | K-means benchmark and verified analysis | 22/12 | TODO |
| D-01 | Both | Update LaTeX, contribution/AI logs, reproduce and review | 24/12 | TODO |
| D-01-HUST | Codex + TV1 review | Chuyển khung slide nhóm 89 sang theme HUST do TV1 cung cấp | 07/12 | DONE · build 16 trang PASS; TV1 review pending |
| D-01-ROSTER | TV1 + Codex hỗ trợ | Lưu roster offline và kiểm tra bìa PDF riêng | 07/12 | DONE · hai bản riêng có đủ thông tin, bản công khai qua kiểm tra |
| D-02 | Both | Final QA and rehearsal | 27/12 | TODO |

Agent follow-up work must have a named infrastructure/documentation task agreed by a human. Each claim records owner, tool if applicable, branch/worktree, expected file paths, dependency, acceptance evidence and status. Do not assign the same files to parallel agents. No fabricated contribution or commit. Keep the actual contribution record separate in CONTRIBUTIONS.md.

## V2 documentation gate (part of INFRA-01 and INFRA-07)
Maintain the pre-seeded README, CONTRIBUTIONS, WORKLOG, THIRD_PARTY, requirements/runbook and AI logs. Record verified commands/status and actual contributions as each task finishes. D-01/D-02 include final clean-clone reproduction and R01–R12 evidence review. No new algorithm scope.

Bootstrap claim: `codex-tv1-20261206-233756-ict` thực hiện một mình INFRA-00..07
trên working tree `main` từ base `8aace17750cb`. DONE ở trên giới hạn trong Phase A.
TV1/TV2 xác nhận các task H/E/D trước khi nhận việc; xem [handoff](docs/HANDOFF.md).

D-01-HUST: `codex-tv1-20261207-135819-ict`, branch `feature/parallel-kmeans`,
base `0a26571`. Phạm vi slide/Makefile/tài liệu; dùng theme local TV1 cung cấp.
Nghiệm thu `make -C latex check` và PDF ở [RUNBOOK](docs/RUNBOOK.md).

D-01-ROSTER: `codex-tv1-20261207-142937-ict`, branch `feature/parallel-kmeans`,
base `0a26571`. Phạm vi roster local, LaTeX và nhật ký. Bằng chứng build riêng
và công khai trong [RUNBOOK](docs/RUNBOOK.md).

## Parallel engineering claim — 12/12/2026

Session `codex-lead-20261212-095333-ict`, sole writer, branch `feature/parallel-kmeans`.
User assigned P01–P14 and SIFT/storage/tournament support. This overrides the
historical infrastructure-only follow-up restriction within that scope.
Paths: parallel core/dispatch, CLI additions, CMake, correctness, downloader,
benchmark tooling and management docs. Existing LaTeX work preserved.
- PE-00 audit/scope: DONE; preserved prior changes, no Git/system mutation.
- PE-01 contract/P01–P05: prototypes and oracle PASS; human/race review pending.
- PE-02 SIFT10M downloader/views: DONE, exact size/header/SHA and five logical views verified; real u16 AoSoA equivalence PASS.
- PE-03 P06–P11/P13/P14: prototypes and oracle PASS; P12 hybrid TODO pending ablation.
- PE-04 storage: five dtypes, three layouts, mmap/memory PASS on small correctness tests; streaming TODO.
- PE-05: synthetic pilot C 78 configs / 156 OK trials; full tournament/ablation/hybrid TODO; official sequential speedup PENDING.
Human review and commits pending for all new implementation.

- PE-STATUS-REVIEW: DONE (codex-lead-20261212-102737-ict, 2026-12-12T10:28:09+07:00); user requested data/type readiness,
  code review locations and 32GB-host portability guidance. Read-only code/evidence
  inspection plus serial management-log updates; no kernel changes or new benchmark.

## 13/12/2026 ICT · K89-ROCKY / hermes-tv1-20261213-2114
TV1 authorization: take over Parallel K-means, storage and experiments only.
Internal deadline 24/12/2026; defense 26/12/2026 (supersedes earlier planning dates).
Hermes is the only writer. No external coding workers. No commit, merge or push.
TV2 retains sequential K-means, Dot Product and official initializers.
Claimed K89-A–I. A/B DONE; C review; D–I pending. J requires review.

## K89-ROCKY close · 13/12/2026
A–I DONE for bounded Rocky matrix (see ROCKY_RESULTS, RUNBOOK). Detector caveat:
OpenMP TSan SKIP. TV1 acceptance pending. J LaTeX BLOCKED on TV1 review. TV2-owned
integration and official sequential speedup PENDING. No worker lease needed for review.

## K89-K · 13/12/2026 23:11 ICT · hermes-tv1-20261213-K
TV1 conditional approval, P12 candidate only. Sole writer: Hermes under project owner.
Claim: independent A/B verification, experiments, P12 controls, Vietnamese defense notes.
Protect build-k89/snapshot and all earlier raw results. No TV2 work; no submission.

### K89-K checkpoint 01 · 13/12/2026 23:29 ICT
K1 audit + K2 P12 4 full datasets and affinity + K3 P12 ablation/perf measured.
K4 scale RUNNING at snapshot; further sweeps scheduled through the isolated service,
not complete. Verify each exit code, observations, storage equality and summaries.
Only TV1 review can close this phase; P12 remains a candidate. TV2 and publication pending.

### Phase K · 23:45 ICT
Scale, P8 repeat, compare 100K and fixed K grid complete, rc 0. Large convergence
and representation sweeps still open. See HANDOFF checkpoint 02 before continuing.

## K89-K · checkpoint 03 · 14/12/2026 01:38 ICT

IN PROGRESS — sole project writer Hermes (TV1, hermes-tv1-20261214-K03). Rechecked
A/B and 107/115 K cells; P12 full 5M/10M, storage and K convergence now verified.
Open: `million`, silhouette, deep validation queued behind the existing benchmark,
review by TV1. No extra benchmark allowed concurrently. See docs/HANDOFF.md §03.
TV2 and sequential speedup/efficiency PENDING. Internal 24/12; defense 26/12.

## DATA-SHARE-01 · 14/12/2026 · TV1 · BLOCKED on publication only

Hermes writer: verified K04 and staged release material outside Git. See WORKLOG and docs/HANDOFF.md. Technical publication rights granted conditionally; repository identity, GitHub auth and protected instruction approval still required. Do not publish unlicensed branding. TV2 baseline and final student signoff PENDING. Internal 24/12/2026, defense 26/12/2026.

## K89-FINAL-INTEGRATION-01 · 23/12/2026 · TV1 · BLOCKED

Hermes TV1 claim: CMake, tests, benchmark tooling and documentation only.
TV1 owns core wiring; TV2 owns slides and LaTeX. Current milestones per TV1:
24/12 functionality, 25/12 benchmarks, 28/12 presentation (2026).
Build, tests and pilot tooling delivered locally. Hermes claim released.
TV1: H-02/H-05 wiring and H-06 CLI gate (21 blocked); E-01/E-02 official
runs still pending. See docs/FINAL_INTEGRATION.md. No student signoff assumed.

## K89-FINAL-INTEGRATION-02 · 23/12/2026 23:02 ICT · TV1 · REVIEW PENDING

TV1 explicitly authorized Hermes to wire existing implementations only in
`src/kmeans/core.cpp` and `src/kmeans/parallel/lloyd.cpp`. Hermes claims those
paths for this session plus mandatory disclosure and handoff; no kernel edits.
23:04 ICT: claim released. Local CLI 27/27 and native pilot passed. TV1 review
pending; official E-01/E-02 runs and publication not performed.

## K89-FINAL-INTEGRATION-03 · 23/12/2026 23:37 ICT · TV1 · BLOCKED

Hermes claim: review, documentation, regression checks and authorized feature
publication only. No benchmark, pilot, algorithm changes or merge.
23:39 ICT: claim released without staging. HIGH E1 affinity issue for P13;
TV1 approval required for runner change and re-review. See latest HANDOFF.

## K89-FINAL-INTEGRATION-04/04B · TV1 · 23/12/2026 23:53 ICT

Hermes claims runner, matrix, regression tests, diagnostics and release notes.
Authorized feature publication and serial two-phase measurements only after gates.
No kernel edits, main push, PR merge, publication data in Git or TV2 slide edits.
Pre-publication: HIGH-01 resolved on Rocky, regression passed. TV1 owns review.
Serial measurements and packaging in external evidence only after push verification.

## K89-FINAL-INTEGRATION-06 · TV1 · 24/12/2026 14:54 ICT · DONE (local verification)

Hermes claims benchmark plans, validation/recovery tools, CMake test registration,
regression tests and documentation only. Base 7d1b1f9, no algorithm or TV2 slide
edits, no new measurements. TV1 reviews; presentation 28/12/2026.
15:15 ICT: 31 plans, 71 runner tests, 7/7 CTest in three builds; independent AI recheck clear.
See AI-20261224-005. Publication evidence external; PR #3 decision remains with TV1.

## K89-FINAL-INTEGRATION-07 · 24/12/2026 23:41 ICT · TV1 · DONE (local verification)

Hermes claims only finalization tooling, temporary-fixture tests, clone/recovery docs
and AI records on `feature/final-integration` from `95dc535`. No measurements, kernels,
LaTeX or presentation branch edits. PR #3 body subject to separate API authorization.
Finalization 42 passed; infra 170 passed, 6 historical skips. AI-20261224-006.
TV1 owns PR body publication from the external draft and the final review decision.
