# Requirements & submission traceability — Group 89

Checklist diễn giải yêu cầu học phần từ bộ V2. Status dưới đây dùng cho
bản nộp cuối kỳ. Bằng chứng Phase A đã chạy được tách khỏi xác nhận của hai thành viên.
Giữ roster và thông tin riêng offline.

| ID | Yêu cầu | Bằng chứng Phase A | Status cuối kỳ và việc cần làm |
|---|---|---|---|
| R01 | Nhóm ≤3 và bài chung Dot Product | TV1 xác nhận vai trò, kế hoạch dùng TV1/TV2; target A1, bốn fixture đáp án tay, smoke exit 78 | **BLOCKED** · TV2 viết core/test/benchmark; TV1 xác minh roster offline |
| R02 | K-means và dữ liệu phù hợp | Target A2, ba cỡ synthetic và ba dataset UCI qua hash/shape, [manifest](../data/manifests/phase-a.json) | **BLOCKED** · TV2 viết baseline và init, TV1 viết bản song song; hai người xác minh test và kết quả |
| R03 | Thiết kế PCAM | [PCAM](PCAM.md), slide/report A1/A2 đã compile mô tả dự kiến | **PENDING** · TV1/TV2 đối chiếu theo mã thực và ký review |
| R04 | Tuần tự/song song cả gán cụm và cập nhật, xử lý tranh chấp | API/variant trong [DESIGN](DESIGN.md); cả hai core exit 78 | **BLOCKED** · TV2 hoàn thiện tuần tự, TV1 cài atomic/local; review/test đa luồng |
| R05 | Tổng và các scope, speedup/efficiency | [Protocol](EXPERIMENTS.md), test sai schema và median/IQR/baseline qua; raw 78 bị từ chối | **BLOCKED** · TV1/TV2 đo thật và phân tích |
| R06 | N/D/K/init/tài nguyên, thời gian và hội tụ | [E1–E6](../configs/kmeans.json) dry-run 63 cấu hình ở máy 12 luồng, schema SSE/iterations | **BLOCKED** · TV1 xác nhận số đo, TV2 đối chiếu seed/convergence |
| R07 | ≥3 N, một đủ lớn, ≥5 lần hợp lệ, median/phân tán | Ba N mỗi bài đã sinh; runner pin 5 phép đo; kiểm thử từ chối 4 valid | **BLOCKED** · TV1/TV2 chọn N đủ lớn từ pilot, gắn raw/summary thật |
| R08 | CPU/GPU, core, RAM, OS, compiler/flags/deps | Capture env exit 0, OpenMP hai luồng, [RUNBOOK](RUNBOOK.md). GPU N/A ở CPU-only | **PENDING** · TV1/TV2 lưu env chính thức cho từng run |
| R09 | Git trong 2 tuần đầu, tài khoản riêng, commit ý nghĩa, nguồn/li-xăng | HEAD local/remote đã đối chiếu; commit đầu 27/10/2026, [THIRD_PARTY](../THIRD_PARTY.md) | **PENDING** · TV1 xác nhận ngày giao đề; hai thành viên dùng tài khoản riêng và lưu commit thật |
| R10 | Source, build/run/test, data và README tái lập | Hai target, test hạ tầng, scripts và [snapshot cô lập](RUNBOOK.md) | **PENDING** · Hai thành viên lặp lại từ clone tại SHA đã commit, gồm correctness thật |
| R11 | Báo cáo PDF/Word, slide, CSV/JSON, script tạo hình | Hai PDF nháp compile, [latex](../latex/README.md); validator/plot/update xác nhận raw 78 bị từ chối | **BLOCKED** · Hai thành viên pin run/notes, duyệt PDF cuối, roster và artifact kết quả offline |
| R12 | AI_USAGE/CONTRIBUTIONS, hiểu mã, kiểm tra race/deadlock/sai số/rò rỉ | [AI_USAGE](../AI_USAGE.md), [CONTRIBUTIONS](../CONTRIBUTIONS.md), kế hoạch [correctness](../tests/correctness/README.md) | **PENDING** · Mỗi người xác nhận phần mình, review chéo và gắn test/tool/các giới hạn |

## Bản giao nộp

| Đường dẫn dự kiến | Hiện trạng |
|---|---|
| `src/dot_product/`, `src/kmeans/`, `include/`, `tests/` | Build/infra PASS; core và correctness theo [TASKS](../TASKS.md) |
| `scripts/`, `configs/`, `CMakeLists.txt`, `README.md` | Công cụ, lệnh và biên bản tái lập Phase A có sẵn |
| `data/*/samples/`, `data/manifests/` | Fixture và manifest nguồn vào; sinh/tải data đầy đủ theo script |
| `results/<algorithm>/{raw,summary,figures,notes}/` hoặc `--results-root` đã pin | Chờ đo chính thức và review; chẩn đoán cục bộ Phase A ở `build/phase-a.*/` |
| `latex/build/{slides,report}.pdf` | Bản Phase A có kết quả pending; xuất PDF cuối kèm roster offline |
| `docs/PCAM.md`, `docs/DESIGN.md`, `docs/EXPERIMENTS.md` | Phác thảo và giao thức đã thực hiện cho infra, chờ đối chiếu với core |
| `AI_USAGE.md`, `CONTRIBUTIONS.md`, `WORKLOG.md`, `THIRD_PARTY.md` | Đã cập nhật phiên này, chờ xác nhận TV1/TV2 và SHA thật |

Trước nộp, ghi SHA, run ID, tệp chứng cứ, ngày và reviewer. Chỉ chuyển PASS khi
điều kiện cuối kỳ của hàng đã có bằng chứng và được người phụ trách xác nhận.
