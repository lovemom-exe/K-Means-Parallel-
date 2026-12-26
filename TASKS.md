# Group 89 — Task board

Internal deadline 24/12/2026. Defense 26/12/2026. TV1 = project lead, TV2 = teammate; private mapping kept offline. Both confirm assignments and review each other's work. Status values: TODO / DOING / BLOCKED / DONE (DONE only with evidence).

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
| H-01 | TV2 | Dot Product sequential, critical, atomic, reduction + correctness | 10/12 | TODO |
| H-02 | TV2 | Sequential K-means, random initialization, test cases | 12/12 | TODO |
| H-03 | TV1 | PCAM and shared contract review for both problems | 12/12 | TODO |
| H-04 | TV1 | K-means OpenMP atomic and thread-local reduction; assignment-only optional | 16/12 | TODO |
| H-05 | TV2 | K-means++ and convergence checks | 16/12 | TODO |
| H-06 | TV1 + TV2 | Cross-review, correctness, race/safety, pilot and optimization | 18/12 | TODO |
| E-01 | TV2 | Dot Product benchmark and verified analysis | 22/12 | TODO |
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

## K89-DOCS-01 · TV1 · 25/12/2026

Claim codex-tv1-20261225-002719, đóng gói và kiểm thử LaTeX, scripts/presentation, tài liệu và log.

BUILD PASS từ index. PUBLISH BLOCKED vì FRC, diff check và duyệt nội dung.

## K89-DOCS-01B · 25/12/2026 · TV1

Claim codex-tv1-20261225-004222. Xuất bản source V1, giữ FRC offline, kiểm tra bản clone.

TV1 duyệt phát hành không kèm FRC, giữ V1 và chuyển các mục nội dung sang Rocky.

## K89-DOCS-03 · TV1 · 25/12/2026 08:36 ICT
Hermes claims compact slide sources, measured V2 results and validation logs only.
Target: docs/final-presentation. Preserve separate report edits and private assets.

K89-DOCS-03 · local build verified: 25 frames; TV1 reviews publication.

## K89-DOCS-04 · TV1 · 25/12/2026 08:50 ICT
Hermes claims compact_v2.tex and logs: explain P01–P14, compare E1, then select P12. Local review only.

K89-DOCS-04 local checks complete, TV1 review pending.

## K89-DOCS-05 · TV1 · 25/12/2026 09:02 ICT
Hermes claims transcript and publication of the 27-page deck with logs, excluding report drafts.

K89-DOCS-05: 27 sections matched; student rehearsal pending.

## K89-HUST-01 · TV1 · 26/12/2026 10:59 ICT
Hermes: publish the four approved FRC assets, final deck and transcript links from 52d0db0. Separate from unfinished DOCS-06.
