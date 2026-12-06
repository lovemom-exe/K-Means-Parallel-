# Design contract — pending human approval

Xem PROJECT_PLAN_AGENT.md §4.2. Hai bài có CLI/JSON schema và targets độc lập. Agent chuẩn bị interface/IO/timing placeholder; không code core. Sinh viên chốt dtype, format, tolerance, tie-breaking, empty-cluster policy, max iterations, final SSE/assignment và precision. Ghi version contract, quyết định, ngày và reviewer trước khi triển khai. Không báo thành công khi NOT_IMPLEMENTED.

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
