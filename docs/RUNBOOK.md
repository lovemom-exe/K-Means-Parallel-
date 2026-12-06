# RUNBOOK — tái lập Phase A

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
