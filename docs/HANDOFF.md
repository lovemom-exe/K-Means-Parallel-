# Handoff — Group 89

## Lịch sử trước Phase A — bootstrap pending

- Date: 06/12/2026; group 89; presentation 28/12/2026.
- Prior observed remote: main, initial commit with LICENSE (recheck actual local/remote state).
- Current branch/SHA/dirty state: unknown; first agent audits.
- Active task: INFRA-00..07, not yet claimed/executed.
- Core: not implemented or inspected in current workspace. Human-owned.
- Actual setup/tests/downloads/benchmark: none verified by this handoff.
- Next: read shared rules and plan, audit repo and environment, claim bootstrap task, complete verified infra tasks only, hand back to TV1/TV2.
- At each session end append actual session ID, user code, tool/model, branch/SHA, tasks/files, commands and exit codes, PASS/FAIL/SKIP, blockers, next owner and handoff. Preserve other sessions and link AI_USAGE entry; do not overwrite human work.

## V2 documentation handoff
The package now includes the required contribution ledger, README and runbook, worklog, license/source register, requirement traceability, PCAM/design/experiment templates and initial .gitignore. These are real files but not proof of completed implementation. All infra tasks remain pending until verified on the group workspace. Next agent must preserve earlier entries, fill actual commands and evidence, and report R01–R12 status.

## 06/12/2026 ICT — Phase A, phiên codex-tv1-20261206-233756-ict

- Người dùng TV1, Codex (GPT-6; biến thể hiển thị cụ thể chưa xác định).
  Một phiên giữ INFRA-00..07, không có agent khác ghi đồng thời.
- `main` và HEAD của remote cùng base `8aace17750cbd0d0933c6055a6e245ad21805d7d`.
  Khi bắt đầu có LICENSE đổi LF → CRLF và bộ V2 local. Giữ nguyên cả hai;
  làm việc trên bản sao V2 ở root vì root chưa có các file tương ứng.
  `GROUP89_BOOTSTRAP_V2/` được ignore để tránh stage trùng. Chưa commit/push/merge.
- Build, test hạ tầng, ba cỡ mỗi bài, bộ sweep, ba UCI, dry-run và hai PDF đã kiểm tra.
  Chi tiết lệnh và exit ở [RUNBOOK](RUNBOOK.md); dữ liệu và hash ở
  [manifest](../data/manifests/phase-a.json). Cả hai core trả exit 78.
  Tài liệu đã có cổng thống kê và pin kết quả; hiện chưa có benchmark thật,
  correctness core hoặc pin LaTeX từ run thật.
- C++/Python và thiết kế CLI là đề xuất để hai thành viên duyệt.
  Kiểm tra chính sách hội tụ, tie, cụm rỗng, timer và sai số trong
  [DESIGN](DESIGN.md) trước khi sửa core. Quy định một người viết một file tại
  một thời điểm áp dụng cho `src/kmeans/core.cpp` giữa TV1 và TV2.
- Xem [REQUIREMENTS](REQUIREMENTS.md) để hoàn thiện R01–R12. Chưa xác nhận ngày giao
  đề hoặc lịch sử hai tài khoản riêng. Hai bản PDF Phase A chỉ dùng mã TV1/TV2.

### Chủ việc tiếp theo

| Chủ việc đề xuất | Task và vùng ghi | Cổng kế tiếp |
|---|---|---|
| TV1 | Review diff Phase A và thống nhất với TV2; H-03 ở `docs/{DESIGN,PCAM}.md`; sau H-02 thực hiện H-04 trên phần K-means OpenMP của TV1 | API/PCAM có ngày và reviewer, atomic/local qua test cùng tâm đầu; E-02 sau H-06 |
| TV2 | H-01 trong `src/dot_product/`; H-02/H-05 phần tuần tự/initializer trong `src/kmeans/`; viết test trong `tests/correctness/` | Bốn fixture A1, biết đáp án A2, sai số và edge cases; E-01 sau H-06 |
| TV1 + TV2 | H-06 review chéo, correctness/công cụ phân tích và pilot; D-01/D-02 update ghi chú, clean clone, PDF/roster và tổng duyệt | Gắn run ID, SHA, reviewer; dùng Git riêng; thuyết trình 28/12/2026 |

### Một quy trình cho Codex, Claude Code và Antigravity

Mở root của workspace được giao. Dùng lời nhắc chung sau với task ID thật:

> Đọc AGENTS.md, PROJECT_PLAN_AGENT.md, TASKS.md, AI_USAGE.md, WORKLOG.md, README.md,
> THIRD_PARTY.md, docs/REQUIREMENTS.md, docs/RUNBOOK.md và mục mới nhất docs/HANDOFF.md.
> Audit Git, xác nhận task ID, branch/worktree, phạm vi file và người đang giữ task.
> Chỉ hỗ trợ hạ tầng, giải thích hoặc review theo quyền trong AGENTS.md.
> Chạy lệnh phù hợp và ghi exit thực tế. Cập nhật AI_USAGE, WORKLOG, TASKS, HANDOFF
> trước khi bàn giao.

Mỗi session tạo ID duy nhất `<tool>-<tv>-<yyyymmdd>-<hhmmss>-<tz>`. Phiên chạy
song song dùng worktree riêng, file khác nhau, ghi `docs/ai_logs/<session-id>.md`.
Khi nhóm hợp nhất thông tin, tích hợp tuần tự vào AI_USAGE và lấy ID trống kế tiếp.
Viết review, phần được dùng và chỉnh sửa của người thật khi đã có chứng cứ.
Mẫu nằm trong [ai_logs](ai_logs/README.md). TV1/TV2 duyệt việc nộp và tự thực hiện Git.

### Review Git

Patch review `build/phase-a-review.patch` chỉ gồm nội dung Phase A đề xuất.
TV1 xem file mới/chỉnh, đối chiếu exit trong RUNBOOK, giữ LICENSE CRLF ngoài phạm vi commit.
Thông điệp đề xuất `chore: bootstrap group 89 Phase A infrastructure`.
Bổ sung nội dung commit: `AI-assisted infrastructure, evidence in AI-20261206-007.`

## 07/12/2026 ICT — Khung thuyết trình theme HUST

- D-01-HUST, `codex-tv1-20261207-135819-ict`, nhánh
  `feature/parallel-kmeans`, base `0a26571`. Theme HUST là bundle TV1
  đã đưa vào workspace. Khung slide, cài đặt theme và các section nằm trong
  [thư mục HUST](../latex/HUST_THEME_BEAMER___LATEX_BY_FRC/).
- Mọi chỉnh sửa nội dung slide tiếp theo đi vào `Slide_HUST.tex` và
  `sections/` trong thư mục đó. Từ root chạy `make -C latex slides`
  với XeLaTeX/latexmk trên PATH. PDF gồm 16 trang, bản báo cáo vẫn build
  riêng qua `make -C latex report`. Xem [RUNBOOK](RUNBOOK.md).
- TV1 duyệt đề cương và xác nhận nguồn/giấy phép theme trước khi phân phối.
  TV1/TV2 nhập số liệu A1/A2 qua pipeline hiện có sau khi duyệt run thật.
  Commit pending. Nhật ký AI-20261207-001.

## 07/12/2026 ICT — Danh sách thành viên nội bộ

- D-01-ROSTER, `codex-tv1-20261207-142937-ict`, branch
  `feature/parallel-kmeans`, base `0a26571`. TV1 cung cấp danh sách hai
  thành viên. Bản đầy đủ nằm trong `latex/private/roster.local.tex`, chỉ dùng offline.
- Dùng mã TV1/TV2 trong log và tài liệu chia sẻ. Khi chuẩn bị bản dành cho
  giảng viên, từ root chạy `make -C latex private` để có hai PDF trong
  `latex/private/build/`. `make -C latex check` tạo bản công khai.
- Hai mode đã build và kiểm tra văn bản bìa. TV1/TV2 đối chiếu thông tin trước
  khi nộp. [RUNBOOK](RUNBOOK.md) · AI-20261207-002. Commit pending.

## 2026-12-12T10:16:07+07:00 — Live checkpoint: Parallel engineering

Session `codex-lead-20261212-095333-ict`; branch `feature/parallel-kmeans`,
base `0a26571e3626f2e87dbe476431d4289e097c85ba`. Working tree dirty:
pre-existing HUST/roster edits plus this session's parallel code/docs. No commit,
push, merge, identity change or sudo. Existing LaTeX and teammate-owned algorithms
preserved. AI scope explicitly amended in AGENTS/plan; human review pending.

### Actual implementation and checks

- P01–P11/P13/P14 implemented as prototypes under `src/kmeans/parallel/`.
  P12 hybrid not implemented; do not mark it done or guess a winner.
- Shared dispatch in core.cpp; sequential and official initializers remain exit 78.
  All parallel runs require external fixed centers; no official initializer substitute.
- Release `build-final`, ASan/UBSan `build-asan`, AVX2 `build-avx2`: 3/3 CTest PASS.
  702 oracle comparisons including Iris; 30 raw dtype/layout/backend combinations;
  fixed-iteration mode. 37 pytest PASS. Portable fallback retained.
- Dynamic,3/close and guided,2/spread correctness PASS, not timing claims.
- P13 now uses std::thread for all phases; small TSan run PASS. Full OpenMP race
  gate unverified: /66 warnings also reproduced by independent OpenMP reduction probe.
- Five dtypes u8/u16/f16/f32/f64; AoS/SoA/AoSoA-32; raw mmap/memory prototypes.
  Chunk converter lossless for SIFT uint8 with readback/logical checksum. Streaming TODO.
- Synthetic pilot C: 78 configs / 156 OK trials / consistent SSE. One measured
  trial only, background download; not official. Older binary than final cache/fixed/
  capability/P13 extensions. A/B interrupted and retained. No official ranking/plots.

### Live SIFT download — do not touch concurrently

At this checkpoint partial size=1216348160 bytes; required final size=1280000008.
Current session still owns downloader and `data/kmeans/public/sift-10m/`.
Check process/log before restarting; never run two writers on the same prefix.
Log: `build/sift-download-chunks.log`; current mode four 1MiB bounded HTTP 206
requests, ordered append, <=4MiB buffered. Resume sidecar pins source identity.
Long requests were stopped /130, partial preserved and source header/tail checked.
**Do not call SIFT downloaded/verified until points.u8bin AND checksum manifest exist.**
Resume after the active process exits: `python3 scripts/download_sift.py`.
Then `.venv/bin/python scripts/prepare_sift_screening.py` creates five logical views
and a fixed-center SIFT-100K pilot config. No full 1B or CSV 10M download.

### Commands and evidence

```bash
cmake -S . -B build-final -DCMAKE_BUILD_TYPE=Release -DPython3_EXECUTABLE="$PWD/.venv/bin/python"
cmake --build build-final --parallel 2
ctest --test-dir build-final --output-on-failure
.venv/bin/python -m pytest -q tests/infra
.venv/bin/python scripts/prepare_sift_screening.py
OMP_DYNAMIC=FALSE OMP_SCHEDULE=static OMP_PROC_BIND=close OMP_PLACES=cores \
  taskset -c 0-7 .venv/bin/python scripts/benchmark.py --build-dir build-final \
  --config build/sift-screening/config.json --run-id <NEW-ID> --results-root build/parallel-pilots
```

The first four commands PASS; last two await verified SIFT at this live checkpoint.
See RUNBOOK and AI-20261212-001. Local logs/raw are under build/, not official LaTeX.
Review slices `build/parallel-review/` must be regenerated after final changes;
common integration references all 13 kernels, so slices are coupled, not a buildable
independent commit series. Git index/history untouched.

### Agent task routing proposed — claim before editing

| Task | Suggested exclusive paths | Gate / remaining work |
|---|---|---|
| PE-REVIEW | parallel common/lloyd/persistent/P13 + correctness | Review barriers, tie/empty/final SSE, float tolerance; resolve OpenMP race-tool validation |
| PE-STORAGE | parallel/storage.cpp, converter + storage tests | Specialize generic access overhead, add block streaming with frozen centers per full iteration; keep dtype/layout identities and checksums |
| PE-BENCH | benchmark/summarize/capture_env + configs/results | Peak RSS/throughput, >=5 reps, pilot-derived timeouts, storage/scheduling/affinity ablations; official sequential speedup stays null |
| PE-HYBRID | new hybrid implementation after benchmark evidence | Isolate techniques, avoid selecting a winner from one noisy workload; correctness first |
| PE-DOC | report/slides/manual observations | Only validated real results and lead-reviewed observations; preserve existing HUST changes |

These are routing proposals, not agent claims. The lead assigns concrete task IDs and
file ownership; use separate branches/worktrees for concurrent writers. Shared API,
CMake, TASKS and management docs need one integrating writer. No one overwrites
teammate-owned Dot Product/sequential/official initializer work. No names/MSSV in logs.
Human review, Git-account separation, clean-clone final proof and submission pending.

### 2026-12-12T10:18:29+07:00 — SIFT verified checkpoint

Downloader exited 0. Final `data/kmeans/public/sift-10m/points.u8bin` has
1280000008 bytes and header [10000000,128]. Subset SHA-256:
`3f92342f582ebe3aa50751be105791e11894c4caac5b9d3321999457c56b054d`. Original source-prefix SHA-256:
`24f9c72cb7cf4cb388a2e6e2eeb939f671739be16e84edc9b3b52813063c918f`. These are local integrity hashes, no upstream
trusted prefix checksum was available. Five logical view manifests prepared (0),
no payload copies. The earlier partial/download ownership warning is now historical.
Current session owns the serial SIFT-100K pilot runner; log `build/sift-pilot.log`,
raw ID `pilot-sift100k-20261212-a`. Do not start another pilot until it exits.
Large-pilot helper `scripts/pilot_large_sift.py` is prepared; run only after this
pilot and tests finish, using a fresh output path. It records one iteration and
Linux child peak RSS, always tagged pilot; no official result claim.

## 2026-12-12T10:21:46+07:00 — Stage closed; next-agent checkpoint

**Read this section before the earlier live checkpoints.** All downloader, build,
test and pilot processes from this session have finished. No other coding agent
was spawned. Current session releases its path ownership after this checkpoint;
new agents must claim tasks in TASKS before editing. Branch/base and dirty state
remain as above; no commit/push/merge. Pre-existing LaTeX changes remain untouched.

### Verified final stage state

- 13 variants implemented: P01–P11/P13/P14; P12 TODO. Shared full Lloyd contract,
  fixed/convergence modes and fixed external centers. Official sequential/init still pending.
- Release/ASan+UBSan/AVX2 CTest 3/3 PASS; 702 oracle comparisons, Iris and edge
  cases; 30 dtype/layout/backend combinations; fixed mode. Latest pytest **38 PASS**.
- P13-only TSan matrix PASS /0: 54 oracle comparisons +30 storage combinations
  +fixed mode/invalid input checks. OpenMP race gate remains unverified (/66 probe
  warning reproduced); perf missing /127; AVX-512 unsupported. No blanket race-free claim.
- SIFT10M exact size 1280000008/header [10000000,128], checksum and five prefix
  manifests PASS; idempotent recheck PASS. Subset SHA-256 `3f92342f582ebe3aa50751be105791e11894c4caac5b9d3321999457c56b054d`.
- Synthetic C: 78 configs/156 OK trials; SIFT100K: 26 configs/52 OK trials,
  all 13 methods P1/4. Same final SSE per dataset within rel_tol=1e-10.
  These are one-trial pilots, not official ranking or >=5-rep statistics.
- Real SIFT100K uint16 AoSoA conversion/readback and mmap/memory CLI equivalence PASS.
- Corrected isolated-worker pilots (one update +final assignment, D128,K8,P4):
  SIFT10M/local compute **19600.660 ms**, Linux child peak RSS
  **1364525056 bytes**, SSE 1197959810277.2656;
  SIFT5M/blocked compute **9400.717 ms**, peak RSS
  **684711936 bytes**, SSE 599095108922.213.
  Files `build/sift-10m-local-pilot-b.json`, `build/sift-5m-blocked-pilot-b.json`.
  These are different N/method workloads: **do not compare them to choose a winner**.
  Not full convergence, not cold-cache, not controlled official measurements.
  Earlier RSS values are superseded (`build/rss-metric-correction.json`), raw retained.
- Official sequential speedup remains null/PENDING. No new numeric content or
  unreviewed observations inserted into official LaTeX. Human review remains pending.

### Immediate handoff and boundaries

1. PE-REVIEW: lead reviews Lloyd stop/trace policy, SIMD near ties, persistent barriers,
   TSan runtime limitations and all AI code. Inspect DESIGN and correctness tests.
2. PE-BENCH: add per-trial RSS/throughput to the main runner, formal resource/load
   guard, controlled schedule/affinity/storage ablations, >=5 repetitions and proper
   clean-revision provenance; pilot timeout candidates 240s for 10M/180s for 5M were safe.
3. PE-STORAGE: specialize generic access overhead, add streaming with frozen centers
   across the full iteration; no full dtype copies without disk/RAM checks.
4. PE-HYBRID: P12 only after isolated evidence; current pilots do not establish a winner.
5. Integrate official sequential/initializer only through teammate review; preserve A1.
   Finish clean clone, Git-account separation, human observations and final LaTeX later.

Exact existing commands are in RUNBOOK. New run IDs/output paths must be unique.
Example large pilot, after claiming benchmark ownership:

```bash
OMP_DYNAMIC=FALSE OMP_SCHEDULE=static OMP_PROC_BIND=close OMP_PLACES=cores \
  taskset -c 0-7 .venv/bin/python scripts/pilot_large_sift.py --n 10000000 \
  --variant local --timeout 240 --output build/<NEW-PILOT-ID>.json
.venv/bin/python tests/correctness/check_parallel.py build-tsan/kmeans std_thread
```

`build/parallel-pilots/` contains raw A/B/C and SIFT runs, including interrupted
records; `build/*pilot*.json` has large results. Preserve/archive these before any
build cleanup. They are local evidence, not committed official artifacts. Dataset
payload/representations are ignored under data/. Review slices regenerated in
`build/parallel-review/`, coupled common integration plus per-method kernels; no
independent buildable commit series claimed. AI-20261212-001, WORKLOG and RUNBOOK
contain actual authorship and verification. No human acceptance or manual coding
contribution has been inferred. Lead coordinates subsequent agent claims/worktrees.

## 2026-12-12T10:28:09+07:00 — Review map and 32GB-host clarification

PE-STATUS-REVIEW / `codex-lead-20261212-102737-ict` / AI-20261212-002. Read-only source/evidence
inspection; no kernel changes, tests or new benchmark. The preceding stage-closed
checkpoint contains the verified execution state and still applies. No active
processes or path claims remain after this documentation update.

Actual data runs: synthetic N10K/100K/1M,D32 and Iris correctness; SIFT100K all
13 variants P1/4 (one-trial pilots); SIFT5M blocked and SIFT10M local P4 (one update
+final assignment). Five logical SIFT views are verified, but that is not evidence
that every method ran on every prefix. Pendigits/Covertype were preserved from
Phase A; no parallel-kernel benchmark on them verified in this engineering stage.

Storage: all u8/u16/f16/f32/f64 × AoS/SoA/AoSoA-32 × mmap/memory combinations
passed small correctness tests. Actual large runs use uint8 AoS mmap; real SIFT100K
u16 AoSoA conversion and both memory/mmap backends also passed. Other storage
representations have not been benchmarked at 10M. CSV/f64le remain supported.
Centroid/accumulation default double for every storage dtype.

Review order:
1. `docs/DESIGN.md`, `include/group89/core.hpp`, `include/group89/parallel.hpp`.
2. `src/kmeans/core.cpp` dispatch; `src/kmeans/parallel/lloyd.cpp` shared Lloyd loop;
   `parallel/common/iteration.hpp` point access, nearest centroid, accumulation.
3. Per-method files in `src/kmeans/parallel/`: assignment, critical, atomic,
   cluster_lock, local_reduction, array_reduction, fused_reduction,
   persistent_region, cache_aware, simd, blocked, std_thread, tasks (.cpp).
4. `parallel/storage.cpp`, `parallel/resource.cpp`, `src/kmeans/main.cpp` for input,
   memory guard and CLI; `tests/correctness/check_parallel.py` for the oracle.
5. `scripts/download_sift.py`, `convert_storage.py`, `benchmark.py`,
   `pilot_large_sift.py`, `summarize.py` and RUNBOOK for reproducibility/evidence.

Not complete: P12 hybrid, block streaming, full controlled tournament/storage
ablation, official sequential/init integration and OpenMP race validation. Current
kernels are reviewable prototypes, not final performance-tuned implementations.

For 10M×128, payload alone is u8=1.28GB; u16/f16=2.56GB; f32=5.12GB;
f64=10.24GB (decimal), excluding labels/scratch/runtime and copy peaks. A 32GB
Linux host is a reasonable target for one representation at a time, subject to
actual MemAvailable and CPU/OS/toolchain audit. Memory backend temporarily copies
the mapping; guard budgets this extra residency. No speed claim from RAM capacity.

Portable core build on a new host (commands not executed on that host):

```bash
cmake -S . -B build-final -DCMAKE_BUILD_TYPE=Release
cmake --build build-final --parallel 2
ctest --test-dir build-final --output-on-failure
```

Requires Linux, C++17/GCC+OpenMP, CMake>=3.23 and Python3 for these CTests.
Full benchmark/data tools need the Python dependencies described in README/setup;
existing pins were tested with Python3.14, not assumed portable to every Python.
Use a fresh build/venv; do not copy this host's binaries or force AVX2 flags or
CPU mask 0–7 on an unaudited server. Pilot helper uses `build-final/kmeans`.

Important transfer state: new code remains uncommitted/untracked locally. Cloning
GitHub alone does not transfer this working tree. Lead must review and commit/push
or copy the source intentionally. SIFT payload/manifests, generated representations,
fixed-center files and raw pilots under ignored data/build paths do not travel with
Git. Transfer those separately or reproduce them with downloader/preparation scripts.
Archive raw pilots before build cleanup. No remote connection/upload performed.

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

### Recovery for K89-K (not a request to run twice)

From the HUST project root, check `systemctl show k89-k-sequence.service -p ActiveState -p MainPID -p ControlGroup`.
The active process owns generated experiment paths. Only if inactive and no other owner,
verify old raw, `scripts/phase_k.py` hash, frozen binaries and recipes. Resume an
interrupted group using **a new unit name** with the same group key. The example
below is only for `scale`. Never edit or discard existing `ok-*.json` or failed attempts.

```bash
sudo -n systemd-run --collect --unit=k89-k-resume-scale --uid=minhon --gid=minhon \
 --working-directory="$PWD" -p Type=exec -p MemoryMax=20G -p MemorySwapMax=0 \
 -p RuntimeMaxSec=108000 -p TasksMax=128 -p NoNewPrivileges=yes -p PrivateTmp=yes \
 -p PrivateNetwork=yes -p ProtectHome=read-only -p ProtectSystem=strict \
 -p ReadWritePaths="$PWD" -p RestrictSUIDSGID=yes -p UMask=0027 \
 --setenv=TMPDIR="$PWD/build-k89/tmp" --setenv=OMP_DYNAMIC=FALSE \
 --setenv=OPENBLAS_NUM_THREADS=1 --setenv=PYTHONDONTWRITEBYTECODE=1 \
 /bin/bash -ec 'exec .venv/bin/python scripts/phase_k.py scale >>build-k89/logs/resume-scale.out 2>>build-k89/logs/resume-scale.err'
```

`full` and `affinity` are separate from the subsequent `scripts/phase_k_sequence.sh`.
Do not replay already completed groups. Inspect partial conversions before restarting,
never overwrite a .part file. To cancel, confirm the unit ID then have the owner stop
that benchmark unit only. After a group finishes, ` .venv/bin/python scripts/phase_k_report.py`
rechecks sample hashes/outputs and refreshes derived CSV only. The main cross-phase lock is
`build-rocky/tournament.lock`; no Hermes runtime, background cron or worker pool changes.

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

### Live writer and recovery · 03

`k89-k-sequence.service` owns `build-k89/million`, subsequent silhouette, logs and
reports. Do not edit `scripts/phase_k.py`, recipes or raw evidence while active.
MainPID at checkpoint 2225935. Owner minhon, system.slice, MemoryMax=20 GiB,
MemorySwapMax=0, MemorySwapPeak=0. `k89-k-independent04.service` (PID 2402887 at
checkpoint) waits on `sequence.lock` then `build-rocky/tournament.lock`. It only
verifies, never benchmarks. Read-only exit notification observer, separate scope.
No competing code writer. Do not start a duplicate service or replace a .part file.

```bash
systemctl show k89-k-sequence k89-k-independent04 -p ActiveState -p MainPID -p ControlGroup
.venv/bin/python -m json.tool build-k89/million/progress.json
.venv/bin/python -m json.tool build-k89/job-ebb9183b8adf.json
.venv/bin/python -m json.tool build-k89/reports/coverage.json
```

When both exit, read `build-k89/logs/{sequence,independent04}.{out,err}` and
`build-k89/checkpoint-04/verified.json`; verify `build-k89/phase-k-04.zip` against its
SHA256SUMS and raw files. A waiting service is not a successful deep check. If interrupted,
first inspect job exit status, plans, finished cells, and missing markers. Use the checkpoint
01 isolated unit with a **new unit name** for the specific missing group (`million` rather
than `scale`) only after both locks are free. Never erase old observations. Check silhouette
independently and regenerate derived aggregates only after complete data. To check a
completed sequence again within the bounded verifier service, keep the same identity and
use a fresh output name, e.g. `.venv/bin/python scripts/phase_k_verify.py --deep --out build-k89/recheck-05 --zip build-k89/recheck-05.zip`.
Next human-facing step: compare full 1M controls including dispersion and noise, review
silhouette and newly verified hashes; only then update evidence and release the writer.
Do not claim human review, TV2 integration or final acceptance.

## 14/12/2026 ICT · K04 + DATA-SHARE-01 · hermes-tv1-20261214-share

- `feature/parallel-kmeans`, working tree on `0a26571` + pending source and untracked files. TV1 explicitly authorized conditional publication of this repository, including commits, feature push, datasets-v1, PR and merge after verification. No change to identity, no history rewrite, no TV2 work or final submission. No independent authorization to redistribute the local theme; leave its files and images offline.
- `k89-k-sequence` and `k89-k-independent04` exited successfully. `ebb9183b8adf` rc=0. `build-k89/checkpoint-04/verified.json`: deep=true, 115/115 configurations, 610 measured (incl. 65 perf), 115 warmups, 34,515 trace entries; 23 storage controls. SHA-256 of validated phase-k-04.zip: `704fa2caa2f0ec9e878d522d86a35b6e87a6cf5251cab8745e4b139ec7c70fee`. See PERFORMANCE_ANALYSIS §12. Do not rerun completed experiments.
- Preserved A/B + K evidence under `results/kmeans/verified` with 13 distinct center blobs, 289 cases, 1,480 measured samples, 1,769 raw rows including warmups; 2.048 sampled indices for exploratory SIFT100K silhouette. Host-specific absolute paths, personal identifiers, binary builds, private roster, full datasets and ZIPs are excluded from Git candidates. No TV2 baseline numbers.
- ZIP files prepared locally in `build-sharing/release/assets`. Source-only recovery (pinned generator + UCI/BIGANN), offline ZIP restore and no-network cached pass each verified. 18 datasets, 56 payload checks. GitHub Release not published. `scripts/fetch_all_data.py`, `scripts/replay_case.py`, `scripts/package_datasets.py`, `scripts/export_evidence.py` and tests are in the working tree.
- Validation: owner pytest 63 passed. Fresh anonymous checkout of main + local candidate overlay (NOT a post-merge clone), new venv, pip check, Release CTest 3/3, pytest 57 passed + 6 skipped for absent Rocky-only raw, oracle 756 comparisons. CLI dry-run 48 A1 and 69 A2 cases; not benchmark results. Replay `rocky89-a/21` matched recorded SSE. CLI seq and dot returned expected 78 (not implemented). Draft PDFs: 3-page report, 14-page public fallback and 17-page local HUST. No box overflow or missing glyphs; PDF bounds and renders checked.
- Git fetch saw main, feature/parallel-kmeans and feature/sequential-and-dot-product at the same base. GitHub CLI not authenticated, HTTPS dry-run refused without username, no configured Git name/email for owner. No Git identity changed. A protected-instruction update was not approved. No commit, push, tag, PR or merge yet. Keep the project open.

### Resume publication safely

All benchmark and deep-check jobs finished. No new benchmark needed. Handoff work is isolated from the live Git index. Before publication, recheck operator identity and GitHub login in the owner shell, `git fetch --all --tags`, remote diff and all branch heads. Preserve TV2 changes. Review only the intended diff, not build/cache/private paths; check secrets and licenses. If authorized and all reviews succeed, group related commits, push without force and verify the feature SHA. Use a fresh integration checkout from current remote main, repeat source/data/build/tests/CLI/LaTeX and check repository rules. Use a PR without deleting the feature branch. Never claim successful release without reading back assets and validating `--all --source release` from an anonymous clone. No paid hosting; never paste credentials into project files or chat. See DATASETS.md for checksums, source fallback and reproduction.

## 19/12/2026 ICT — Kiểm chứng A1 dot_product (H-01), phiên antigravity-tv2-20261219-001213-ict

- Người dùng TV2, công cụ Antigravity (Gemini Helium).
- Branch `feature/sequential-and-dot-product` (đã đồng bộ với `origin/feature/sequential-and-dot-product`):
  - Core `dot_product` (`run_dot_product` + 4 biến thể `seq`/`critical`/`atomic`/`reduction`): commit `8c0d419`.
  - Bộ test kiểm chứng `tests/correctness/test_dot_product.py` + đăng ký CTest `dot_product_correctness` trong `CMakeLists.txt` + log [antigravity-tv2-20261219-001213-ict.md](ai_logs/antigravity-tv2-20261219-001213-ict.md): commit `466d47d`.
- Core `src/kmeans/core.cpp` vẫn là placeholder `NOT_IMPLEMENTED`; chưa viết test thuật toán K-means.
- **Lệnh chạy test (Windows PowerShell — lưu ý `PATH`)**:
  Do `build/` được cấu hình với `C:/Strawberry/c/bin/c++.exe` (MinGW-W64 GCC 13.2.0) còn `D:\Anaconda\Library\mingw-w64\bin` đứng trước trong `PATH` mặc định, chạy trực tiếp `build\dot_product.exe` sẽ lỗi DLL exit `-1073741511` (`0xC0000139`, `STATUS_ENTRYPOINT_NOT_FOUND`). Cần ưu tiên `C:\Strawberry\c\bin` đầu `PATH`:
  ```powershell
  $env:PATH = "C:\Strawberry\c\bin;$env:PATH"
  cmake --build --preset release --parallel
  ctest --preset release --output-on-failure
  ```
  Hoặc chạy riêng test Python:
  ```powershell
  $env:PATH = "C:\Strawberry\c\bin;$env:PATH"
  python tests/correctness/test_dot_product.py --binary build/dot_product.exe
  ```
- **Kết quả kiểm chứng đã chạy**:
  - `cmake --build --preset release --parallel`: **PASS** (exit `0`).
  - `ctest --preset release --output-on-failure`: **PASS**, 3/3 (`openmp_two_threads` 0.11s, `io_and_cli` 1.10s, `dot_product_correctness` 8.80s; tổng `10.08s`, exit `0`).
  - `python -m pytest -v tests/correctness/test_dot_product.py` (với `GROUP89_DOT_PRODUCT_BIN`): **PASS**, 7/7 (`8.65s`, exit `0`).
  - Linux/WSL2 và TSan với `libgomp`: **SKIP** (máy Windows hiện chưa cài WSL2).
- **Bước tiếp theo**:
  1. TV2 review diff `466d47d` và `8c0d419`, tích hợp các log `docs/ai_logs/*-tv2-*.md` tuần tự vào `AI_USAGE.md`, quyết định chuyển `H-01` sang `DONE`.
  2. Chạy lại correctness test và đo chính thức `E-01` trên cùng một máy Linux/WSL2 ổn định (ghi nhận giới hạn TSan với `libgomp` nếu chạy race check).
  3. Phối hợp với TV1 thực hiện `H-03` (PCAM/contract review) và `H-06` (review chéo, correctness tổng thể).

## 22/12/2026 ICT — Chốt H-01 (Dot Product) & bàn giao H-02 / E-01, phiên antigravity-tv2-20261222-200133-ict

- Người dùng TV2, công cụ Antigravity (Gemini Helium (High)).
- Branch `feature/sequential-and-dot-product`, đã fast-forward `954f2d8` -> `94fe6a0` (gồm PR #1 `feature/parallel-kmeans` của TV1). **Không merge vào `main`.**
- **Trạng thái `H-01` (DONE)**:
  - Chuỗi commit core: `d1cbf1b` (`dot_seq`), `ef38967` (`dot_critical`), `790607f` (`dot_atomic`), `90ffbf4` (`dot_reduction`), `8c0d419` (`run_dot_product`).
  - Bộ test & CTest: `466d47d` (`tests/correctness/test_dot_product.py` + `dot_product_correctness` trong `CMakeLists.txt`); doc handoff trước đó `954f2d8`.
  - Đã tích hợp tuần tự cả 4 log TV2 vào `AI_USAGE.md`: `AI-20261218-001`, `AI-20261218-002`, `AI-20261218-003`, `AI-20261219-001` (+ `AI-20261222-001` cho phiên chốt này).
  - Đã cập nhật `TASKS.md` (`H-01` -> `DONE`), `CONTRIBUTIONS.md` (§2 ghi dòng đóng góp thực tế tách bạch phần tự viết và AI hỗ trợ), `WORKLOG.md`.
- **Bằng chứng kiểm chứng & lưu ý nền tảng (Windows, MinGW-W64 GCC 13.2.0 `C:\Strawberry\c\bin` đầu `PATH`)**:
  - Trên `954f2d8`: `cmake --build --preset release --parallel` **PASS** (exit `0`); `ctest --preset release --output-on-failure` **PASS**, 3/3 (`openmp_two_threads` 0.23s, `io_and_cli` 0.76s, `dot_product_correctness` 9.51s; tổng `10.55s`, exit `0`).
  - Trên `94fe6a0`:
    - `dot_product.exe` build **PASS** (`[ 96%] Built target dot_product`).
    - `kmeans.exe` build **FAIL** trên Windows (exit tổng `2`) vì `src/kmeans/parallel/storage.cpp:6` (từ bundle của TV1) dùng `#include <sys/mman.h>` chỉ có trên POSIX/Linux.
    - `ctest --preset release -R "^(openmp_two_threads|dot_product_correctness)$" --output-on-failure`: `openmp_two_threads` **PASS** (0.05s); `dot_product_correctness` **FAIL** (exit `8`) ở 2–3 subtest `n=1/2/3 seq` chỉ vì `timing_ms.compute == 0` do độ phân giải `std::chrono::steady_clock` trên Windows với `-O3` (mọi kiểm tra số học, cancellation, `N=10000`, đối chiếu chéo và 19 case lỗi exit `2` đều **PASS**).
  - **Linux/WSL2 & TSan với `libgomp`: SKIP** (máy TV2 chưa cài WSL2).
- **Blocker cần lưu ý**:
  1. Môi trường shell tại máy TV2 gặp lỗi chứng chỉ `schannel: SEC_E_UNTRUSTED_ROOT (0x80090325)` khi truy cập GitHub qua HTTPS (cần TV2 xử lý/push từ terminal tin cậy nếu push bị chặn).
  2. `src/kmeans/parallel/storage.cpp` cần Linux/WSL2 hoặc bản vá `#ifdef` nếu muốn biên dịch target `kmeans` trên Windows MinGW (ngoài phạm vi `H-01`, không sửa code TV1).
  3. Lưu ý `dot_product_correctness` kiểm tra nghiêm `timing_ms.compute > 0` theo `docs/DESIGN.md` — nên chạy xác nhận lại trên Linux.
- **Bàn giao bước tiếp theo**:
  1. **TV2 — `H-02` (K-means tuần tự)**: triển khai baseline `seq` + `random` init + test cases trong `src/kmeans/` và `tests/correctness/` (lưu ý `src/kmeans/core.cpp` trên `94fe6a0` đã nối dispatch song song của TV1; chỉ sửa phần `seq`/init thuộc phạm vi TV2, thống nhất với TV1 trước khi chỉnh file dùng chung).
  2. **TV1 + TV2 — `E-01` (Dot Product benchmark) & kiểm chứng Linux**: bàn giao chạy lại `dot_product_correctness`, kiểm tra `libgomp`/TSan (ghi nhận giới hạn) và đo benchmark chính thức `E-01` trên máy Linux ổn định (nếu TV1 có môi trường Linux).
  3. **TV1 + TV2 — `H-03`/`H-06`**: cross-review `src/dot_product/core.cpp` (gồm 2 lưu ý thẩm mỹ nhỏ: dòng trống trước `{` ở dòng 24, `} //namespace` dòng 79) và đồng bộ contract `docs/DESIGN.md` (đặc biệt lưu ý `timing_ms.compute` khi N cực nhỏ).
  4. Lưu ý mốc thời gian mới từ `94fe6a0`: **hạn nội bộ 24/12/2026**, **ngày bảo vệ 26/12/2026**.

## 22/12/2026 ICT — Ghi hợp đồng thiết kế `v1.2` cho H-02, phiên antigravity-tv2-20261222-211034-ict

- Người dùng TV2, công cụ Antigravity (Gemini Helium (High)).
- Branch `feature/sequential-and-dot-product`, base `febfaba` (đã gồm chốt `H-01`, không merge `main`).
- **Thay đổi thực tế:** Ghi mục `Sequential & initializer contract v1.2` vào [DESIGN.md](DESIGN.md) theo 7 khuyến nghị TV2 đã chọn (giữ nguyên lịch sử `v1`, `v1.1`, `Rocky K89-D/E`); cập nhật `AI_USAGE.md` (`AI-20261222-002` + bổ sung SHA `febfaba` cho `AI-20261222-001`), `WORKLOG.md`, `TASKS.md` (`H-02` vẫn `TODO`), `CONTRIBUTIONS.md` và [log phiên](ai_logs/antigravity-tv2-20261222-211034-ict.md). **Không sửa file code nào.**
- **Điểm chính của `v1.2`:** squared Euclidean + lowest-index tie; giữ nguyên tâm cụm rỗng; `max_c ||c_new - c_old||₂ <= tol` (`max_iter=100`, `tol=1e-4`, `--fixed-iterations`); `double`/`size_t`, không `N×K`, hỗ trợ `input.storage`; ưu tiên `--initial-centers`, `random` không lặp (`H-02`) và `kmeans++` `D(x)²` (`H-05`) dùng `std::mt19937_64(seed)`; `inertia_trace` sau update + luôn chạy `final_assignment`; bao chứa timer như `v1.1`, `seq` dùng fused 1-pass (`accumulation_ms = 0`).
- **Kiểm chứng:** Chỉ chỉnh Markdown; `git diff --check` và trạng thái commit/push sẽ được ghi trong báo cáo kết thúc phiên. Build/test K-means: **SKIP** (`seq` vẫn `NOT_IMPLEMENTED`).
- **Bước tiếp theo:**
  1. **TV1**: cross-review `docs/DESIGN.md v1.2`, xác nhận quyền ghi `src/kmeans/core.cpp` (hoặc thống nhất tách `src/kmeans/sequential/`).
  2. **TV2**: triển khai `H-02` (K-means tuần tự, `random` init, bộ test correctness) theo đúng `v1.2`.

## 22/12/2026 ICT — Bước 1 khung K-means tuần tự (H-02), phiên antigravity-tv2-20261222-232900-ict

- Người dùng TV2, công cụ Antigravity (Gemini Neon (High) lượt 1; Gemini Helium (Medium) lượt 2).
- Branch `feature/sequential-and-dot-product`, base `08416f3` (ahead 1 so với `origin/feature/sequential-and-dot-product`; không merge `main`).
- **Thay đổi thực tế:**
  - Tạo [sequential.hpp](../include/group89/sequential.hpp) và [sequential.cpp](../src/kmeans/sequential/sequential.cpp): khai báo `point_at`, `init_random_centers`, `run_sequential_kmeans`; cài đặt `point_at` (cả `input.storage` và `input.points`) và validation `v1.2` (ném `std::invalid_argument`, chống tràn `size_t`, quét `std::isfinite`); placeholder rõ ràng (`{}` / `std::nullopt`) cho P2–P3. Không sửa `core.cpp`, `main.cpp`, `parallel/*`, `CMakeLists.txt`.
  - Cập nhật `AI_USAGE.md` (`AI-20261222-003` + gắn SHA `08416f3` vào `AI-20261222-002`), `CONTRIBUTIONS.md`, `TASKS.md` (`H-02` -> `DOING`), `WORKLOG.md` và [log phiên](ai_logs/antigravity-tv2-20261222-232900-ict.md).
- **Kiểm chứng:** Compile-check đơn vị biên dịch `sequential.cpp` với `-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic` (MinGW GCC, `C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, 0 warning). `git diff --check`: **PASS** (exit `0`). Build/CTest toàn target `kmeans`: **SKIP**.
- **Bước tiếp theo:**
  1. **TV2**: triển khai `H-02` P2 (`init_random_centers` không lặp với `std::mt19937_64(seed)`) và P3 (Lloyd fused 1-pass, `inertia_trace`, `final_assignment`, `timing_ms`).
  2. **TV1**: cross-review `docs/DESIGN.md v1.2` và thống nhất thời điểm nối `src/kmeans/core.cpp` + `CMakeLists.txt`.

## 22/12/2026 ICT — Hoàn thiện `init_random_centers` & Lloyd fused 1-pass (H-02), phiên antigravity-tv2-20261222-235842-ict

- Người dùng TV2, công cụ Antigravity (Gemini Neon (High) lượt hướng dẫn/review; Gemini Helium (Medium) lượt nhật ký & commit/push).
- Branch `feature/sequential-and-dot-product`, base `c9764e4` (đã đồng bộ với `origin/feature/sequential-and-dot-product`; không merge `main`).
- **Thay đổi thực tế:**
  - **Code do TV2 tự viết:** [sequential.cpp](../src/kmeans/sequential/sequential.cpp) (394 dòng) — `init_random_centers` (Sparse Partial Fisher–Yates $O(k)$, `std::mt19937_64(seed)`, `isfinite`, comment `libstdc++`/`libc++`), ưu tiên `input.initial_centers`, giữ `kmeans++` trả `std::nullopt`, vòng lặp Lloyd tuần tự fused 1-pass (`for_each_point_row`, `find_nearest_center`, empty cluster unchanged, `count_sum == n`, `inertia_trace`, `final_assignment`, `timing_ms` khớp `lloyd.cpp`). AI tuân thủ `AGENTS.md`: chỉ hướng dẫn thiết kế và review, không tự sửa file C++.
  - **Tài liệu:** cập nhật `AI_USAGE.md` (`AI-20261222-004`, gắn SHA `c9764e4` vào `AI-20261222-003`), `CONTRIBUTIONS.md`, `TASKS.md` (`H-02` giữ `DOING`), `WORKLOG.md` và [log phiên](ai_logs/antigravity-tv2-20261222-235842-ict.md).
- **Kiểm chứng:** Compile-check `sequential.cpp` (`-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic`, MinGW GCC, `C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, 0 warning). `git diff --check`: **PASS** (exit `0`). Unit test correctness & build toàn `kmeans`: **SKIP**.
- **Lưu ý nhỏ:** Thiếu newline cuối tệp dòng 394; hành vi biên `1e200` khi một cụm `+inf` khớp `iteration.hpp`.
- **Bước tiếp theo:**
  1. **TV2** (+ AI hỗ trợ test harness): viết và chạy bộ unit test correctness cho `H-02` (có thể chạy trực tiếp trên Windows MinGW không vướng `<sys/mman.h>` của `storage.cpp`).
  2. **TV1**: cross-review `docs/DESIGN.md v1.2` và thống nhất thời điểm nối `src/kmeans/core.cpp` + `CMakeLists.txt`.

## 23/12/2026 ICT — Bộ unit test correctness C++17 cho K-means tuần tự (H-02), phiên antigravity-tv2-20261223-000500-ict

- Người dùng TV2, công cụ Antigravity (Gemini Neon (Medium)).
- Branch `feature/sequential-and-dot-product`, base `052bc32` (đã đồng bộ với `origin/feature/sequential-and-dot-product`; không merge `main`).
- **Thay đổi thực tế:**
  - Tạo [test_sequential_kmeans.cpp](../tests/correctness/test_sequential_kmeans.cpp): 11 nhóm unit test độc lập chạy trực tiếp trên Windows MinGW (dùng stub test-only cho `PointStorage::value()`, không phụ thuộc `<sys/mman.h>` của `storage.cpp`), phủ toàn bộ yêu cầu `v1.2`: `known_clusters`, `k_equals_1`, `k_equals_n`, `empty_cluster_retention`, `tie_breaking_lowest_index`, `duplicate_points`, `fixed_iterations_and_tol_zero`, `init_random_centers`, `u8_storage` (AoS `contiguous_u8`, SoA `value()`, và `NaN` storage), `kmeans_pp_returns_nullopt`, và `invalid_arguments`.
  - Cập nhật `AI_USAGE.md` (`AI-20261223-001` + gắn SHA `052bc32` vào `AI-20261222-004`), `CONTRIBUTIONS.md`, `TASKS.md`, `WORKLOG.md` và [log phiên](ai_logs/antigravity-tv2-20261223-000500-ict.md). Không sửa code C++ core hay `CMakeLists.txt`.
- **Lệnh chạy lại trên Windows PowerShell:**
  ```powershell
  $env:PATH = "C:\Strawberry\c\bin;$env:PATH"
  g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude tests/correctness/test_sequential_kmeans.cpp src/kmeans/sequential/sequential.cpp src/common/input.cpp -o $env:TEMP\test_sequential_kmeans.exe
  & "$env:TEMP\test_sequential_kmeans.exe"
  ```
- **Kiểm chứng:** Build **PASS** (exit `0`, 0 warning); chạy test **PASS 11/11** (exit `0`); `git diff --check` **PASS** (exit `0`). Linux/WSL2 & tích hợp target `kmeans`: **SKIP**.
- **Bước tiếp theo:**
  1. **TV1**: cross-review `docs/DESIGN.md v1.2` và thống nhất thời điểm nối `src/kmeans/core.cpp` + đăng ký CTest trong `CMakeLists.txt`.
  2. **TV2**: sau khi chốt tích hợp `H-02`, tiếp tục `H-05` (`kmeans++`) và chạy đối chiếu chéo `seq` vs OpenMP trên Linux (`H-06`).

## 23/12/2026 ICT — Triển khai K-means++ (`init_kmeans_pp_centers`, `H-05`), phiên antigravity-tv2-20261223-004638-ict

- Người dùng TV2, công cụ Antigravity (Gemini Carbon (High) lượt thiết kế; Gemini Helium (High) lượt từ chối tự viết code theo `AGENTS.md`; Gemini Neon (Medium/High) các lượt review, gợi ý tối ưu, kiểm chứng và cập nhật nhật ký/commit/push).
- Branch `feature/sequential-and-dot-product`, base `e8ddf95` (đã đồng bộ với `origin/feature/sequential-and-dot-product`; không merge `main`).
- **Thay đổi thực tế:**
  - **Code do TV2 tự viết:** [sequential.hpp](../include/group89/sequential.hpp) (28 dòng) và [sequential.cpp](../src/kmeans/sequential/sequential.cpp) (535 dòng) — bổ sung `init_kmeans_pp_centers` (cập nhật tăng dần `min_dist_sq` dài `N` không cấp phát `N×K`, `std::mt19937_64(seed)`, `copy_point_row` fast-path dùng chung, bỏ đọc `is_chosen` trong roulette wheel + chốt chặn `last_positive_idx`, thoát sớm nhánh suy biến `sum(D(x)²) == 0` bằng `remaining` + partial Fisher–Yates, tách lỗi non-finite `std::invalid_argument` vs tràn `+inf` `std::runtime_error`) và nối vào nhánh `options.init == "kmeans++"` trong `run_sequential_kmeans` (giữ nguyên thứ tự ưu tiên tuyệt đối `input.initial_centers`). AI tuân thủ `AGENTS.md`: từ chối tự viết code thuật toán, chỉ phân tích thiết kế, review và gợi ý tối ưu.
  - **Tài liệu:** cập nhật `AI_USAGE.md` (`AI-20261223-002` + gắn SHA `e8ddf95` vào `AI-20261223-001`), `CONTRIBUTIONS.md`, `TASKS.md` (`H-05` -> `DOING`), `WORKLOG.md` và [log phiên](ai_logs/antigravity-tv2-20261223-004638-ict.md). Không sửa `core.cpp`, `main.cpp`, `parallel/*`, `CMakeLists.txt` hay `test_sequential_kmeans.cpp`.
- **Kiểm chứng (Windows MinGW GCC, `C:\Strawberry\c\bin` đầu `PATH`):**
  - Compile-check `sequential.cpp` (`-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic`): **PASS** (exit `0`, 0 warning).
  - Biên dịch & chạy bộ test `H-02` cũ `tests/correctness/test_sequential_kmeans.cpp`: biên dịch **PASS** (exit `0`, 0 warning); chạy **10/11 PASS**, **1 FAIL** (`kmeans_pp_returns_nullopt`, exit `1` — đúng kỳ vọng do `kmeans++` giờ trả kết quả hợp lệ thay vì `std::nullopt`).
  - `git diff --check`: **PASS** (exit `0`).
  - Unit test chuyên biệt cho `H-05`, build/CTest toàn target `kmeans` & Linux/WSL2: **SKIP**.
- **Lưu ý nhỏ:** `sequential.hpp` và `sequential.cpp` hiện thiếu newline cuối tệp; bộ test `test_sequential_kmeans.cpp` cần cập nhật ở bước kế tiếp.
- **Bước tiếp theo:**
  1. **TV2** (+ AI hỗ trợ test): cập nhật [test_sequential_kmeans.cpp](../tests/correctness/test_sequential_kmeans.cpp) thay `kmeans_pp_returns_nullopt` bằng bộ unit test đầy đủ cho `H-05` (end-to-end, tất định/tỉ lệ $D(x)^2$, biên `K=1/N`, `sum(D(x)²) == 0`, underflow, `u8` AoS/SoA/NaN, tràn `+inf`) và chạy PASS toàn bộ trên MinGW GCC.
  2. **TV1**: cross-review `docs/DESIGN.md v1.2` và thống nhất thời điểm nối `src/kmeans/core.cpp` + đăng ký CTest trong `CMakeLists.txt`, rồi chạy đối chiếu chéo `seq` vs OpenMP trên Linux (`H-06`).

## K89-FINAL-INTEGRATION-01 · TV1 · 23/12/2026 22:41 ICT · audit

Fresh feature/final-integration at 61a3dc2, main 0d70cfe, base 94fe6a0.
Merge-tree equals HEAD; no merge. SSH clone identity unset. Original standalone
suite exit 1 (10/11, obsolete nullopt assertion at line 535). Missing: sequential
target linkage, CTest registration, direct comparison, official dispatch and
parallel initialization. Hermes owns only build/test/tools/docs during session.
TV1 retains core.cpp and parallel/lloyd.cpp; no source algorithm change.
Resume: `git status -sb; git diff --check; cmake -S . -B build-debug -DCMAKE_BUILD_TYPE=Debug`.

## K89-FINAL-INTEGRATION-01 · 23/12/2026 22:52 ICT · TV1 review

Branch feature/final-integration at 61a3dc2, base 94fe6a0, origin/main 0d70cfe.
Unstaged changes and new files only (tests, CMake, tools, config, docs); no
commit, merge or push. No job or exclusive writer retained. Milestones supersede
earlier entries: 24/12 functionality, 25/12 official benchmark, 28/12 presentation.
TV2 slide/LaTeX only. TV1 next: H-02/H-05 src/kmeans/core.cpp:8–9 and
src/kmeans/parallel/lloyd.cpp:22, then H-06. Keep --initial-centers precedence.
Release/Debug/sanitized CTest 6/6 each, direct seq vs parallel 42 comparisons,
standalone 14/14, pytest 59 PASS 6 SKIP; CLI 21 BLOCKED, not ready for PR.
No full run. From root with project venv active:
`git status -sb; git diff --check; cmake --build build-release --parallel 4 && ctest --test-dir build-release --output-on-failure && python3 tests/correctness/check_final_cli.py build-release`
Require exit 0 and 27/27 before re-running pilot-gate. See docs/FINAL_INTEGRATION.md
for matrix, commands, evidence limits and E-01/E-02 sequencing.

## K89-FINAL-INTEGRATION-02 · TV1 · 23/12/2026 23:04 ICT

Supersedes the blocked CLI state in checkpoint 01. Resumed feature/final-integration
HEAD 61a3dc2, base 94fe6a0; local origin/main 0d70cfe was not refreshed. Existing
dirty workspace retained. Hermes was authorized to connect existing functions in
src/kmeans/core.cpp and src/kmeans/parallel/lloyd.cpp only. No student algorithm,
test or runner edits. No staging/commit/push/PR. No writer or job retained.

Gate 6 passed/21 blocked → 27 passed/0 blocked. Release, Debug and build-checked
ASan+UBSan CTest each 6/6; pytest 59 passed/6 evidence-dependent skips. Native
pilot-gate: seq/local/hybrid × random/kmeans++, seed 89, 30 valid; not E6.
Evidence directory sibling `evidence-20261223-230140/`, keep it outside Git.

TV1 next: H-06 review both core files plus checkpoint 01 changes. From repo root:
`unset PYTHONPATH PYTHONHOME; source ../env-20261221-160450/bin/activate`
`git status -sb; git diff --check; git diff -- src/kmeans/core.cpp src/kmeans/parallel/lloyd.cpp`
`cmake --build build-release --parallel 4 && ctest --test-dir build-release --output-on-failure && python3 tests/correctness/check_final_cli.py build-release`
After human approval only: verify Git identity, clean reviewed commit and rebuild
at that SHA before E-01/E-02. Runner also requires explicit approval. No full E0–E6,
SIFT10M or TSan performed. TV2 retains slide/report work. See AI-20261223-004.

## K89-FINAL-INTEGRATION-03 · TV1 · 23/12/2026 23:39 ICT · BLOCKED

feature/final-integration HEAD 61a3dc2, base 94fe6a0, origin/main 0d70cfe.
Merge-tree equals HEAD tree. Previous dirty changes retained; review docs and AI
log added, index empty. Local TV1 identity verified. No worker or writer retained.
All three builds passed CTest 6/6 and CLI 27/27; pytest 59 passed, 6 skipped.
No benchmark/pilot; no release. HIGH: scripts/final_matrix.py:112–114,268–269
passes spread/cores to std_thread as well as OpenMP. A standalone libgomp startup
diagnostic narrowed 16 logical CPUs to CPU 0 and 8 (one core). E1 rankings unsafe.
TV1 next: approve a runner-only per-child environment fix, check worker masks,
add a no-measurement test and re-review. Compare scripts/rocky_tournament.py:152–153.
Resume from root: `git status -sb; git diff --check; git rev-parse HEAD origin/main`.
`unset PYTHONPATH PYTHONHOME; source ../env-20261221-160450/bin/activate`
`ctest --test-dir build-release --output-on-failure && python3 tests/correctness/check_final_cli.py build-release`
Do not stage or publish while HIGH remains. No automatic merge or performance runs.

## K89-FINAL-INTEGRATION-04/04B · TV1 · 23/12/2026 23:56 ICT

Pre-publication: feature/final-integration from 61a3dc2, base 94fe6a0, origin/main
0d70cfe. Integration work pending commit, no benchmark active at this checkpoint.
Hermes runner edits only this session. P13 masks checked 4/8T, E6 validation and
resource/resume guards installed. CTest 6/6 and CLI 27/27 each on Release, Debug,
ASan+UBSan; infrastructure 63 passed, six evidence skips. No TSan. Review current
state with `git status -sb; git rev-parse HEAD; git diff --check`. Use one writer
only. Before starting or resuming, check the external run log and active jobs.
Run ID final-benchmark-20261223-235159, sibling directory of repository. Do not
duplicate any run. Post-push status, actual commit and artifact checksums will be
recorded there. No kernel edits, merge or commits after official measurements start.

## 24/12/2026 ICT — Audit & kiểm chứng chốt H-02 (`REVIEW PENDING`), phiên antigravity-tv2-20261224-091029-ict

- Người dùng: TV2 (chủ sở hữu `H-02`; chờ TV1/TV2 ký xác nhận cross-review); công cụ: Antigravity (Gemini Helium (High)).
- Branch: `feature/final-integration` (tracking `origin/feature/final-integration`), HEAD `c79b8c4` (xác minh tổ tiên gồm `61a3dc2` và `8b3d777`). Không commit, push, merge hay đổi Git identity.
- **Trạng thái `H-02`:** `DOING · chờ ký duyệt TV1/TV2` (`REVIEW PENDING` — không tự chuyển `DONE` khi chưa có xác nhận người review).
- **Tóm tắt audit (a)–(i):** Không phát hiện lỗi chặn correctness ở `seq`/`random`; tuân thủ `docs/DESIGN.md v1.2` về validation/overflow/`isfinite`, ưu tiên `--initial-centers` > `random` (`std::mt19937_64`, không lặp), squared Euclidean + lowest-index tie, empty cluster unchanged, `max_shift <= tol` & `--fixed-iterations`, `inertia_trace` & `final_assignment`, không `N×K` + hỗ trợ `input.storage`, timing scope (`accumulation_ms = 0`), wiring `core.cpp`/`parallel/lloyd.cpp` và `CMakeLists.txt`.
- **Lưu ý nhỏ tồn đọng (không tự sửa C++):**
  1. `include/group89/sequential.hpp` và `src/kmeans/sequential/sequential.cpp` thiếu newline cuối tệp.
  2. `src/kmeans/parallel/lloyd.cpp:21` thiếu kiểm tra `(x.storage->contiguous_u8 && !x.storage->u8)` khi có `--initial-centers`.
  3. Non-contiguous `input.storage` kiểm tra `std::isfinite` lazy (không quét eager trước vòng lặp).
  4. Tràn `+inf` ở một cụm khi cụm khác hữu hạn bị bỏ qua giống nhau ở `sequential.cpp:315-330` và `iteration.hpp:22-35` (lưu ý `H-06`).
  5. `CMakeLists.txt:82-84` (`sequential_test`) chưa gắn tường minh `-Wall -Wextra -Wpedantic`.
- **Kiểm chứng thực tế:**
  - Windows MinGW-W64 GCC `13.2.0` (`C:\Strawberry\c\bin` đầu `PATH`): compile **PASS** (exit `0`, 0 warning); `test_sequential_kmeans.exe` **PASS 14/14** (exit `0`).
  - Linux `cmake`/`ctest`/`check_final_cli.py` & target `kmeans` trên Windows: **SKIP** (WSL2 chưa cài; `src/kmeans/parallel/storage.cpp:6` dùng `<sys/mman.h>`).
- **Tài liệu đã cập nhật:** [DESIGN.md](DESIGN.md) (`v1.2`), [TASKS.md](../TASKS.md), [CONTRIBUTIONS.md](../CONTRIBUTIONS.md), [AI_USAGE.md](../AI_USAGE.md) (`AI-20261224-001`), [WORKLOG.md](../WORKLOG.md), và [log phiên](ai_logs/antigravity-tv2-20261224-091029-ict.md).
- **Bước tiếp theo cho TV1/TV2:**
  1. TV1/TV2 xác nhận ký duyệt `H-02` + `docs/DESIGN.md v1.2` → chuyển `H-02` sang `DONE`.
  2. TV2 (nếu cần) thêm newline cuối tệp ở `sequential.hpp` và `sequential.cpp`.
  3. Đồng bộ lại dòng `H-05` trong `TASKS.md` và `CONTRIBUTIONS.md` (đã có `61a3dc2`, `8b3d777` và test 14/14, hiện còn ghi trạng thái cũ).
  4. TV1 + TV2 ký cross-review `H-06` (lưu ý kiểm tra lại hành vi `+inf` và `lloyd.cpp:21`), và cập nhật slide/báo cáo LaTeX.

## 24/12/2026 ICT — Audit, kiểm chứng & đồng bộ tài liệu H-05 (`REVIEW PENDING`), phiên antigravity-tv2-20261224-091600-ict

- Người dùng: TV2 (chủ sở hữu `H-05`; chờ TV1/TV2 ký xác nhận cross-review); công cụ: Antigravity (Gemini Helium (High)).
- Branch: `feature/final-integration` (tracking `origin/feature/final-integration [ahead 1]`), HEAD `ebe8a25` (sạch đầu phiên; tổ tiên gồm `61a3dc2`, `8b3d777`, `c79b8c4`; bản tài liệu `H-02` đã nằm trong commit `ebe8a25`). Không commit, push, merge hay đổi Git identity.
- **Trạng thái `H-05`:** `DOING · chờ ký duyệt TV1/TV2` (`REVIEW PENDING` — không tự chuyển `DONE` khi chưa có xác nhận người review).
- **Tóm tắt audit (a)–(j):** Không phát hiện lỗi chặn correctness ở `init_kmeans_pp_centers` và nhánh `options.init == "kmeans++"`. Đạt `docs/DESIGN.md v1.2 §3, §5`: validation/`size_t` overflow/`isfinite`, chọn tâm đầu đều với `std::mt19937_64(seed)` + nhánh `K==1`, `min_dist_sq` dài `N` (không `N×K`, bộ nhớ phụ $O(N + K·D)$), roulette wheel tỉ lệ $D(x)^2$ + `last_positive_idx`, nhánh suy biến `sum_dist_sq == 0` thoát sớm bằng `remaining` + partial Fisher–Yates, tách `std::invalid_argument` vs `std::runtime_error`, ưu tiên tuyệt đối `--initial-centers` > `"kmeans++"`, hỗ trợ `input.storage` (fast-path `contiguous_u8` + non-contiguous `storage.value()`), và wiring dùng chung trong `core.cpp`/`parallel/lloyd.cpp`.
- **Khoảng trống kiểm thử & lưu ý nhỏ tồn đọng (KHÔNG tự sửa file C++ hay file test):**
  1. `test_sequential_kmeans.cpp` hiện có 4 test `pp_*` (14/14 PASS); đề xuất bổ sung nếu được duyệt: `u8` AoS/SoA/`nan_test` qua `init_kmeans_pp_centers`, tràn `+inf` trong `d2`/`sum_dist_sq` ném `std::runtime_error`, underflow/trọng số rất nhỏ, kiểm tra định hướng xác suất $D(x)^2$, `invalid_arguments` cho `init_kmeans_pp_centers`, và replay hội tụ đa vòng trên dataset nhiều cụm.
  2. **Benchmark `E6` chính thức chưa có** trong repo (`results/kmeans/` chỉ có `verified`, chưa có raw/summary `random` vs `kmeans++` với `>=5` seed ghép cặp).
  3. `include/group89/sequential.hpp` và `src/kmeans/sequential/sequential.cpp` thiếu newline cuối tệp.
  4. `src/kmeans/parallel/lloyd.cpp:21` thiếu kiểm tra `(x.storage->contiguous_u8 && !x.storage->u8)` khi có `--initial-centers` ngoài; lazy `isfinite` cho non-contiguous storage; hành vi `+inf` trong `find_nearest_center` khớp `iteration.hpp`; `CMakeLists.txt:82-84` (`sequential_test`) chưa gắn tường minh `-Wall -Wextra -Wpedantic`.
- **Kiểm chứng thực tế:**
  - Windows MinGW-W64 GCC `13.2.0` (`C:\Strawberry\c\bin` đầu `PATH`): compile `-Wall -Wextra -Wpedantic` **PASS** (exit `0`, 0 warning); `test_sequential_kmeans.exe` **PASS 14/14** (exit `0`).
  - Linux `cmake`/`ctest`/`check_final_cli.py` & target `kmeans` trên Windows: **SKIP** (WSL2 chưa cài; `src/kmeans/parallel/storage.cpp:6` dùng `<sys/mman.h>`). Bằng chứng Rocky lịch sử ở `docs/FINAL_INTEGRATION.md` (6/6 CTest, 27/27 CLI) không được chạy lại trong phiên này.
- **Tài liệu đã cập nhật:** [DESIGN.md](DESIGN.md) (`v1.2 §5`), [TASKS.md](../TASKS.md), [CONTRIBUTIONS.md](../CONTRIBUTIONS.md), [AI_USAGE.md](../AI_USAGE.md) (`AI-20261224-002`), [WORKLOG.md](../WORKLOG.md), và [log phiên](ai_logs/antigravity-tv2-20261224-091600-ict.md).
- **Bước tiếp theo cho TV1/TV2:**
  1. TV1/TV2 xác nhận ký duyệt `H-02` và `H-05` (`docs/DESIGN.md v1.2`) → chuyển `DONE`.
  2. TV2/TV1 quyết định có cho phép bổ sung các test biên `H-05` vào `test_sequential_kmeans.cpp` và có thêm EOF newline cho `sequential.hpp`/`sequential.cpp` không.
  3. TV1 quyết định chạy benchmark `E6` chính thức trên Linux (`random` vs `kmeans++`, `>=5` seed ghép cặp).
  4. TV1 + TV2 ký cross-review `H-06`, và cập nhật slide/báo cáo LaTeX.

## 24/12/2026 ICT — TV2 duyệt đóng H-02/H-05, bổ sung 6 test biên & EOF newline, phiên antigravity-tv2-20261224-092200-ict

- Người dùng: TV2; công cụ: Antigravity (Gemini Helium (High)); branch `feature/final-integration` (`ebe8a25`, chưa commit/push/merge).
- **Trạng thái:** `H-02` và `H-05` → **DONE** (TV2 duyệt đóng 24/12/2026; TV1 cross-review chờ ở `H-06`).
- **Thay đổi thực tế:**
  - Thêm EOF newline (`\r\n`) cho [sequential.hpp](../include/group89/sequential.hpp) (952 B) và [sequential.cpp](../src/kmeans/sequential/sequential.cpp) (20748 B); không đổi logic thuật toán.
  - Bổ sung 6 nhóm test biên `H-05` vào [test_sequential_kmeans.cpp](../tests/correctness/test_sequential_kmeans.cpp) (44833 B): `pp_u8_storage_and_nan`, `pp_overflow_runtime_error`, `pp_underflow_and_tiny_weights`, `pp_d2_probability_bias`, `pp_invalid_arguments`, `pp_multicluster_convergence_replay`.
  - Đồng bộ [TASKS.md](../TASKS.md), [CONTRIBUTIONS.md](../CONTRIBUTIONS.md), [DESIGN.md](DESIGN.md), [AI_USAGE.md](../AI_USAGE.md) (`AI-20261224-003`), [WORKLOG.md](../WORKLOG.md) và [log phiên](ai_logs/antigravity-tv2-20261224-092200-ict.md).
- **Kiểm chứng:** Windows MinGW-W64 GCC `13.2.0` (`-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic`): compile **PASS** (exit `0`, 0 warning), **20/20 PASS** (exit `0`). Linux CTest/`check_final_cli.py`: **SKIP** (host Windows chưa cài WSL2).
- **Bước tiếp theo:** TV2/TV1 review diff & commit; TV1 chạy lại CTest Linux cho `sequential_correctness` (20/20), quyết định chạy `E6` chính thức trên Linux, ký cross-review `H-06` (lưu ý `lloyd.cpp:21`, hành vi `+inf` ở `find_nearest_center`/`iteration.hpp`, cờ warning `sequential_test` trong `CMakeLists.txt`), và cập nhật slide/LaTeX.

## 24/12/2026 ICT — Audit & kiểm tra cổng runner E-01 trên Windows (`BLOCKED`), phiên antigravity-tv2-20261224-093317-ict

- Người dùng: TV2 (chủ sở hữu `E-01`); công cụ: Antigravity (Gemini); branch `feature/final-integration`, base HEAD `d533476` (sạch trước phiên; chưa commit/push/merge).
- **Trạng thái `E-01`:** **BLOCKED** trên host Windows hiện tại (không tự sửa runner hay chạy số đo không chuẩn; không sửa `src/dot_product/*`, `src/kmeans/*`, `configs/kmeans.json`, `results/kmeans/*`).
- **Kết quả kiểm tra đã đạt:**
  - Clean checkout `d533476`: **PASS** (exit `0`).
  - Môi trường host: Windows 11 Home `10.0.26300` (64-bit), CPU Intel Core i7-13620H (10 nhân vật lý / 16 luồng logic), RAM ~15.70 GiB (~4.61 GiB khả dụng), MinGW-W64 GCC `13.2.0` (`C:\Strawberry\c\bin`), CMake `3.29.2`, Python `3.13.9` (Anaconda base, chưa có `.venv`), **WSL2 chưa cài** (`wsl --list --quiet` exit `1`).
  - `cmake --build --preset release --target dot_product --parallel` (`C:\Strawberry\c\bin` đầu `PATH`): **PASS** (exit `0`, cờ `-O3 -DNDEBUG -std=c++17 -Wall -Wextra -Wpedantic -fopenmp`; lưu ý preset `release` chưa đặt `-ffp-contract=off`).
  - `python tests/correctness/test_dot_product.py --binary build/dot_product.exe` (`OMP_DYNAMIC=FALSE`): **PASS 7/7** (`9.444s`, exit `0`; không gặp dao động `timing_ms.compute == 0`).
- **Blocker chặn Bước 4–5 (sinh dữ liệu E0, đo benchmark chính thức, summary/plot/notes):**
  1. `scripts/final_matrix.py`: phụ thuộc cứng Linux/POSIX — `ModuleNotFoundError: No module named 'fcntl'` (exit `1`, dòng 4), ngoài ra dùng `/usr/bin/time` (dòng 151), `os.getloadavg()`/`os.sched_getaffinity(0)` (dòng 51–52, 279), `start_new_session`/`os.killpg` (dòng 153–158), binary không `.exe` (dòng 117, 290).
  2. `scripts/capture_env.py`: `AttributeError: module 'os' has no attribute 'getloadavg'` (exit `1`, dòng 107), tiếp đó gọi `platform.freedesktop_os_release()` (dòng 114, Linux-only), `ldd` (dòng 79), `env` (dòng 87), và `build / target` thiếu `.exe` (dòng 77, 87).
  3. `scripts/benchmark.py`: dòng 187–189 kiểm `args.build_dir / algorithm` (thiếu `.exe` trên Windows), dòng 191 gọi `capture_env.capture(...)`, không có affinity OS trên Windows; ngoài ra smoke fixture `dp-known/left.csv` báo `size or checksum mismatch` (exit `2`) vì `git config core.autocrlf = true` đổi LF→CRLF (`9 B` vs `6 B`).
- **Tài liệu đã cập nhật:** [TASKS.md](../TASKS.md), [CONTRIBUTIONS.md](../CONTRIBUTIONS.md), [AI_USAGE.md](../AI_USAGE.md) (`AI-20261224-004`), [WORKLOG.md](../WORKLOG.md), và [log phiên](ai_logs/antigravity-tv2-20261224-093317-ict.md). Chưa tạo raw/summary/figures/notes dưới `results/dot_product/`.
- **Bước tiếp theo cho TV2 (và TV1):**
  1. Review diff nhật ký phiên này và commit trên `feature/final-integration` để giữ checkout sạch trước khi đo chính thức.
  2. **Khuyến nghị:** Chạy `E-01` trên máy Linux/Rocky ổn định (hoặc cài WSL2 Ubuntu trên máy TV2) từ checkout sạch, build `-O3 -DNDEBUG -ffp-contract=off`, chạy `test_dot_product.py`, sinh `dp-small`/`dp-medium`/`dp-large`, chạy `scripts/benchmark.py --config configs/dot_product.json` (hoặc `scripts/final_matrix.py --study E0 --approve`), rồi chạy `summarize.py`, `plot_results.py` và soạn `results/dot_product/notes/<run-id>.md` (`DRAFT`).
  3. (Chỉ nếu bắt buộc đo trên Windows) TV2 duyệt trước một task hạ tầng riêng để vá tính tương thích Windows cho `scripts/capture_env.py` và `scripts/benchmark.py` (`.exe`, `getloadavg`, `os` metadata, `OMP_PROC_BIND`/`OMP_PLACES`, `-ffp-contract=off`), commit sạch rồi mới chạy đo và ghi rõ giới hạn nền tảng Windows.

## 24/12/2026 15:12 ICT · K89-FINAL-INTEGRATION-05 → 06

05 hoàn tất 14:52 ICT; V2 ngoài Git đã kiểm tra SHA-256 và 5 lần đo seq sau warmup.
06: clone riêng `feature/final-integration` từ `7d1b1f9`, main `0d70cfe`. Không còn benchmark chạy.
Hermes/TV1 giữ quyền ghi riêng tooling, test, CMake và docs trong lúc review; thay đổi local chưa stage tại mốc này.
Release, Debug, ASan+UBSan 7/7; CLI 27; oracle kèm Iris 756; pytest infra 121 pass, 6 skip vì thiếu evidence cũ.
Kiểm lại: `python3 scripts/final_matrix.py --plan-json`, `python3 -m pytest -q -rs tests/infra`,
`ctest --test-dir build-release --output-on-failure`. Xem [V2](FINAL_BENCHMARK.md).
Chờ review độc lập trước commit và xác minh sau commit. Không chạy lại 22 cấu hình hoãn.

### 15:15 ICT · bàn giao 06

Đã sửa các phát hiện về hard link, quyền file và xác thực warmup/timing. Review AI lần hai
không còn phát hiện trong phạm vi kiểm tra lại. Infra 128 PASS, 6 SKIP như trên; runner 71 PASS.
Không có tiến trình đo hoặc writer khác. Kết thúc quyền ghi nội dung của Hermes; chỉ còn
kiểm tra commit, xuất bản đúng nhánh PR #3 và báo cáo ngoài Git. TV1 kiểm tra
`git log --oneline 7d1b1f9..HEAD` và `git diff --stat 7d1b1f9 HEAD` trước quyết định merge.
TV2 giữ riêng slide/LaTeX. Không tự động merge hoặc bắt đầu nhiệm vụ kế tiếp.

## K89-FINAL-INTEGRATION-07 · 24/12/2026 23:47 ICT · TV1

`feature/final-integration` từ `95dc535`, main `0d70cfe`; thay đổi local chưa stage.
Hermes là writer duy nhất cho runner, test và tài liệu review. Không chạy benchmark.
Build mới Release/Debug/ASan+UBSan 7/7 từng bản, CLI 27, seq 20, API 42, A1 7.
`python3 -m pytest -q tests/infra/test_finalization.py`: 40 PASS; infra 168 PASS, 6 SKIP cũ.
Kiểm tra lại bằng `python3 -m pytest -q -rs tests/infra` và `python3 scripts/final_matrix.py --plan-json`.
Đang review trước commit. SSH chỉ cho Git; body PR #3 cần TV1 cập nhật nếu không có API ghi.
Không động đến `docs/final-presentation`, LaTeX, dữ liệu hoặc kernel.

### 23:49 ICT · kết thúc kiểm thử 07

Đã xử lý thêm checksum cũ chứa log và backup phục hồi. `python3 -m pytest -q -rs tests/infra`
đạt 170 PASS, 6 SKIP cũ; 42 test finalization, 83 test recovery tính cả finalization.
CTest 7/7 từng bản khi chạy lại. Kết quả tổng hợp V2 không đổi. Không còn runner hay writer phụ.
Hermes kết thúc chỉnh sửa, chỉ còn kiểm tra và phát hành trên nhánh PR #3. Xem báo cáo ngoài Git
để xác nhận remote. TV1: `git log --oneline 95dc535..HEAD`, `git diff --stat 95dc535 HEAD`,
duyệt `PR_DESCRIPTION_FINAL.md` rồi cập nhật body thủ công. Không tự merge.
