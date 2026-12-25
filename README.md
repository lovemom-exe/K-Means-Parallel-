# Parallel Computing — Group 89

Môn Lập trình tính toán song song · Nhóm 89 · Chủ đề 06 · Chốt chức năng 24/12/2026 · Benchmark 25/12/2026 · Thuyết trình 28/12/2026.

- **A1** Tích vô hướng hai vector, target `dot_product`.
- **A2** K-means tuần tự và OpenMP, target `kmeans`.
- Phần Parallel K-means: Codex hỗ trợ giai đoạn laptop, Hermes hỗ trợ giai đoạn Rocky. Sinh viên cần review và chịu trách nhiệm. Roster lưu offline.

**Kết quả đã xác minh (24/12):** V2 có 361 cấu hình, 1.805 lượt đo sau warmup. SIFT10M đến hội tụ: `seq` 2.524,956 s; P12 Hybrid 8T 311,191 s (8,114×), 16T 492,774 s (5,124×). Đây là median compute trên `c79b8c44edd5593980250596396078ed1e92e6c8`, không phải phép đo trên commit review. Xem [bảng, điều kiện, giới hạn và cách tái lập](docs/FINAL_BENCHMARK.md) và [5 demo offline](docs/DEMO_RUNBOOK.md).

TV1 phụ trách parallel, tích hợp và benchmark; TV2 phụ trách Dot Product, Sequential, initializer, slide và báo cáo LaTeX (chưa nghiệm thu slide/report). Hermes hỗ trợ kết nối API theo AI-20261223-004 và thực hiện tooling, kiểm thử, tài liệu phiên 06. Xem [đóng góp](CONTRIBUTIONS.md) và [nhật ký AI](AI_USAGE.md).

## Chạy trên Linux/Rocky

`src/`, `include/`: thuật toán và CLI; `tests/`: correctness và hạ tầng; `configs/`, `scripts/`: dữ liệu và phép đo; `docs/`: bằng chứng; `latex/`: tài liệu TV2. Cần Git, Python 3.12 với venv, CMake ≥3.23, GCC C++17/OpenMP, GNU time. Windows: dùng Linux trong WSL2 (SKIP trong 06); runner cần `/proc`, `fcntl` và CPU affinity, không hỗ trợ đo native Windows.

```bash
git clone https://github.com/lovemom-exe/K-Means-Parallel-.git
cd K-Means-Parallel-
```

Mặc định hướng dẫn này dùng `main` **sau khi merge**. Khi PR #3 còn mở, `main` chưa có bản tích hợp: chạy `git switch feature/final-integration` trong clone mới trước khi build để review. Sau khi merge không cần nhánh feature nữa.

Muốn đối chiếu đúng mã nguồn benchmark V2, dùng **clone riêng**, chạy `git switch --detach c79b8c44edd5593980250596396078ed1e92e6c8` trước khi build. SHA này không có các công cụ phục hồi và kế hoạch mở rộng mới. Xem [phân biệt bản đo và bản review](docs/FINAL_BENCHMARK.md).

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m pip check
cmake -S . -B build-release -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE='-O3 -DNDEBUG -ffp-contract=off' -DPython3_EXECUTABLE="$VIRTUAL_ENV/bin/python3"
cmake --build build-release --parallel 4
python3 scripts/fetch_all_data.py --small
python3 scripts/verify_data.py data/dot_product/samples/dp-known/manifest.json data/kmeans/samples/km-known/manifest.json
ctest --test-dir build-release --output-on-failure
python3 tests/correctness/check_final_cli.py build-release
python3 -m pytest -q -rs tests/infra
```

Rocky: clone SSH và venv đã có (`pip check` OK; tạo venv và cài mới SKIP), 7/7 CTest gồm `final_cli_integration`, CLI `27 passed, 0 blocked`. Exit 78 là lỗi. Không cần SIFT để chạy test.

```bash
build-release/dot_product --left data/dot_product/samples/dp-known/left.csv --right data/dot_product/samples/dp-known/right.csv --format csv --n 3 --variant seq --threads 1
build-release/kmeans --input data/kmeans/samples/km-known/points.csv --format csv --n 4 --d 2 --k 2 --seed 89 --max-iter 100 --tol 0.0001 --emit-solution yes --variant seq --threads 1 --init random
python3 scripts/final_matrix.py --study XFull10Mseq
```

A1: `result=32` (`seq`, `critical`, `atomic`, `reduction`). A2: `inertia=4`, `seq` 1T hoặc `assignment`, `atomic`, `critical`, `lock`, `local`, `array_reduction`, `blocked`, `fused_reduction`, `persistent`, `cache_aware`, `simd`, `hybrid`, `std_thread`, `tasks`. Khởi tạo `random` hoặc `kmeans++`; `--initial-centers` ưu tiên. Plan-only: `1 configs; 6 invocations`.

E0–E6 và Phase 2: `--plan-json` chỉ in kế hoạch; `--out` và `--approve` mới đo chính thức. `--resume` chỉ nối lượt thiếu sau đối chiếu, sao lưu và cách ly dòng cuối ghi dở. [Quy trình đầy đủ](docs/FINAL_BENCHMARK.md) tách A1/A2, thống kê và CSV đối chiếu. Hình V2 đã lưu trong `figures/`. `make -C latex slides` và `make -C latex report` do TV2 kiểm tra (SKIP trong 06); không tự đưa kết quả chưa duyệt vào LaTeX.

## Historical checkpoints · nội dung bên dưới đã được thay thế

Các trạng thái pending, số test cũ và nhận xét thiếu baseline bên dưới chỉ đúng tại mốc ghi nhận. Không dùng runner Phase A cho V2.

P12 là ứng viên từ [kết quả A/B](docs/ROCKY_RESULTS.md) và [Phase K](docs/PERFORMANCE_ANALYSIS.md). Đây là bằng chứng lịch sử, không thay cho lần đo mới. Xem [R01–R12](docs/REQUIREMENTS.md). Chưa xác nhận TSan.

## Bắt đầu cho TV2: tải cùng dữ liệu và chạy đối chứng

Hướng dẫn này dùng cây nguồn có `scripts/fetch_all_data.py`. Chỉ clone GitHub sau khi nhánh có file đó; nếu chưa phát hành, giải nén gói bàn giao đã được TV1 kiểm tra rồi vào thư mục gốc. Trên Linux/WSL2, cần Python 3.12 có venv, CMake ≥3.23, GCC C++17 và OpenMP.

```bash
git clone https://github.com/lovemom-exe/K-Means-Parallel-.git
cd K-Means-Parallel-
# Chỉ trong thời gian review trước merge: git switch feature/final-integration
test -f scripts/fetch_all_data.py || { echo 'Chưa có bản chia sẻ trên nhánh này'; exit 1; }
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cmake -S . -B build-replay -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE='-O3 -DNDEBUG -ffp-contract=off' -DPython3_EXECUTABLE="$PWD/.venv/bin/python"
cmake --build build-replay --parallel 4
ctest --test-dir build-replay --output-on-failure
python tests/correctness/check_final_cli.py build-replay
python -m pytest -q -rs tests/infra
python scripts/fetch_all_data.py --small
```

Trên Rocky: CTest 6/6, CLI `27 passed, 0 blocked`. Không cần tải SIFT để kiểm thử. Các lệnh phục hồi toàn bộ sau đây là tùy chọn, **SKIP** trong phiên review; chỉ dùng khi đủ dung lượng và được duyệt:

```bash
python scripts/fetch_all_data.py --all
sha256sum -c data/datasets-v1/PAYLOAD.sha256
python scripts/export_evidence.py
```

`--small` không cần mạng. `--all` ưu tiên Release `datasets-v1`; nếu chưa có thì tái tạo synthetic theo cấu hình và dùng nguồn chính thức. Không tải lại file đã đúng SHA. Chạy lại cùng lệnh sau khi mạng gián đoạn. Xem [DATASETS.md](DATASETS.md) để chọn nguồn, kiểm tra từng ZIP, đọc định dạng và tạo thêm layout. Chưa có Release nếu trang tag GitHub chưa được công bố.

### Chạy trên cùng byte, cùng tâm

```bash
.venv/bin/python scripts/replay_case.py rocky89-a/21
.venv/bin/python scripts/replay_case.py rocky89-a/21 --seq
.venv/bin/python scripts/replay_case.py phase-k/ten/0 --seq --print-only
build-replay/dot_product --variant seq --threads 1 --format f64le --n 10000 \
  --left data/dot_product/generated/dp-small/left.f64le \
  --right data/dot_product/generated/dp-small/right.f64le
```

`rocky89-a/21` dùng `km-small` (10.000 × 32), K=8, seed CLI 89, `tol=0`, đúng 2 cập nhật. `/213` cùng nhóm là chạy tới hội tụ với giới hạn 300. `phase-k/ten/0` dùng SIFT10M, K8, 600 vòng tối đa và `tol=0.0001`; `--print-only` không chạy thuật toán. Xem `results/kmeans/verified/cases.json` trước khi gọi. Chọn `--seq` chỉ thay variant và số luồng; byte dữ liệu, file tâm, số vòng và tol không thay đổi. Script chỉ tái hiện **đầu vào**, không tái hiện điều kiện đo, compiler hay affinity. Không dùng nó thay runner chính thức trên server.

Đối chứng chính dùng `seq` một luồng, không thay bằng P12 một luồng. So sánh cùng checksum, tâm, tham số dừng, host và phạm vi timer. Ví dụ `phase-k/ten/0` cần SIFT10M, không có trong `--small`.

`results/kmeans/verified/` chứa dữ liệu đối chiếu đã loại định danh máy: từng lượt JSONL, tâm f64le, CSV, hình và thông tin snapshot. `scripts/export_evidence.py` mặc định chỉ kiểm tra; không dùng `--export` trên laptop. Lệnh `bash scripts/build_public_docs.sh` tạo PDF nháp với XeLaTeX, Beamer, Liberation và Poppler. Tài liệu phía dưới có cả ghi chú lịch sử từ laptop và máy Rocky; ưu tiên hướng dẫn đầu trang này.

## 1. Môi trường

Linux hoặc WSL2, GCC có OpenMP, CMake ≥3.23, GNU Make, Git, Python 3.12.16 (Rocky) hoặc 3.14 (laptop) có
`venv` và TeX Live có XeLaTeX/latexmk/Beamer. Dùng Noto Sans và Noto Serif
cho tiếng Việt. Bộ package Python và dependency bắc cầu được pin trong
[requirements.txt](requirements.txt). Phiên đã kiểm tra Omarchy 4.6.0 x86_64,
GCC 16.2.1/OpenMP 5.2 (qua CMake và probe), CMake/CTest 4.5.1, Python 3.14.10,
TeX Live 2026, XeTeX 0.999998, Beamer 3.78, latexmk 4.90.
Chi tiết phiên bản và giấy phép ở [THIRD_PARTY.md](THIRD_PARTY.md).

Lệnh dưới đây lấy nhánh mặc định để tra cứu. Trước khi PR được merge, dùng hướng dẫn đầu trang để kiểm thử đúng nhánh tích hợp. Bằng chứng Phase A ban đầu được chạy từ snapshot source cô lập.

```bash
git clone https://github.com/lovemom-exe/K-Means-Parallel-.git
cd K-Means-Parallel-
git status --short
```

Nếu chưa có TeX Live, cài trong project bằng script sau và thêm đường dẫn mà
script in ra vào PATH. Với máy x86_64 đã kiểm chứng, dùng:

```bash
bash scripts/setup_texlive.sh
export PATH="$PWD/.texlive/texmf/bin/x86_64-linux:$PATH"
```

Cài venv, build và kiểm tra từ root. `--check` chỉ kiểm tra, còn CTest tạo nhóm
OpenMP thật với hai luồng.

```bash
bash scripts/setup.sh --venv
source .venv/bin/activate
bash scripts/setup.sh --check
cmake --preset release -DPython3_EXECUTABLE="$PWD/.venv/bin/python"
cmake --build --preset release --parallel
ctest --preset release
python -m pytest -q tests/infra
python scripts/capture_env.py --output results/env.json --host-alias phase-a
```

CMake biên dịch Release với `-O3 -DNDEBUG -std=c++17 -fopenmp` trên hai target,
build thực tế ghi cờ theo từng translation unit trong `build/compile_commands.json`.
Nếu máy thiếu prerequisite hệ thống, xem lệnh gợi ý và giới hạn hỗ trợ trong
[RUNBOOK.md](docs/RUNBOOK.md).

## 2. Dữ liệu tái lập

```bash
python scripts/generate_data.py --config configs/smoke.json
python scripts/generate_data.py --config configs/datasets.json --group standard
python scripts/generate_data.py --config configs/datasets.json --group sweeps
python scripts/download_datasets.py
python scripts/verify_data.py data/{dot_product,kmeans}/{samples,generated}/*/manifest.json \
  data/kmeans/public/*/manifest.json
```

- Fixture CSV headerless trong `data/<algorithm>/samples/<id>/`.
- `standard` sinh A1 N=10K/1M/10M và A2 N=10K/100K/1M với D=32, K=8.
  `sweeps` sinh dữ liệu cho E3–E5. `--group xlarge` bật dữ liệu lớn hơn theo nhu cầu.
- Tệp `*.f64le` gồm float64 little-endian row-major thuần, shape nằm trong manifest.
  Mã băm, phiên bản và seed có trong [data/manifests/phase-a.json](data/manifests/phase-a.json).
- Iris, Pendigits, Covertype tải từ UCI. `points.f64le` chỉ chứa features,
  `labels.csv` và `uci-data.csv` để riêng. Catalog ở [DATASETS.md](DATASETS.md).
- Rerun xác minh tệp đã có. Nếu manifest hỏng hoặc provenance đổi, chuyển thư mục
  dataset lỗi sang chỗ khác trước khi sinh/tải lại. Dữ liệu nguồn và dữ liệu lớn lưu local.

## 3. Chạy từng target

```bash
build/dot_product --left data/dot_product/samples/dp-known/left.csv \
  --right data/dot_product/samples/dp-known/right.csv --format csv --n 3 --variant seq --threads 1
build/kmeans --input data/kmeans/samples/km-known/points.csv --format csv \
  --n 4 --d 2 --k 2 --variant seq --threads 1 --init random --seed 123 --max-iter 100 --tol 0.0001
```

Trên bản tích hợp, fixture A1 cho `result=32`, A2 cho `inertia=4`, JSON `status=OK`, exit **0**, thời gian tính bằng ms. `NOT_IMPLEMENTED` (78) là trạng thái lỗi chưa hỗ trợ, không phải PASS.
Dữ liệu hoặc tham số sai trả `status=ERROR`, exit **2**. Dùng `--help` để xem option.
A1 có `seq|critical|atomic|reduction`; A2 có `seq` và P01–P14, `--init random` hoặc `--init kmeans++`; `--initial-centers` được ưu tiên. Xem [hợp đồng](docs/DESIGN.md).

## 4. Benchmark, thống kê và tài liệu

Kế hoạch tích hợp hiện tại: [FINAL_INTEGRATION](docs/FINAL_INTEGRATION.md). Runner `scripts/final_matrix.py` ghi `raw.jsonl` và `summary.csv` riêng từng study. Không đưa các file này thẳng vào pipeline `benchmark.py`/`summarize.py` cũ bên dưới vì schema khác nhau. Các lệnh đo, vẽ và LaTeX dưới đây là hướng dẫn lịch sử Phase A, **chưa nghiệm thu** trên bản tích hợp.

Dry-run xác minh input, mở rộng cấu hình, dedup, bỏ các mức luồng vượt affinity
và in kế hoạch. Các lệnh sau đã chạy ở Phase A:

```bash
python scripts/benchmark.py --config configs/dot_product.json --dry-run
python scripts/benchmark.py --config configs/kmeans.json --dry-run
make -C latex check
```

Sau correctness và pilot, từ clean checkout ở SHA đã review, build Release lại
và dùng run ID riêng trên **cùng một máy**. Ví dụ các bước dưới đây **SKIP với kết quả thật
trong Phase A**. Lệnh runner đã được kiểm tra với core pending và trả 78.

```bash
export GROUP89_RESULTS="$PWD/../group89-measurements"
export RUN_A1=tv2-e0-01
export RUN_A2=tv1-e1-e6-01

python scripts/benchmark.py --config configs/dot_product.json --run-id "$RUN_A1" --results-root "$GROUP89_RESULTS"
python scripts/benchmark.py --config configs/kmeans.json --run-id "$RUN_A2" --results-root "$GROUP89_RESULTS"

for item in "dot_product:$RUN_A1" "kmeans:$RUN_A2"; do
  algorithm=${item%:*}
  run_id=${item#*:}
  python scripts/summarize.py --algorithm "$algorithm" --run-id "$run_id" --results-root "$GROUP89_RESULTS"
  python scripts/plot_results.py --algorithm "$algorithm" --run-id "$run_id" --results-root "$GROUP89_RESULTS"
done
```

Từng run có `<algorithm>/raw/<run-id>/{runs.csv,runs.jsonl,env.json,config.json,plan.json,manifest.json,logs/}`.
Summary ở `<algorithm>/summary/<run-id>/`, figure PDF/PNG ở `<algorithm>/figures/<run-id>/`.
Giữ raw theo run ID, không dùng lại ID đã tồn tại. Xem quy tắc exit, thống kê
và matching baseline trong [EXPERIMENTS.md](docs/EXPERIMENTS.md).

Hai thành viên viết và duyệt ghi chú theo [mẫu](results/README.md)
trước khi chạy các lệnh pin bản báo cáo. Lệnh `--run-id` cần run thật, SHA sạch,
figure khớp SHA summary và ghi chú REVIEWED. `--pending` đã được kiểm tra
với phần kết quả trống của từng bài.

```bash
python scripts/update_latex.py --algorithm dot_product --run-id "$RUN_A1" --results-root "$GROUP89_RESULTS"
python scripts/update_latex.py --algorithm kmeans --run-id "$RUN_A2" --results-root "$GROUP89_RESULTS"
make -C latex slides
make -C latex report
```

PDF tại `latex/build/slides.pdf` và `latex/build/report.pdf`. Slide dùng
theme HUST xanh 16:9 và sửa trong
[`Slide_HUST.tex`](latex/HUST_THEME_BEAMER___LATEX_BY_FRC/Slide_HUST.tex)
cùng các tệp `sections/` bên cạnh. Khi chờ số liệu, slide và báo cáo hiển thị
“Chưa có số liệu thực nghiệm” ở cả hai bài. Xuất bản nội bộ có roster bằng
`make -C latex private` với tệp roster local do TV1 giữ.
Xem [latex/README.md](latex/README.md).

## 5. Bàn giao và đóng góp

Codex, Claude Code và Antigravity cùng đọc [AGENTS.md](AGENTS.md),
[kế hoạch](PROJECT_PLAN_AGENT.md), [TASKS.md](TASKS.md) và [HANDOFF.md](docs/HANDOFF.md).
Cập nhật công việc xác minh được vào [CONTRIBUTIONS.md](CONTRIBUTIONS.md),
[AI_USAGE.md](AI_USAGE.md), [WORKLOG.md](WORKLOG.md).
TV1 và TV2 dùng tài khoản Git riêng. LICENSE gốc áp dụng cho mã của repo.
Nguồn ngoài được ghi riêng trong [THIRD_PARTY.md](THIRD_PARTY.md).

## Parallel engineering — 12/12/2026 (lịch sử laptop, xem Rocky bên dưới)

Các kernel và công cụ mới là mã Codex hỗ trợ, **human review pending**.
P01–P11/P13/P14 hiện có: assignment, critical, atomic, lock, local,
array_reduction, fused_reduction, persistent, cache_aware, simd, blocked,
std_thread, tasks. P12 hybrid, streaming và tournament đầy đủ còn pending.
Không dùng parallel 1-thread làm sequential baseline chính thức.
Các lệnh dưới đây được kiểm tra trong phiên này; kết quả chi tiết ở RUNBOOK.

```bash
cmake -S . -B build-storage -DCMAKE_BUILD_TYPE=Release -DPython3_EXECUTABLE="$PWD/.venv/bin/python"
cmake --build build-storage --parallel 2
ctest --test-dir build-storage --output-on-failure
.venv/bin/python -m pytest -q tests/infra
.venv/bin/python scripts/prepare_parallel_screening.py
build-storage/kmeans --input data/kmeans/generated/km-small/points.f64le --format f64le \
  --n 10000 --d 32 --k 8 --variant local --threads 4 --init random --seed 123 \
  --max-iter 3 --tol 0 --initial-centers build/parallel-screening/km-small-centers.f64le
python3 scripts/download_sift.py
```

Tâm cố định của screening là 8 điểm đầu, chỉ là input thực nghiệm tạm thời;
không phải initializer chính thức. CLI còn hỗ trợ `--centers-format csv|f64le`,
`--format u8bin` với logical prefix `--n`, và raw representation (xem DESIGN).
`--max-iter` và `--tol` mặc định 100 và 1e-4. JSON v1 mở rộng thêm
`timing_ms.final_assignment`; scope fused ghi tại DESIGN.

Các lệnh sau chỉ chạy sau khi dataset tải và checksum PASS; RUNBOOK ghi rõ
bước nào đã kiểm tra. Không tạo mọi representation 10M cùng lúc.

```bash
.venv/bin/python scripts/prepare_sift_views.py
.venv/bin/python scripts/convert_storage.py --source data/kmeans/public/sift-10m/points.u8bin \
  --output data/kmeans/generated/sift-u16.raw --n 100000 --dtype u16 --layout aosoa
```

Converter chunked bảo đảm lossless cho SIFT uint8 và kiểm tra readback/hash logic.
Raw CLI: `--format raw --storage-dtype u8|u16|f16|f32|f64 --layout aos|soa|aosoa
--backend mmap|memory --storage-rows N_source`; tâm đầu dùng format riêng.
Streaming out-of-core còn TODO; mmap không được gọi là block streaming.
Float16 chỉ là storage, không phải phép tính float16. Không có AVX-512 trên host này.
Benchmark chính thức, ranking, biểu đồ mới và pin LaTeX: **BLOCKED** tới khi
review/race gate và checkout sạch hoàn tất. Các số pilot không được xuất bản.

## Rocky · lịch sử migration 12/12, không phải quy trình tích hợp hiện tại

Dùng bản migration 12/12 và các patch đã review; chỉ clone commit bootstrap là thiếu
code chưa commit và dataset. Chạy từ root bằng tài khoản chủ project, với input đã
xác minh theo `DATASETS.md`. Tạo venv mới **một lần**; trên Rocky đã dùng:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --no-cache-dir --only-binary=:all: -r requirements.txt
.venv/bin/python -m pip check
bash scripts/rocky_build.sh
bash scripts/rocky_build.sh portable
PYTHONPATH=scripts .venv/bin/python -m pytest -q tests/infra
.venv/bin/python tests/correctness/check_parallel.py build-final/kmeans
```

Không biên dịch lại khi muốn resume một run hiện có. Chạy `scripts/rocky_tournament.py`
rồi `scripts/rocky_extra.py` trong service độc lập theo [RUNBOOK](docs/RUNBOOK.md),
không chạy dưới Gateway. Khi có raw đầy đủ:

```bash
export MPLCONFIGDIR="$PWD/build-rocky/mpl"
.venv/bin/python scripts/rocky_report.py rocky89-a --charts
.venv/bin/python scripts/rocky_report.py rocky89-b
```

Bảng kết quả và biểu đồ trong `build-rocky/rocky89-a/verified/` và bảng bổ sung
trong `build-rocky/rocky89-b/verified/`. Lưu raw trước khi dọn bất kỳ thư mục build nào.

## Historical checkpoint 01 · 23/12/2026

See [build, CLI release gate and benchmark pilot protocol](docs/FINAL_INTEGRATION.md).
Direct kernels and CTest passed; the production sequential and implicit initialization
routes were blocked at checkpoint 01 and fixed in checkpoint 02. Run `python3 tests/correctness/check_final_cli.py build-release`
separately; exit 78 is not success. `python3 scripts/final_matrix.py` only lists the plan.
Pilot summaries are not final results. Official E0–E6 and publication remain pending.

## Core integration checkpoint · 23/12/2026 · K89-FINAL-INTEGRATION-02

The earlier CLI blocker above is resolved locally. Rebuild with
`cmake --build build-release --parallel 4` and run
`ctest --test-dir build-release --output-on-failure` (6/6) and
`python3 tests/correctness/check_final_cli.py build-release` (27 passed, 0 blocked).
`python3 scripts/final_matrix.py --study pilot-gate --build build-release --out "$OUT"`
with a fresh output path outside Git and km-small available passed 6 configurations,
30 measurements. This is a pilot only; human review and official E0–E6 are pending.
