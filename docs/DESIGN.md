# Design contract — pending human approval

Xem PROJECT_PLAN_AGENT.md §4.2. Hai bài có CLI/JSON schema và targets độc lập. Historical Phase A interface below; the 12/12 amendment authorizes parallel core implementation. Sinh viên chốt dtype, format, tolerance, tie-breaking, empty-cluster policy, max iterations, final SSE/assignment và precision. Ghi version contract, quyết định, ngày và reviewer trước khi triển khai. Không báo thành công khi NOT_IMPLEMENTED.

## Hợp đồng hạ tầng v1 (06/12/2026 ICT, chờ TV1 và TV2 duyệt)

| Thành phần | A1 | A2 |
|---|---|---|
| C++ | `include/group89/core.hpp`, `run_dot_product` | `include/group89/core.hpp`, `run_kmeans` |
| Truyền dữ liệu | `--left`, `--right`, `--n`, `--format` | `--input`, `--n`, `--d`, `--k`, `--format`; tùy chọn `--initial-centers` |
| CSV | Hai vector N×1, mỗi tệp một cột | Ma trận N×D; tâm đầu K×D cùng format |
| Binary | Hai tệp N×1, IEEE-754 little-endian | N×D row-major, IEEE-754 little-endian |
| Tùy chọn | `--variant seq|critical|atomic|reduction`, `--threads` | `--variant seq|assignment|atomic|local`, `--threads`, `--init random|kmeans++`, `--seed`, `--max-iter`, `--tol` |

CSV thuần, không header, mỗi giá trị là số thập phân hữu hạn, dấu phẩy phân cột.
Binary không có header. File nhãn nằm ngoài interface. Runner đọc manifest để có
shape và xác minh SHA-256 trước khi gọi C++. Luồng tuần tự yêu cầu p=1.
Nếu truyền tâm đầu, core dùng chính các tâm đó; `init` và `seed` vẫn định danh
cấu hình đã khai báo. TV2 xác nhận initializer dùng chung cho các variant.

- Standard output dành cho một JSON object. Standard error ghi chẩn đoán.
  `--help` in trợ giúp, exit 0. Lỗi input/serialize trả `ERROR`, exit 2.
  Placeholder trả `NOT_IMPLEMENTED`, exit 78, không có trường số đo.
- Schema v1 khi thành công có `schema_version=1`, `status=OK`, `algorithm`,
  `variant`, `N`, `threads_requested`, `threads_actual` và `timing_ms`.
  Dot Product thêm số hữu hạn `result`. K-means thêm `D,K,init,seed,max_iter,tol`,
  `iterations`, boolean `converged`, `inertia` là SSE cuối hữu hạn và không âm.
- K-means có thể xuất `inertia_trace` với một SSE hữu hạn mỗi vòng.
  `--emit-solution yes` yêu cầu core trả thêm `labels` dài N trong [0,K) và
  `centroids` phẳng K×D ở stdout để test correctness. Mặc định bỏ hai mảng này khi timing.
- `load` đo đọc input và tâm đầu; `total` đo từ lúc vào `main` tới khi core trả,
  trước serialize JSON. `compute` bắt đầu sau load, bao gồm init và vòng lặp ở A2.
  `init`, `iteration_wall`, `assignment`, `accumulation`,
  `merge_update` đo wall-clock theo phần. Các scope con có thể chồng lắp.
  Ghi các khoảng bao chứa nhất quán, không cộng scope con thành total.
- Kết quả `OK` yêu cầu compute/total dương và số luồng thực đúng số yêu cầu.
  Quy ước trường vắng mặt tùy bài. Số không hữu hạn và thời gian âm là lỗi.

### Việc cần quyết định trước khi viết core

TV1 và TV2 ghi ở đây ngày, phương án, reviewer và bằng chứng test cho định nghĩa tol,
cụm rỗng, tie-breaking, final assignment/SSE, precision, trace và phạm vi timer.
TV2 chuẩn bị contract và correctness baseline; TV1 đối chiếu các phương án song song.
Giữ một người viết `src/kmeans/core.cpp` mỗi thời điểm; tách file nếu cả hai cần làm đồng thời.

## Parallel contract v1.1 — 12/12/2026

User-authorized contract; implementation by Codex, human code review pending.
Dispatch in `src/kmeans/core.cpp` preserves `seq` as exit 78 placeholder.
No official initializer is implemented. All implemented variants require a fixed
`--initial-centers` file; otherwise exit 78. Defaults: max_iter=100, tol=1e-4.
Centroids/sums float64, counts size_t, full Lloyd assignment over every K,
lowest-index tie, empty cluster unchanged, max Euclidean displacement <= tol.
Final assignment/SSE always uses final centroids, including when iteration cap hits.
Finite input and arithmetic checks reject overflow with ERROR/2. No N×K allocation.

P01 assignment: parallel labels then serial sums. P02 critical and P03 atomic:
fused assignment/accumulation with global synchronization. P04 lock: RAII per-cluster
locks. P05 local: separate assignment/accumulation, serial merge. P06 array_reduction:
OpenMP array sections. P07 fused_reduction: local fusion, merge parallel by K.
P08 persistent: one team across Lloyd iterations with barriers, serial merge/update.
P09 cache_aware: aligned/padded local sums, padded integer counts, parallel K merge;
aligned sums/counts are reused across iterations.
P10 simd: portable `omp simd` distance reduction; changed floating reduction order
is validated within tolerance. No fast-math. P11 blocked: 256-point blocks, all K/D.
P13 std_thread: explicit per-iteration threads, exception-safe join, static partition.
P14 tasks: taskloop grainsize 256, worker-local buffers, implicit taskgroup before merge.
P12 hybrid awaits ablation evidence; no fastest-method claim.
OpenMP worksharing uses schedule(runtime); select OMP_SCHEDULE explicitly.

The existing schema_version=1 is retained with additive `timing_ms.final_assignment`.
Old required timing fields remain. Fused methods put their combined scope in
`assignment`, with accumulation=0 meaning **not separately measured**, not free work.
Some merge scopes overlap assignment; never sum component times. `iteration_wall`
also includes SSE trace measurement: fixed labels with updated centers per iteration.
`compute` includes validation, scratch allocation, trace and final assignment.
`load` includes finite scan for float64; mmap uint8 defers page faults to compute.
No claim of cold-cache measurements. Initial-center input format can differ via
`--centers-format`. `u8bin` maps read-only and `--n` selects a logical prefix.
A memory guard rejects a resident estimate above 70% of Linux MemAvailable before load.

Review focus: barrier visibility, reduction order, tie/empty policy, trace objective,
SIMD near-tie sensitivity, fixed centers and timer comparability. ASan/UBSan PASS
is not a proof of absence of races; see RUNBOOK for race-tool limitations.

Storage extension: `--format raw` accepts explicit dtype/layout/backend/physical rows.
AoSoA uses blocks of 32, padding excluded from logical N; SoA stride is source rows.
All representations are converted losslessly from SIFT uint8 in bounded chunks,
with readback and logical uint8 SHA-256. Raw floating input is finite-scanned at load.
`--fixed-iterations yes` runs exactly max_iter updates; converged reports the last
update's displacement condition. Default mode still stops on convergence.
Compiler capability probe gates array-section reduction; unsupported builds keep
it non-success/NOT_IMPLEMENTED and must record SKIP, rather than substituting a method.

P13 now uses std::thread for trace and final assignment too; no OpenMP team is
entered on that variant. Each phase joins all workers before serial update/reduction.
A small TSan P13 run passes; this does not certify the OpenMP methods.

## Rocky K89-D/E — 13/12/2026

Parallel dispatch accepts `hybrid`; P12 is not an alias. It reuses padded per-worker
K×D sums and counts, reads direct AoS u8 or f64 points, decodes other representations
into one D-coordinate row per worker, uses an OpenMP SIMD distance reduction, then
merges private sums by cluster. Full Lloyd update, lowest index for equal computed
distances, retain empty centers, maximum Euclidean shift, final nearest-label pass.
The SIMD order may affect borderline ties; default accumulation remains double.

Only `--format raw` takes `--backend memory|mmap|stream` with `--storage-dtype` and
`--layout`. Memory now uses direct reads rather than holding a second full mapping.
Stream uses pread and a thread-local tile of up to 1024 physical rows (AoSoA padded to
32), reading dimension slices for SoA. File identity is not the numeric fd. Failed
reads propagate non-finite values into validation rather than throwing across OpenMP.
No whole-payload f64 conversion of u8. Repeated passes, validation of floating-point
inputs, runtime scheduling and non-contiguous blocks can make streaming slower.
The resource guard is an estimate; the system service memory and swap limits are binding.
The stock `u8bin` header reader remains mmap; use validated raw conversion to vary backend.
