# Parallel Computing — Group 89

Môn Lập trình tính toán song song · Nhóm 89 · Chủ đề 06 · Thuyết trình 28/12/2026.

- **A1** Tích vô hướng hai vector, target `dot_product`.
- **A2** K-means tuần tự và OpenMP, target `kmeans`.
- **TV1 và TV2** tự viết và duyệt thuật toán. Roster lưu offline.

Phase A có build, dữ liệu, tooling benchmark và PDF nháp đã kiểm tra. Hai target hiện
trả `NOT_IMPLEMENTED` với exit 78. Correctness, đo chính thức và nhập số liệu
thật vào LaTeX đang chờ core. Xem [biên bản tái lập](docs/RUNBOOK.md)
và [R01–R12](docs/REQUIREMENTS.md).

## 1. Môi trường

Linux hoặc WSL2, GCC có OpenMP, CMake ≥3.23, GNU Make, Git, Python 3.14 có
`venv` và TeX Live có XeLaTeX/latexmk/Beamer. Dùng Noto Sans và Noto Serif
cho tiếng Việt. Bộ package Python và dependency bắc cầu được pin trong
[requirements.txt](requirements.txt). Phiên đã kiểm tra Omarchy 4.6.0 x86_64,
GCC 16.2.1/OpenMP 5.2 (qua CMake và probe), CMake/CTest 4.5.1, Python 3.14.10,
TeX Live 2026, XeTeX 0.999998, Beamer 3.78, latexmk 4.90.
Chi tiết phiên bản và giấy phép ở [THIRD_PARTY.md](THIRD_PARTY.md).

Sau khi TV1 review và đưa Phase A lên Git, từ máy mới dùng clone dưới đây.
Repo remote tại thời điểm audit mới có LICENSE. Bằng chứng Phase A được chạy từ
snapshot source cô lập trước commit.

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

PDF tại `latex/build/slides.pdf` và `latex/build/report.pdf`. Phase A hiển thị
“Chưa có số liệu thực nghiệm” ở cả hai bài. Bản có roster do nhóm xuất offline.
Xem [latex/README.md](latex/README.md).

## 5. Bàn giao và đóng góp

Codex, Claude Code và Antigravity cùng đọc [AGENTS.md](AGENTS.md),
[kế hoạch](PROJECT_PLAN_AGENT.md), [TASKS.md](TASKS.md) và [HANDOFF.md](docs/HANDOFF.md).
Cập nhật công việc xác minh được vào [CONTRIBUTIONS.md](CONTRIBUTIONS.md),
[AI_USAGE.md](AI_USAGE.md), [WORKLOG.md](WORKLOG.md).
TV1 và TV2 dùng tài khoản Git riêng. LICENSE gốc áp dụng cho mã của repo.
Nguồn ngoài được ghi riêng trong [THIRD_PARTY.md](THIRD_PARTY.md).
