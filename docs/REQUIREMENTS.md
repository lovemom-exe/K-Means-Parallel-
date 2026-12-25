# Requirements & submission traceability — Group 89

> 24/12/2026: [V2](FINAL_BENCHMARK.md) thay thế các trạng thái lịch sử chưa có A1 và baseline seq. Lịch thuyết trình 28/12/2026. TV1/TV2 còn duyệt tác giả, slide, báo cáo và bản nộp.

Checklist diễn giải yêu cầu học phần từ bộ V2. Status dưới đây dùng cho
bản nộp cuối kỳ. Bằng chứng Phase A đã chạy được tách khỏi xác nhận của hai thành viên.
Giữ roster và thông tin riêng offline.

| ID | Yêu cầu | Bằng chứng Phase A | Status cuối kỳ và việc cần làm |
|---|---|---|---|
| R01 | Nhóm ≤3 và bài chung Dot Product | TV1 cung cấp roster offline gồm hai người; target A1, bốn fixture đáp án tay, smoke exit 78 | **BLOCKED** · TV2 viết core/test/benchmark; nhóm đối chiếu roster trước khi nộp |
| R02 | K-means và dữ liệu phù hợp | Target A2, ba cỡ synthetic và ba dataset UCI qua hash/shape, [manifest](../data/manifests/phase-a.json) | **BLOCKED** · TV2 viết baseline và init, TV1 viết bản song song; hai người xác minh test và kết quả |
| R03 | Thiết kế PCAM | [PCAM](PCAM.md), slide/report A1/A2 đã compile mô tả dự kiến | **PENDING** · TV1/TV2 đối chiếu theo mã thực và ký review |
| R04 | Tuần tự/song song cả gán cụm và cập nhật, xử lý tranh chấp | API/variant trong [DESIGN](DESIGN.md); cả hai core exit 78 | **BLOCKED** · TV2 hoàn thiện tuần tự, TV1 cài atomic/local; review/test đa luồng |
| R05 | Tổng và các scope, speedup/efficiency | [Protocol](EXPERIMENTS.md), test sai schema và median/IQR/baseline qua; raw 78 bị từ chối | **BLOCKED** · TV1/TV2 đo thật và phân tích |
| R06 | N/D/K/init/tài nguyên, thời gian và hội tụ | [E1–E6](../configs/kmeans.json) dry-run 63 cấu hình ở máy 12 luồng, schema SSE/iterations | **BLOCKED** · TV1 xác nhận số đo, TV2 đối chiếu seed/convergence |
| R07 | ≥3 N, một đủ lớn, ≥5 lần hợp lệ, median/phân tán | Ba N mỗi bài đã sinh; runner pin 5 phép đo; kiểm thử từ chối 4 valid | **BLOCKED** · TV1/TV2 chọn N đủ lớn từ pilot, gắn raw/summary thật |
| R08 | CPU/GPU, core, RAM, OS, compiler/flags/deps | Capture env exit 0, OpenMP hai luồng, [RUNBOOK](RUNBOOK.md). GPU N/A ở CPU-only | **PENDING** · TV1/TV2 lưu env chính thức cho từng run |
| R09 | Git trong 2 tuần đầu, tài khoản riêng, commit ý nghĩa, nguồn/li-xăng | HEAD local/remote đã đối chiếu; commit đầu 27/10/2026, [THIRD_PARTY](../THIRD_PARTY.md) | **PENDING** · TV1 xác nhận ngày giao đề; hai thành viên dùng tài khoản riêng và lưu commit thật |
| R10 | Source, build/run/test, data và README tái lập | Hai target, test hạ tầng, scripts và [snapshot cô lập](RUNBOOK.md) | **PENDING** · Hai thành viên lặp lại từ clone tại SHA đã commit, gồm correctness thật |
| R11 | Báo cáo PDF/Word, slide, CSV/JSON, script tạo hình | Slide HUST 16 trang và report A4 đã compile, [RUNBOOK](RUNBOOK.md); validator/plot/update xác nhận raw 78 bị từ chối | **BLOCKED** · Hai thành viên pin run/notes, duyệt PDF cuối, roster và artifact kết quả offline |
| R12 | AI_USAGE/CONTRIBUTIONS, hiểu mã, kiểm tra race/deadlock/sai số/rò rỉ | [AI_USAGE](../AI_USAGE.md), [CONTRIBUTIONS](../CONTRIBUTIONS.md), kế hoạch [correctness](../tests/correctness/README.md) | **PENDING** · Mỗi người xác nhận phần mình, review chéo và gắn test/tool/các giới hạn |

## Bản giao nộp

| Đường dẫn dự kiến | Hiện trạng |
|---|---|
| `src/dot_product/`, `src/kmeans/`, `include/`, `tests/` | Build/infra PASS; core và correctness theo [TASKS](../TASKS.md) |
| `scripts/`, `configs/`, `CMakeLists.txt`, `README.md` | Công cụ, lệnh và biên bản tái lập Phase A có sẵn |
| `data/*/samples/`, `data/manifests/` | Fixture và manifest nguồn vào; sinh/tải data đầy đủ theo script |
| `results/<algorithm>/{raw,summary,figures,notes}/` hoặc `--results-root` đã pin | Chờ đo chính thức và review; chẩn đoán cục bộ Phase A ở `build/phase-a.*/` |
| `latex/build/{slides,report}.pdf`, `latex/private/build/{slides,report}.pdf` | Bản công khai dùng mã thành viên; bản riêng có roster đã kiểm tra, chờ số liệu và duyệt trước nộp |
| `docs/PCAM.md`, `docs/DESIGN.md`, `docs/EXPERIMENTS.md` | Phác thảo và giao thức đã thực hiện cho infra, chờ đối chiếu với core |
| `AI_USAGE.md`, `CONTRIBUTIONS.md`, `WORKLOG.md`, `THIRD_PARTY.md` | Đã cập nhật phiên này, chờ xác nhận TV1/TV2 và SHA thật |

Trước nộp, ghi SHA, run ID, tệp chứng cứ, ngày và reviewer. Chỉ chuyển PASS khi
điều kiện cuối kỳ của hàng đã có bằng chứng và được người phụ trách xác nhận.

## Parallel stage update — 12/12/2026

R02: bounded SIFT downloader and lossless storage/view tooling added; completion
requires the verified manifest in RUNBOOK. R04: parallel prototypes and oracle tests
implemented by Codex under explicit authorization; human review and official sequential
integration pending. R05–R07: no official speedup, ranking or >=5-rep tournament yet.
R08: current host i5-1345U, 10 physical/12 logical cores, AVX2, no AVX-512;
RAM/disk/load/affinity audited, build env local. R09: two-account separation, meaningful
student commits and deadline evidence remain **PENDING**, not inferred from this session.
R11/R12: no final LaTeX numbers or human observations published; review/understanding,
race validation and clean-clone final reproduction remain pending. Existing Phase A
statuses are historical evidence and do not certify completed course deliverables.

Latest R02 evidence: SIFT10M completed and checksum/header verified; five prefix
manifests PASS. R04 correctness evidence now includes 54 P13-only oracle comparisons,
30 storage combinations and fixed mode under TSan /0. OpenMP race verification
remains unresolved. R05–R07 pilot evidence is not official experiment completion.

## Rocky evidence · 13/12/2026 (A2 only)

The 12/12 status is historical. For parallel implementation, PCAM, tests, timings,
scaling and statistical evidence see [ROCKY_RESULTS](ROCKY_RESULTS.md), [PCAM](PCAM.md),
[EXPERIMENTS](EXPERIMENTS.md) and [RUNBOOK](RUNBOOK.md). No official sequential speedup,
OpenMP race-detector PASS, A1 completion, final authorship review, LaTeX or submission
is claimed. Internal deadline 24/12/2026; defense 26/12/2026.

## Rà soát lại · 14/12/2026 · bản thảo TV1

| ID | Bằng chứng | Còn thiếu |
|---|---|---|
| R01 | A1: 4 fixture, 3 cỡ synthetic và CLI cặp vector. | Core, test số học và đo A1 của TV2; roster offline. |
| R02 | 14 đường song song, UCI, synthetic, SIFT10M. | Baseline và initializer TV2. |
| R03 | PCAM, ALGORITHM_WALKTHROUGH, mã và slide P12. | Hai sinh viên tự duyệt thiết kế. |
| R04 | Assignment và cập nhật song song, atomic, lock, reduction; oracle. | Đối chiếu tuần tự. |
| R05 | Compute, total và scaling nội bộ. | Speedup/efficiency với tuần tự PENDING. |
| R06 | N,D,K,P, lịch, storage, trace; tâm đầu cố định. | E6 Random/K-means++ chờ TV2. |
| R07 | A2 nhiều N đến 10M, ≥5 lượt sau warmup, median/min/max/IQR. | A1 chưa đo. |
| R08 | CPU, RAM, môi trường, compiler, flags, hash; không dùng GPU. | Đối chiếu môi trường TV2. |
| R09 | Git history và attribution. | Ngày giao đề, tài khoản riêng, quyền ghi thực tế và merge. |
| R10 | Script khôi phục, checksum, build, test. | Clone và kiểm chứng công khai sau merge. |
| R11 | LaTeX nháp, raw/CSV/hình A2. | Duyệt cuối, A1 và bản nộp. |
| R12 | Oracle, sanitizer, Archer/Clang, AI_USAGE/CONTRIBUTIONS. | Không chứng minh hết race; hai sinh viên tự review. |

Đây là đối chiếu với checklist trong kho mã, không phải xác nhận đạt điểm của giảng viên. Các mốc Phase A và trạng thái cũ phía trên là lịch sử.
