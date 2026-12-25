# Design contract — v1.2 recorded by TV2, pending TV1 cross-review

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

## Sequential & initializer contract v1.2 — 22/12/2026 (TV2 approved, pending TV1 cross-review)

- **Contract version:** `v1.2` (bổ sung quyết định cho `seq` và initializer trên nền `v1`/`v1.1`, không đổi `schema_version=1`).
- **Ngày chốt:** 22/12/2026 (ICT, UTC+7).
- **Người chốt (owner):** TV2 (chuẩn bị cho `H-02`, `H-05`).
- **Người duyệt chéo (reviewer):** TV1 — **PENDING** (xác nhận tương thích trước/cùng khi tích hợp `src/kmeans/core.cpp`).
- **Trạng thái triển khai:** Chưa sửa code thuật toán; `src/kmeans/core.cpp` nhánh `seq` và initializer chính thức vẫn trả `NOT_IMPLEMENTED` (exit `78`) cho tới khi triển khai `H-02`/`H-05`.

### Các quyết định thiết kế đã chọn

| Hạng mục | Quyết định `v1.2` | Quan hệ với `v1.1` |
|---|---|---|
| 1. Khoảng cách & tie-breaking | Bình phương khoảng cách Euclid (`Σ (x_j - c_j)²`, không `sqrt`) trong `double`; quét đủ `K` tâm; cập nhật khi `sum < minimum` (chỉ số cụm `c` nhỏ nhất thắng hòa). | Khớp `v1.1` (`iteration.hpp`). |
| 2. Cụm rỗng (`counts[c] == 0`) | Giữ nguyên tọa độ tâm cũ (`shift` của cụm đó bằng `0`). | Khớp `v1.1` (`lloyd.cpp`). |
| 3. Hội tụ & số vòng lặp | Độ dịch Euclid lớn nhất của các tâm `max_c sqrt(Σ (next_j - old_j)²) <= tol`; mặc định `max_iter = 100`, `tol = 1e-4`; hỗ trợ `--fixed-iterations yes|no` (khi `yes`, chạy đúng `max_iter` lần update và `converged` phản ánh `shift <= tol` ở vòng cuối). | Khớp `v1.1` (`lloyd.cpp`). |
| 4. Kiểu dữ liệu, kiểm tra lỗi & bộ nhớ | `double` (float64) cho tính toán/tâm/cộng dồn, `std::size_t` cho `counts` và `labels`; bố cục phẳng row-major; không cấp phát ma trận `N×K` (chỉ `centers` `K×D`, `sums` `K×D`, `counts` `K`, `labels` `N`). Kiểm tra `n, d, k > 0`, `k <= n`, chống tràn `size_t` khi nhân, quét `std::isfinite` cho dữ liệu/tâm/kết quả trung gian và `count_sum == n`; lỗi trả `ERROR`, exit `2`. Hỗ trợ đọc qua `input.storage` (read-only view cho `u8bin`/`raw`) khi khác null. | Khớp `v1.1`; bổ sung hỗ trợ `input.storage` cho `seq` theo `core.hpp`. |
| 5. Khởi tạo tâm & `seed` | Ưu tiên tuyệt đối `--initial-centers` khi khác rỗng (vẫn ghi `init` và `seed` khai báo vào JSON). Khi trống: `random` (`H-02`) lấy mẫu **không lặp** bằng `std::mt19937_64(seed)`; `kmeans++` (`H-05`) chọn tâm đầu đều và các tâm tiếp theo theo xác suất tỉ lệ `D(x)²` bằng `std::mt19937_64(seed)` (xử lý an toàn biên `Σ D(x)² == 0`). Ghi nhận giới hạn khác biệt tiềm ẩn của `std::uniform_*_distribution` giữa `libstdc++`/`libc++`. Khi đối chiếu `seq` vs OpenMP luôn truyền cùng `--initial-centers` hoặc dùng chung hàm initializer sau khi TV1 duyệt. | Mở rộng có kiểm soát (chờ TV1 review khi bỏ exit `78` cho trường hợp thiếu `--initial-centers`). |
| 6. Final assignment, `inertia` & `inertia_trace` | Mỗi vòng ghi `inertia_trace` là SSE giữa `labels` vừa gán và `centers` **đã cập nhật** (không reassign lại); sau khi thoát vòng lặp luôn chạy 1 lượt `final_assignment` với tâm cuối cùng để xuất `labels` và `inertia` (kể cả khi chạm `max_iter`). | Khớp `v1.1` (`lloyd.cpp`). |
| 7. Phạm vi `timing_ms` & cấu trúc `seq` | Giữ nguyên bao chứa của `v1.1`: `init_ms` gồm validate + cấp phát + init/copy tâm; `iteration_wall_ms` gồm vòng lặp + `inertia_trace`; `final_assignment_ms` đo riêng lượt cuối; `compute_ms` bọc toàn bộ từ đầu `run_kmeans` đến hết `final_assignment_ms` (không gồm I/O `load` và serialize JSON). Nhánh `seq` dùng **fused 1-pass** (gán nhãn + cộng dồn trong một lượt) làm baseline tuần tự mạnh, ghi vào `assignment_ms` và đặt `accumulation_ms = 0` (*không đo tách rời*, không phải miễn phí). Không cộng các scope con thành tổng. | Khớp quy ước fused và bao chứa của `v1.1`. |

### Lưu ý kỹ thuật & phối hợp triển khai

- **Chống nhiễu timing trên dữ liệu nhỏ:** Trên Windows (`std::chrono::steady_clock`, `-O3`), các trường thời gian có thể bằng `0` khi `N` rất nhỏ. Kiểm chứng chính thức yêu cầu `compute_ms > 0` và benchmark speedup phải thực hiện trên Linux với kích thước đủ lớn.
- **Một writer duy nhất:** Trước khi nối `seq` và initializer vào `src/kmeans/core.cpp`, TV2 và TV1 thống nhất người ghi file dùng chung này (ưu tiên đặt implementation `seq`/initializer trong file riêng, vd. `src/kmeans/sequential/`, để giảm xung đột merge).
- **Tránh lỗi `<sys/mman.h>` khi test trên Windows:** `src/kmeans/parallel/storage.cpp` hiện phụ thuộc POSIX mmap (ngoài phạm vi `H-02`); khi kiểm chứng `H-02` trên Windows có thể chạy test trên Linux/WSL2 hoặc dùng target/harness tách biệt nếu TV1 chưa vá đa nền tảng.
- **Quyết định chưa chấp nhận / bị loại:** Loại bỏ tính `sqrt` trong vòng lặp trong, loại bỏ `float32` cho tính toán/cộng dồn chính, loại bỏ gán lại cụm rỗng bằng farthest-point hoặc RNG, loại bỏ tiêu chí dừng `ΔSSE`, loại bỏ cấp phát `N×K` và loại bỏ cấu trúc `seq` 2-pass yếu hơn các bản fused.

### Cập nhật trạng thái audit & review — 24/12/2026 ICT (`antigravity-tv2-20261224-091029-ict`)

- **Bối cảnh mã nguồn:** Trên nhánh `feature/final-integration` (HEAD `c79b8c4`, chứa `61a3dc2` và `8b3d777`), nhánh `seq` và hai initializer `random`/`kmeans++` đã được triển khai (`include/group89/sequential.hpp`, `src/kmeans/sequential/sequential.cpp`), nối vào `src/kmeans/core.cpp` và `src/kmeans/parallel/lloyd.cpp`, và đăng ký CTest trong `CMakeLists.txt` (thay thế trạng thái `exit 78` lịch sử ngày 22/12 nêu trên).
- **Kết quả đối chiếu kỹ thuật (a)–(i):** Không phát hiện lỗi chặn correctness ở `seq`/`random`; tuân thủ đầy đủ mục 1–7 của `v1.2`. Các lưu ý nhỏ (không chặn):
  1. `include/group89/sequential.hpp` và `src/kmeans/sequential/sequential.cpp` thiếu newline cuối tệp (cần TV2/TV1 tự quyết định sửa).
  2. `src/kmeans/parallel/lloyd.cpp:21` chưa kiểm tra `(x.storage->contiguous_u8 && !x.storage->u8)` khi truyền `--initial-centers` ngoài (nhánh auto-init vẫn đi qua validation của `sequential.cpp`).
  3. Storage không liên tục (SoA/stream) được kiểm tra `std::isfinite` theo kiểu lazy khi đọc điểm thay vì quét trước ở bước validate trong cả `sequential.cpp` và `lloyd.cpp` (khi có tâm ngoài).
  4. Nếu khoảng cách tới một cụm tràn `+inf` trong khi cụm khác hữu hạn, `find_nearest_center` (`sequential.cpp:315-330`) và `iteration.hpp:22-35` cùng bỏ qua cụm `+inf` (đồng nhất hành vi, lưu ý rà soát ở `H-06`).
  5. `CMakeLists.txt:82-84`: target `sequential_test` chưa khai báo tường minh `-Wall -Wextra -Wpedantic` (đã biên dịch sạch 0 warning khi chạy `g++` độc lập với bộ cờ này).
- **Kiểm chứng thực tế ngày 24/12/2026:** Windows MinGW-W64 GCC `13.2.0` (`C:\Strawberry\c\bin` đầu `PATH`) biên dịch `-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic` exit `0` (0 warning), chạy `tests/correctness/test_sequential_kmeans.cpp` **14/14 PASS** (exit `0`). CTest/CLI trên Linux: **SKIP** ở phiên này (WSL2 chưa cài; `storage.cpp:6` dùng `<sys/mman.h>`).
- **Trạng thái ký duyệt `v1.2`:** TV2 đã chốt thiết kế (22/12/2026); AI cross-review kỹ thuật hoàn tất (24/12/2026, `AI-20261224-001`); **TV1/TV2 ký xác nhận cross-review cuối: PENDING**.

### Cập nhật review `v1.2 §5` (`kmeans++`, `H-05`) — 24/12/2026 ICT (`antigravity-tv2-20261224-091600-ict`)

- **Bối cảnh mã nguồn:** Trên nhánh `feature/final-integration` (HEAD `ebe8a25`, chứa `61a3dc2`, `8b3d777`, `c79b8c4`), `init_kmeans_pp_centers` (`include/group89/sequential.hpp:21-23`, `src/kmeans/sequential/sequential.cpp:206-307,357-368`) và nhánh `options.init == "kmeans++"` (`sequential.cpp:386-387`) đã được nối dùng chung vào `src/kmeans/core.cpp:8` và `src/kmeans/parallel/lloyd.cpp:32-33`.
- **Kết quả review §3 & §5 (`kmeans++`, mục (a)–(j)):** Không phát hiện lỗi chặn correctness. Tuân thủ: validation & chống tràn `size_t` (`N*D`, `K*D`), chọn tâm đầu đều bằng `std::mt19937_64(seed)` kèm thoát sớm `K == 1`, cập nhật tăng dần `min_dist_sq` dài `N` (không `N×K`, bộ nhớ phụ $O(N + K·D)$), roulette wheel tỉ lệ $D(x)^2$ với `!(min_dist_sq[i] > 0.0)` và chốt chặn `last_positive_idx`, nhánh suy biến `sum_dist_sq == 0` thoát sớm bằng `remaining` + partial Fisher–Yates, tách `std::invalid_argument` (đầu vào non-finite) vs `std::runtime_error` (tràn `d2`/`sum_dist_sq`), ưu tiên tuyệt đối `--initial-centers` > `"kmeans++"`, và hỗ trợ `input.storage` (`contiguous_u8` fast-path + non-contiguous qua `storage.value()` kèm lazy `isfinite`).
- **Lưu ý kỹ thuật & độ phủ còn thiếu:**
  1. Sai khác tiềm ẩn của `std::uniform_int_distribution` và `std::uniform_real_distribution` giữa `libstdc++`, `libc++` và MSVC STL đã được ghi chú rõ tại `sequential.cpp:202-205` — đối chiếu chéo máy/compiler phải truyền cố định `--initial-centers`.
  2. Nếu `d2` underflow về `0.0` (khoảng cách rất nhỏ), `cur_min == 0.0` khiến vòng chọn rơi an toàn vào nhánh suy biến đều thay vì tỉ lệ $D(x)^2$ (không crash/lặp chỉ số).
  3. Độ phủ `tests/correctness/test_sequential_kmeans.cpp` hiện có 4 test `pp_*` (14/14 PASS); còn thiếu test `u8` AoS/SoA/NaN qua `init_kmeans_pp_centers`, tràn `+inf` ném `std::runtime_error`, underflow/trọng số rất nhỏ, kiểm tra định hướng xác suất $D(x)^2$, `invalid_arguments` cho `init_kmeans_pp_centers`, replay hội tụ đa vòng; và **chưa có kết quả benchmark `E6` chính thức** (`random` vs `kmeans++`, `>=5` seed ghép cặp).
  4. Lỗi nhỏ không chặn giữ nguyên chờ quyết định: `sequential.hpp` và `sequential.cpp` thiếu EOF newline; `lloyd.cpp:21` thiếu kiểm tra `contiguous_u8 && !u8` khi có tâm ngoài; `CMakeLists.txt:82-84` (`sequential_test`) chưa gắn `-Wall -Wextra -Wpedantic`.
- **Kiểm chứng thực tế ngày 24/12/2026 (`AI-20261224-002`):** Windows MinGW-W64 GCC `13.2.0` (`C:\Strawberry\c\bin` đầu `PATH`) biên dịch `-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic` exit `0` (0 warning), chạy `tests/correctness/test_sequential_kmeans.cpp` **14/14 PASS** (exit `0`). Linux `cmake`/`ctest`/`check_final_cli.py`: **SKIP** (host Windows chưa cài WSL2). **Trạng thái ký duyệt `H-05`: REVIEW PENDING (TV1/TV2 chưa ký xác nhận cuối).**

### Xác nhận đóng `H-02`/`H-05` phía TV2 & bổ sung test biên — 24/12/2026 ICT (`antigravity-tv2-20261224-092200-ict`)

- TV2 đã duyệt đóng `H-02` và `H-05` (`AI-20261224-003`), đã thêm EOF newline (`\r\n`) cho `include/group89/sequential.hpp` và `src/kmeans/sequential/sequential.cpp` (không đổi logic thuật toán), và đã bổ sung 6 nhóm unit test biên `H-05` vào `tests/correctness/test_sequential_kmeans.cpp`: `pp_u8_storage_and_nan`, `pp_overflow_runtime_error`, `pp_underflow_and_tiny_weights`, `pp_d2_probability_bias`, `pp_invalid_arguments`, `pp_multicluster_convergence_replay`.
- Kiểm chứng lại trên Windows MinGW-W64 GCC `13.2.0` (`-std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic`): **PASS** (exit `0`, 0 warning), **20/20 PASS** (exit `0`).
- Còn chờ: **TV1 cross-review** (`H-06`, gồm lưu ý `lloyd.cpp:21`, hành vi `+inf` ở `find_nearest_center`/`iteration.hpp` và cờ `-Wall -Wextra -Wpedantic` cho `sequential_test` trong `CMakeLists.txt`), chạy lại CTest Linux cho bản test 20/20, và benchmark **`E6` chính thức** (`E-02`).
