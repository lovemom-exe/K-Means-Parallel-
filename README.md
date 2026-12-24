# Parallel Computing — Group 89

Môn Lập trình tính toán song song · Nhóm 89 · Chủ đề 06 · Hạn nội bộ 24/12/2026 · Bảo vệ 26/12/2026.

## Dựng tài liệu V1 trên nhánh docs/final-presentation

Cài XeLaTeX và font theo [hướng dẫn LaTeX](latex/README.md). Chạy từ gốc
repo, dùng thẳng bảng và hình đã đóng gói. Không cần chạy benchmark.

```bash
make -C latex public report
```

Hai PDF nằm ở `latex/build/public.pdf` và `latex/build/report.pdf`.
Bản HUST cần gói riêng do TV1 giữ. Trên Rocky, sau khi đặt gói trong
thư mục home, chạy từ gốc repo như sau.

```bash
tar -xzf "$HOME/FRC-offline.tgz"
make -C latex all
```

Archive đã có tiền tố `latex/HUST_THEME_BEAMER___LATEX_BY_FRC/`.
Không giải nén trong `latex/`. Slide HUST nằm ở `latex/build/slides.pdf`.
Giữ gói, theme và logo ngoài Git.

## Phạm vi đồ án

- **A1** Tích vô hướng hai vector, target `dot_product`.
- **A2** K-means tuần tự và OpenMP, target `kmeans`.
- Phần Parallel K-means: Codex hỗ trợ giai đoạn laptop, Hermes hỗ trợ giai đoạn Rocky. Sinh viên cần review và chịu trách nhiệm. Roster lưu offline.

**Bản thảo Rocky · TV1:** P12 là ứng viên chính. Xem [kết quả A/B](docs/ROCKY_RESULTS.md), [Phase K](docs/PERFORMANCE_ANALYSIS.md) và [R01–R12](docs/REQUIREMENTS.md). TSan/libgomp không dùng làm bằng chứng; Archer/Clang đã chạy kiểm tra giới hạn. Không ghi nhận hoàn tất phần TV2.

## Bắt đầu cho TV2: tải cùng dữ liệu và chạy đối chứng

Hướng dẫn này dùng cây nguồn có `scripts/fetch_all_data.py`. Chỉ clone GitHub sau khi nhánh có file đó; nếu chưa phát hành, giải nén gói bàn giao đã được TV1 kiểm tra rồi vào thư mục gốc. Trên Linux/WSL2, cần Python 3.12 có venv, CMake ≥3.23, GCC C++17 và OpenMP.

```bash
git clone https://github.com/lovemom-exe/K-Means-Parallel-.git
cd K-Means-Parallel-
test -f scripts/fetch_all_data.py || { echo 'Chưa có bản chia sẻ trên nhánh này'; exit 1; }
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/fetch_all_data.py --small
.venv/bin/python scripts/fetch_all_data.py --all
sha256sum -c data/datasets-v1/PAYLOAD.sha256
.venv/bin/python scripts/export_evidence.py
cmake -S . -B build-replay -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE='-O3 -DNDEBUG -ffp-contract=off'
cmake --build build-replay --parallel 4
ctest --test-dir build-replay --output-on-failure
.venv/bin/python -m pytest -q tests/infra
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

**Trạng thái TV2:** ở bản này `seq` và `dot_product` chưa có core, trả `NOT_IMPLEMENTED` và mã 78 sau khi đọc input. Đây không phải kiểm thử số học thành công. Không dùng P12 một luồng làm tuần tự. Khi TV2 tích hợp, kiểm tra fixture → kích thước, checksum → nhãn, centroid, SSE, số vòng → đo lại trên cùng host, cùng phạm vi timer. Speedup và efficiency so với tuần tự: PENDING.

`results/kmeans/verified/` chứa dữ liệu đối chiếu đã loại định danh máy: từng lượt JSONL, tâm f64le, CSV, hình và thông tin snapshot. `scripts/export_evidence.py` mặc định chỉ kiểm tra; không dùng `--export` trên laptop. Lệnh `bash scripts/build_public_docs.sh` tạo PDF nháp với XeLaTeX, Beamer, Liberation và Poppler. Tài liệu phía dưới có cả ghi chú lịch sử từ laptop và máy Rocky; ưu tiên hướng dẫn đầu trang này.

## 1. Môi trường

Linux hoặc WSL2, GCC có OpenMP, CMake ≥3.23, GNU Make, Git, Python 3.12.16 (Rocky) hoặc 3.14 (laptop) có
`venv` và TeX Live có XeLaTeX/latexmk/Beamer. Dùng Noto Sans và Noto Serif
cho tiếng Việt. Bộ package Python và dependency bắc cầu được pin trong
[requirements.txt](requirements.txt). Phiên đã kiểm tra Omarchy 4.6.0 x86_64,
GCC 16.2.1/OpenMP 5.2 (qua CMake và probe), CMake/CTest 4.5.1, Python 3.14.10,
TeX Live 2026, XeTeX 0.999998, Beamer 3.78, latexmk 4.90.
Chi tiết phiên bản và giấy phép ở [THIRD_PARTY.md](THIRD_PARTY.md).

Lệnh dưới đây lấy nhánh mặc định. Bằng chứng Phase A ban đầu được chạy từ snapshot source cô lập.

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

Kết quả Phase A của từng lệnh là stdout JSON `status=NOT_IMPLEMENTED`, exit **78**.
Dữ liệu hoặc tham số sai trả `status=ERROR`, exit **2**. Dùng `--help` để xem option.
A1 có `seq|critical|atomic|reduction`, A2 có `seq|assignment|atomic|local` và
`random|kmeans++`. Tên variant là interface chờ cài đặt. Output đúng hợp đồng
sẽ có exit 0, JSON `status=OK` và timing bằng ms. [docs/DESIGN.md](docs/DESIGN.md)

## 4. Benchmark, thống kê và tài liệu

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

Các lệnh pin ở trên thuộc quy trình thử nghiệm trước V1. Để chỉnh V1,
sửa [slide](latex/slides/sections/) và [báo cáo](latex/report/sections/).
Các target `slides`, `check` và `private` cần theme offline.
Bản `private` còn cần tệp roster do TV1 giữ. Xem [latex/README.md](latex/README.md).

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

## Rocky · lệnh tái lập cho working tree đã nhận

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
