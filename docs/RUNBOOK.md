# RUNBOOK — tái lập Phase A

**Phiên 07:** Với đầu ra của runner hiện tại, bắt đầu bằng `--verify-only`. Thiếu lượt đo khác với
xuất bảng bị gián đoạn. Không chạy lại khi `COMPLETED_VERIFIED`; dừng để kiểm tra thủ công nếu
`CORRUPTED_OR_INCONSISTENT`. Xem [trạng thái và lệnh phục hồi](FINAL_BENCHMARK.md).

> Historical checkpoint. Dùng [quy trình V2](FINAL_BENCHMARK.md) và [demo offline](DEMO_RUNBOOK.md) cho buổi 28/12/2026. Các trạng thái core bên dưới thuộc Phase A.

Mọi lệnh chạy từ root trừ khi ghi khác. [README](../README.md) có lệnh từng
bước. `scripts/check_phase_a.sh` kiểm tra cả exit thành công và exit lỗi dự kiến.
Dùng script này với các placeholder Phase A; sau khi cài core, dùng cổng
correctness và benchmark mô tả trong README.

## Môi trường đã đo

| Mục | Giá trị quan sát |
|---|---|
| OS và CPU | Omarchy 4.6.0, kernel 7.3.6-11-omarchy, x86_64; Intel Core i5-1345U |
| Tài nguyên | 10 core vật lý, 12 logic và 12 CPU trong affinity, RAM 16.383.447.040 bytes, GPU N/A |
| Công cụ | GCC 16.2.1, libgomp.so.1, CMake/CTest 4.5.1, Git 2.56.1, GNU Make 4.4.1 |
| Probe | CMake OpenMP 5.2, `_OPENMP=202111 threads=2` |
| Build | Release, C++17, `-O3 -DNDEBUG -std=c++17 -fopenmp` cho hai target; compile DB và libgomp SHA ở env |
| Python | 3.14.10, 25 package theo requirements, `pip check` exit 0 |
| PDF | TeX Live 2026, XeTeX 0.999998, Beamer 3.78, latexmk 4.90, Noto Sans/Serif |
| Audit | ~12 GB trống khởi đầu, ~4,5 GiB RAM khả dụng; governor đọc được là `powersave`. Phiên này kiểm tra infra |

`results/env.json` là snapshot cục bộ được tạo bởi script. Lượt đo thật
tạo `env.json` của riêng run, kèm compile commands, runtime hash và Git state.

## Snapshot trước commit

Từ workspace gốc, tạo snapshot ngoài repo bằng danh sách tệp tracked và
untracked được Git cho phép. `rsync` chỉ chép source, config, fixture và tài liệu
có thể stage. Tại snapshot, Git metadata vắng mặt nên env ghi SHA/dirty là null.
Base và dirty state thật nằm trong [HANDOFF](HANDOFF.md); không gán SHA cũ cho
các tệp chưa commit. Build, venv, dữ liệu sinh/tải và PDF được dựng lại.
Dùng chung OS, font và Internet của máy kiểm chứng. Snapshot cuối dùng TeX Live
đã cài local của workspace gốc qua PATH; `setup_texlive.sh` có kiểm tra cài mới riêng.
Mục này xác nhận tái lập source trước commit. Sau khi TV1 review và commit, cả hai
vẫn phải chạy từ clone thực ở SHA được chốt.

```bash
original=$PWD
snapshot=$(mktemp -d /tmp/group89-phase-a.XXXXXX)
git ls-files --cached --others --exclude-standard -z |
  rsync -a --from0 --files-from=- ./ "$snapshot/"
cd "$snapshot"
export PATH="$original/.texlive/texmf/bin/x86_64-linux:$PATH"
bash scripts/setup.sh --venv
bash scripts/check_phase_a.sh
```

Nếu dùng XeLaTeX hệ thống sẵn có, bỏ dòng PATH. Snapshot đủ TeX từ đầu có thể
chạy `bash scripts/setup_texlive.sh` trong snapshot rồi bật PATH theo kết quả.
Cổng Phase A cần thêm rsync, ripgrep và các lệnh pdfinfo/pdftotext của Poppler.
Mạng cần cho pip, UCI và CTAN nếu cài TeX. Script dùng Noto Sans và Noto Serif
đã có trên máy. Runtime TeX từ mirror cập nhật theo thời điểm cài, không pin vào Git.

## Biên bản nghiệm thu

PASS nghĩa là exit đúng kỳ vọng của lệnh. Cụ thể exit 78/2 ở các bài kiểm
tra pending là hành vi infra mong đợi; theo mục tiêu thuật toán, các phần
đó đang **SKIP/BLOCKED**. Lệnh chính xác ở [check_phase_a.sh](../scripts/check_phase_a.sh).

| Bước | Lệnh hoặc kiểm tra | Chứng cứ / trạng thái |
|---|---|---|
| R0 audit | `git status --short --branch`, `git rev-parse HEAD`, `git ls-remote --symref origin HEAD`, `python scripts/capture_env.py --output results/env.json --host-alias phase-a` | PASS / 0. Cùng base local/remote, snapshot có env và flag Git null |
| R1 dependency | `bash scripts/setup_texlive.sh`, `bash scripts/setup.sh --venv`, `bash scripts/setup.sh --check` | PASS / 0. Compiler, Python import/pip check, TeX tools, packages và Noto |
| R2 build | `cmake --preset release -DPython3_EXECUTABLE="$PWD/.venv/bin/python"`, `cmake --build --preset release --parallel` | PASS / 0. `build/{dot_product,kmeans,openmp_probe,input_probe}` |
| R3 test | `ctest --preset release`, `python -m pytest -q tests/infra` | PASS / 0. 2/2 CTest và 13/13 pytest. Correctness core SKIP |
| R4 data | `generate_data.py` cho smoke/standard/sweeps, `download_datasets.py` hai lần, `verify_data.py` trên tất cả manifest | PASS / 0. 22 manifest, xác minh dtype/shape/finite/hash. [Snapshot dữ liệu](../data/manifests/phase-a.json). XLarge SKIP theo nhu cầu |
| R5 executable | Hai lệnh chạy fixture trong README | PASS / 78. Stdout `NOT_IMPLEMENTED`. Test input lỗi trong CTest xác nhận exit 2 |
| R6 runner | Dry-run hai config và smoke riêng với run ID `core-pending` | PASS / 0 dry-run, 39 A1 và 63 A2 cấu hình; chạy smoke PASS / 78, trùng ID PASS / 2. Benchmark chính thức SKIP |
| R7 summary/plot | `summarize.py`, `plot_results.py` trên từng smoke ID, và test thống kê in-memory | PASS / 2 khi từ chối dữ liệu 78; không có summary/figure. Luồng dùng số liệu thật SKIP |
| R8 LaTeX update | `update_latex.py --algorithm … --run-id core-pending` và `--pending` | PASS / 2 khi từ chối pin, PASS / 0 khi render trạng thái chờ. Pin kết quả thật SKIP |
| R9 PDF | `make -C latex check`, `pdfinfo`, `pdftotext` rồi kiểm tra chuỗi trạng thái | PASS / 0. Beamer 13 trang 453.54×255.12 pt; report A4 2 trang. Cụm “Chưa có số liệu thực nghiệm” xuất hiện hai lần trong mỗi PDF |

Log workspace ở `build/phase-a.log`; log snapshot tải mới ở `build/phase-a-clean-first.log`.
Log chạy lại snapshot sau khi thêm retry ở `build/phase-a-clean.log`, đối chiếu
hash ở `build/phase-a-manifest-compare.log`, cài TeX mới ở `build/phase-a-tex-fresh.log`.
Chẩn đoán từng lần chạy ở `build/phase-a.*/` và PDF
trong `latex/build/`. Các tùy chọn smoke ghi local, giữ stdout/stderr và raw
exit 78, không đi vào kho kết quả chính thức.

## Xử lý lỗi và máy khác

- Thiếu C++/OpenMP hoặc CMake báo lỗi trong configure, xem compiler đang chọn
  và test CTest. GCC đã chạy trên Omarchy, Clang/WSL2/Rocky **SKIP** ở phiên này.
  Khi đổi compiler, dùng build directory mới.
- Python dùng phiên bản 3.14 có wheel cho kiến trúc/OS. Nếu pip không tìm phiên bản,
  kiểm tra `python3 --version` và `python3 -m venv --help`. Nếu dùng interpreter riêng,
  chạy `PYTHON=/path/to/python3.14 bash scripts/setup.sh --venv`, activate,
  rồi chạy các bước còn lại với interpreter đó.
- Thiếu TeX, bật PATH đã in bởi `setup_texlive.sh` và chạy `setup.sh --check`.
  Nếu mirror lỗi, chọn CTAN mirror hợp lệ qua `GROUP89_TEX_MIRROR` và thử lại.
  Nếu font không khớp, xem `fc-match 'Noto Sans'` và `fc-match 'Noto Serif'`.
- Thiếu/corrupt dataset, chạy generator/downloader cho ID cần thiết. Chuyển bản
  hỏng đi trước để bảo toàn raw cũ, rồi xác minh hash bằng `verify_data.py`.
- Run thiếu lượt, core exit 78, timeout hoặc thread mismatch, đọc `runs.jsonl`
  và `logs/`. Sau khi xử lý, chạy với ID mới. Cổng publication còn yêu cầu notes
  REVIEWED và provenance Git sạch.
- Trước khi đo chính thức, dùng `git status --short` ở bản clone sạch, build Release
  mới, gắn SHA/run ID trong notes và dùng `--results-root` bên ngoài checkout.
  Rà output có thể chia sẻ, tài khoản Git riêng, privacy của log và roster offline.

Gói hệ thống dưới đây là lệnh **đề xuất, chưa chạy**. Chỉ dùng cho prerequisite
thực sự thiếu sau khi TV1 hoặc quản trị viên duyệt. XeLaTeX cài bằng script local
ở cả ba dòng máy; trên Rocky/Ubuntu cũ có thể cần Python 3.14 riêng và CMake ≥3.23.

```bash
# Omarchy/Arch
sudo pacman -S --needed gcc cmake make git python curl perl xz gnupg fontconfig noto-fonts rsync ripgrep poppler
# Ubuntu 26.04 / WSL2
sudo apt install g++ cmake make git python3.14 python3.14-venv curl perl xz-utils gnupg fontconfig fonts-noto-core rsync ripgrep poppler-utils
# Rocky Linux (Python 3.14 cung cấp riêng)
sudo dnf install gcc-c++ cmake make git curl perl xz gnupg2 fontconfig google-noto-sans-fonts google-noto-serif-fonts rsync ripgrep poppler-utils
```

## Khôi phục khi nguồn Covertype ngắt

Một lần chạy từ snapshot đã tải xong TeX/venv và qua build/test, sau đó UCI
ngắt CSV Covertype giữa chừng với `http.client.IncompleteRead`. Lần đó
`download_datasets.py` exit 1 và snapshot dừng ở R4. Snapshot độc lập khác
tải đủ và khớp SHA-256 của cả 22 manifest với workspace gốc.
Downloader cuối tự thử lại tối đa ba lần khi đọc nguồn bị ngắt hoặc lỗi HTTP/OSError,
ghi tệp vào thư mục tạm, xác minh trước khi công bố và trả lỗi rõ khi hết lượt.
Test retry dùng byte fixture nội bộ và không tạo file thực nghiệm.
Lượt tải mới bổ sung ở snapshot đầu bị ngắt với exit 143 khi đang đọc Covertype.
Kết quả nghiệm thu dựa trên snapshot độc lập đã tải đủ, đối chiếu 22/22 hash và
chạy lại toàn bộ QA với downloader đã sửa. Hai log lần ngắt lưu cục bộ ở
`build/phase-a-first-download-error.log` và `build/phase-a-extra-download.log`.

## Kiểm tra lại slide HUST ngày 07/12/2026

- `make -C latex check` PASS / exit 0 với TeX Live cài local. Slide HUST xanh
  có 16 trang, 453.54×255.12 pt. Report A4 có 2 trang.
- Sao thư mục `latex/` sang thư mục tạm với rsync, bỏ `build/`, `generated/`
  và `private/`. `make -C <snapshot> check` PASS / exit 0.
- `pdfinfo`, `pdftotext` và đối chiếu tiêu đề/mốc ngày/A1/A2 đều PASS.
  Bản sao sạch hiển thị hai chỗ “Chưa có số liệu thực nghiệm” trong từng PDF.
- `sha256sum -c --quiet latex/build/hust-theme-vendor.sha256` PASS / exit 0
  đối với style và toàn bộ PNG đã có trước phiên. Kiểm tra hash dùng danh sách
  lưu local lúc bắt đầu. Log build local tại `latex/build/hust-check.log`
  và `latex/build/hust-clean-check.log`.
- SKIP cập nhật từ lượt đo thật trong phiên chỉnh khung slide. R11 tiếp tục
  chờ số liệu và reviewer. [R01–R12](REQUIREMENTS.md)

## Kiểm tra bản PDF có danh sách thành viên ngày 07/12/2026

- TV1 cung cấp roster của hai thành viên cho tệp offline
  `latex/private/roster.local.tex`.
- `make -C latex private` PASS / exit 0. Kiểm tra văn bản trang bìa
  bằng `pdftotext` xác nhận cả slide và report riêng có đủ hai bản ghi.
- `make -C latex check` PASS / exit 0 sau khi tạo roster local.
  Kiểm tra PDF công khai bằng `pdftotext` và `pdfinfo`, cùng danh sách
  input `.fls`, xác nhận chỉ bản riêng đọc roster.
- `git check-ignore -v latex/private/roster.local.tex latex/private/build/slides.pdf latex/private/build/report.pdf`
  xác nhận cả roster và PDF riêng được bỏ qua. Số liệu thực nghiệm SKIP trong phiên này.

## Parallel engineering stage — 12/12/2026

Session `codex-lead-20261212-095333-ict`, branch `feature/parallel-kmeans`,
base `0a26571`; existing HUST/roster edits preserved. Scope amended by explicit
user instruction; all new kernels are AI implementation with student review pending.
Detailed contract and timer limitations: [DESIGN](DESIGN.md).

| Command / check | Actual outcome |
|---|---|
| `cmake -S . -B build-final -DCMAKE_BUILD_TYPE=Release -DPython3_EXECUTABLE="$PWD/.venv/bin/python"`; `cmake --build build-final --parallel 2`; `ctest --test-dir build-final --output-on-failure` | PASS / 0, 3/3 CTest; 702 oracle comparisons (including Iris), 30 raw storage combinations, fixed-iteration tests for all 13 variants |
| `.venv/bin/python -m pytest -q tests/infra` | PASS / 0; latest count 37, including bounded-response, retry/resume, rejected-response rollback, legacy tail continuity and lossless readback |
| Debug `build-asan` with `-fsanitize=address,undefined -fno-omit-frame-pointer`, CTest | PASS / 0, 3/3; logs `build/asan-final-gate.log` |
| Release `build-avx2` with `-mavx2 -mfma`, CTest | PASS on this AVX2 host; default Release remains portable. AVX-512 SKIP: CPU lacks ISA |
| `OMP_DYNAMIC=FALSE OMP_SCHEDULE=dynamic,3 OMP_PROC_BIND=close OMP_PLACES=cores taskset -c 0-7 .venv/bin/python tests/correctness/check_parallel.py build-final/kmeans` | PASS / 0; same command with `guided,2` and `spread` PASS / 0; these are correctness checks, not schedule performance evidence |
| GCC `-fopt-info-vec-optimized` on `simd.cpp` | PASS / 0, reports 16-byte vectorization in portable build; report local `build/simd-vectorization.txt` |
| TSan build and std_thread CLI pilot | **FAIL / 66 diagnostic**: warning around OpenMP reduction/stack reuse; independent `tests/infra/openmp_tsan_probe.cpp` also reports warning / 66. Full race validation **unverified**, no broad suppression or race-free claim |
| `perf stat -e cycles,instructions,cache-misses -- true` | SKIP / 127: perf not installed; no sudo/install performed |
| Resource observation | i5-1345U, 10 physical/12 logical, AVX2, L3 12MiB. Started ~6.2GiB available RAM/7.5GiB disk; later observation ~4.59GB available and ~723MB swap used. Shared host, not controlled official environment. Global Python lacked psutil (exit 1); corrected to `.venv/bin/python` (0). |
| Synthetic pilot C via `prepare_parallel_screening.py`, runner with CPU mask 0–7, static/close/cores | PASS / 0, 78 configurations / 156 OK trials, one warmup + one measured trial; N=10K/100K/1M,D=32,K=8,P=1/4, max_iter=3. Final SSE agrees per dataset (rel_tol=1e-10). Binary predates final cache reuse/fixed-mode/capability extensions; no current-version speed claim |
| `summarize.py --algorithm kmeans --run-id pilot-p01-p14-20261212-c --results-root build/parallel-pilots` | PASS rejection / 2: repetitions<5. Raw A/B remain interrupted exploratory runs; C also screening only because background download and one measured trial |
| `git diff --check` | PASS / 0 at stage checks; no changes to `src/dot_product/`; no commit/push/merge/identity/sudo |

Raw pilots, logs, source/representation files and sanitized hardware snapshots stay
local. Review slices: `build/parallel-review/` (13 kernel slices plus common integration).
They are coupled review slices: common registration references every implemented
kernel, so the full set is required to build. They exclude prior LaTeX changes.
No independent, buildable commit series is claimed; humans review/stage dependencies.

Remaining: P12 evidence-based hybrid; controlled ablations; parallel-merge isolation;
streaming/out-of-core; full storage timing; peak RSS/throughput instrumentation;
SIFT large-scale tournament; >=5 valid repetitions; official sequential integration;
clean-clone reproduction and student review. No new figures/observations or numeric
results were inserted into official LaTeX.

### Race diagnostic refinement

After moving P13 trace/final assignment to explicit std::thread, the same TSan
command on 10K,D32,K8,P4,max_iter3 exits **0**, empty stderr
(`build/tsan-thread-final.*`). The earlier /66 warning came from the shared OpenMP
trace/final helper. OpenMP race gate remains unverified; no blanket race-free claim.
Final sanitizer/AVX2 delivery logs are `build/asan-delivery.log` and
`build/avx2-delivery.log`. Download uses a four-request 1MiB sliding window now;
all requests stay within the required source prefix, no sparse/unchecked payload is published.

- P13-only full TSan test matrix: `.venv/bin/python tests/correctness/check_parallel.py
  build-tsan/kmeans std_thread` PASS / 0: 54 oracle comparisons, 30 raw storage
  combinations, fixed mode and invalid inputs. Log `build/tsan-std-thread-matrix.log`.

### SIFT completion and prefix pilots

- `python3 scripts/download_sift.py` PASS /0 after bounded resume; final size
  1280000008, header [10000000,128], SHA-256 `3f92342f582ebe3aa50751be105791e11894c4caac5b9d3321999457c56b054d`.
  `python3 scripts/download_sift.py --workers 1` idempotent recheck PASS /0.
- `.venv/bin/python scripts/prepare_sift_screening.py` PASS /0, five logical views
  share one file. `verify_data.py` on the five manifests PASS /0.
- `benchmark.py --build-dir build-final --config build/sift-screening/config.json
  --run-id pilot-sift100k-20261212-a --results-root build/parallel-pilots` with
  static/close/cores, CPU mask 0–7: PASS /0, 26 configs/52 OK trials, all 13 methods,
  P1/4, one update; SSE agrees (rel_tol=1e-10), no official ranking.
- `convert_storage.py --source data/kmeans/public/sift-10m/points.u8bin --output
  data/kmeans/generated/sift100k-u16-aosoa.raw --n 100000 --dtype u16 --layout aosoa`
  PASS /0, 25,600,000 bytes, readback/hash. Local K8,P4,max_iter1 with raw u16/AoSoA
  via mmap and memory both PASS /0, SSE agrees with uint8 SIFT-100K pilot.
- `pilot_large_sift.py` first large raw records retained; original RSS fields superseded:
  shell exec can preserve child rusage counters. Helper now forks a fresh worker and
  asserts empty child counters before launching exactly one C++ child. Only `*-pilot-b.json`
  RSS values may be used as pilot evidence. This is Linux ru_maxrss, not a sampled peak.
- Background checksum/conversion work overlapped the first large pilot; all large runs
  remain one-trial screening, uncontrolled cache/load, not official benchmark data.
- Latest infra tests: 38 PASS, including an explicit gate that rejects any pilot study
  from official summaries even when repetitions>=5.

- Corrected large pilots PASS /0: SIFT10M/local compute 19600.660ms,
  RSS 1364525056 bytes; SIFT5M/blocked compute 9400.717ms,
  RSS 684711936 bytes. One update + final assignment, P4,D128,K8;
  separate fresh-fork workers, no cold-cache or full-convergence claim. Different
  workloads/methods, not a ranking. Commands/helper/raw IDs in latest HANDOFF.

## K89-ROCKY — tái lập trên máy chủ, 13/12/2026

Từ repository HUST, dưới tài khoản chủ project. Dùng snapshot migration + patch
Rocky; `0a26571` đơn lẻ không có các file untracked. Giữ bản gốc, không chạy
bootstrap lại. Không cần môi trường Python của Hermes. Không đụng đến project khác.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --no-cache-dir --only-binary=:all: -r requirements.txt
.venv/bin/python -m pip check
mkdir -p build-rocky/{logs,tmp,checkpoints}
cmake -S . -B build-final -DCMAKE_BUILD_TYPE=Release
cmake --build build-final --parallel 4
ctest --test-dir build-final --output-on-failure
PYTHONPATH=scripts .venv/bin/python -m pytest -q tests/infra
bash scripts/rocky_build.sh
bash scripts/rocky_build.sh portable
```

Ma trận dùng `-O3 -DNDEBUG -ffp-contract=off`, không fast-math. `final` là mặc
định của GCC Rocky (x86-64-v3); `portable` dùng `-march=x86-64 -mtune=generic`.
`scalar`: tắt tree/SLP vectorization và pragma SIMD. `avx2`: -mavx2 -mf16c,
ưu tiên 256 bit. `avx512`: F/BW/VL, F16C, ưu tiên 512 bit. `native` dùng
-march=native -mtune=native; `no-simd` chỉ bỏ pragma SIMD trên nền native.
Đọc `compile_commands.json` và file gate từng build. Chỉ chạy các bản có ISA
được host hỗ trợ. Cấu hình portable không chứng minh binary liên kết động chạy
trên hệ điều hành khác. Không tạo lại build khi đang resume.

### Runner tách Gateway

Lệnh dưới đây tái lập cách chạy bằng service tạm thời. Chạy từ thư mục HUST,
qua tài khoản quản trị đã được phép. Không chạy trực tiếp runner trong Gateway.
Chỉ dùng tên unit và mã run an toàn. Dùng ID mới cho phép đo mới; ID cũ chỉ để
resume với manifest giống hệt. Tạo thư mục log trước như trên.

```bash
root="$(git rev-parse --show-toplevel)"
cd "$root"
sudo -n systemd-run --unit=k89-replay-a --uid=minhon --gid=minhon \
  --working-directory="$root" -p Type=exec -p MemoryMax=20G -p MemorySwapMax=0 \
  -p RuntimeMaxSec=10800 -p TimeoutStopSec=15 -p TasksMax=128 \
  -p NoNewPrivileges=yes -p PrivateNetwork=yes -p PrivateTmp=yes \
  -p ProtectSystem=strict -p ProtectHome=read-only -p ReadWritePaths="$root" \
  -p RestrictSUIDSGID=yes -p UMask=0027 --setenv=TMPDIR="$root/build-rocky/tmp" \
  --setenv=OPENBLAS_NUM_THREADS=1 --setenv=OMP_DYNAMIC=FALSE \
  --setenv=PYTHONDONTWRITEBYTECODE=1 \
  /bin/bash -ec 'exec .venv/bin/python scripts/rocky_tournament.py rocky89-a >>build-rocky/logs/replay-a.out 2>>build-rocky/logs/replay-a.err'
systemctl show k89-replay-a -p MainPID -p User -p ControlGroup -p MemoryMax -p MemorySwapMax
```

Với lượt bổ sung dùng unit khác, `scripts/rocky_extra.py rocky89-b` và log riêng sau
khi A kết thúc. Đọc `progress.json` và `job-*.json` từng thư mục. Khi cần hủy,
chủ máy đối chiếu unit/cgroup và dùng `sudo systemctl stop k89-replay-a.service`
(chỉ unit benchmark tương ứng). Không dừng Gateway. Timeout mỗi sample 120 giây.
Để resume, chạy lại cùng script và run ID trong một unit mới. Không ghi đè số liệu.

```bash
export MPLCONFIGDIR="$PWD/build-rocky/mpl"
.venv/bin/python scripts/rocky_report.py rocky89-a --charts
.venv/bin/python scripts/rocky_report.py rocky89-b
```

Raw, manifest, telemetry, các file centers đầu vào và CSV/PNG nằm trong
`build-rocky/rocky89-{a,b}/`; sao lưu trước khi dọn build. `verified` chỉ được
tạo từ run đầy đủ; `partial` là snapshot giữa chừng. Đồ thị không tự đi vào LaTeX.
Dữ liệu pilot cũ trên laptop không được suy diễn hoặc điền lại. CLI `--format raw`
yêu cầu `--centers-format f64le` hoặc CSV tương ứng. So sánh với TV2 vẫn PENDING.
