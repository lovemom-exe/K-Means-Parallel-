# Group 89 — Task board

Deadline 28/12/2026. TV1 = project lead, TV2 = teammate; private mapping kept offline. Both confirm assignments and review each other's work. Status values: TODO / DOING / BLOCKED / DONE (DONE only with evidence).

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
| H-01 | TV2 | Dot Product sequential, critical, atomic, reduction + correctness | 10/12 | DOING · core ở `8c0d419`, test ở `466d47d` (3/3 CTest PASS trên Windows; chờ TV2 review & quyết định kiểm chứng Linux/WSL2) |
| H-02 | TV2 | Sequential K-means, random initialization, test cases | 12/12 | TODO |
| H-03 | TV1 | PCAM and shared contract review for both problems | 12/12 | TODO |
| H-04 | TV1 | K-means OpenMP atomic and thread-local reduction; assignment-only optional | 16/12 | TODO |
| H-05 | TV2 | K-means++ and convergence checks | 16/12 | TODO |
| H-06 | TV1 + TV2 | Cross-review, correctness, race/safety, pilot and optimization | 18/12 | TODO |
| E-01 | TV2 | Dot Product benchmark and verified analysis | 22/12 | TODO |
| E-02 | TV1 | K-means benchmark and verified analysis | 22/12 | TODO |
| D-01 | Both | Update LaTeX, contribution/AI logs, reproduce and review | 24/12 | TODO |
| D-02 | Both | Final QA and rehearsal | 27/12 | TODO |

Agent follow-up work must have a named infrastructure/documentation task agreed by a human. Each claim records owner, tool if applicable, branch/worktree, expected file paths, dependency, acceptance evidence and status. Do not assign the same files to parallel agents. No fabricated contribution or commit. Keep the actual contribution record separate in CONTRIBUTIONS.md.

## V2 documentation gate (part of INFRA-01 and INFRA-07)
Maintain the pre-seeded README, CONTRIBUTIONS, WORKLOG, THIRD_PARTY, requirements/runbook and AI logs. Record verified commands/status and actual contributions as each task finishes. D-01/D-02 include final clean-clone reproduction and R01–R12 evidence review. No new algorithm scope.

Bootstrap claim: `codex-tv1-20261206-233756-ict` thực hiện một mình INFRA-00..07
trên working tree `main` từ base `8aace17750cb`. DONE ở trên giới hạn trong Phase A.
TV1/TV2 xác nhận các task H/E/D trước khi nhận việc; xem [handoff](docs/HANDOFF.md).
