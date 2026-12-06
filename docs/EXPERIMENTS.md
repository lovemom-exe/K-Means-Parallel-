# Experiment protocol — proposed

Nguồn kế hoạch: PROJECT_PLAN_AGENT.md §6, DATASETS.md. E0 Dot Product; E1 N; E2 strong scaling; E3 D; E4 K; E5 contention; E6 init/convergence. ≥3 sizes cho mỗi bài, ≥5 lần đo hợp lệ/cấu hình, median/min-max/IQR; giữ host/build/dataset/seed/timing scope đồng nhất trong từng so sánh. Warmup riêng; raw bất biến theo run ID; ghi lỗi/outlier và lý do loại. K-means lưu SSE, iterations, converged và thời gian từng bước. Tính speedup/efficiency theo baseline cùng điều kiện. Không có kết quả đo hiện tại.

Agent điền exact config paths, commands, output schema và kiểm tra valid/invalid run. Sinh viên duyệt thiết kế, chạy và kiểm chứng benchmark. Ghi nhận xét DRAFT/REVIEWED gắn run ID; chỉ đưa nhận xét REVIEWED và số liệu thật vào LaTeX.

## Config và lệnh

| Config | Phạm vi |
|---|---|
| `configs/dot_product.json` | E0, ba N, seq/critical/atomic/reduction |
| `configs/kmeans.json` | E1 ba N, E2 strong scaling, E3 D, E4 K, E5 cân bằng/lệch cụm, E6 Random/K-means++ với 5 seed ghép cặp |
| `configs/{dot_product,kmeans}_smoke.json` | Một cấu hình fixture mỗi bài để xác nhận CLI/runner, không đưa vào figure/LaTeX |
| `configs/datasets.json` | Dataset tham chiếu theo ID, nhóm standard/sweeps/xlarge |

Runner chạy từng subprocess tuần tự. `OMP_DYNAMIC=FALSE`, loại p lớn hơn affinity
hoặc `--max-threads`; xác minh số luồng thật theo JSON. Mặc định 1 warmup và
5 lần đo, xáo thứ tự cấu hình theo từng lượt với order seed 42 và bỏ cấu hình trùng
(E1/E2 có thể trỏ chung cấu hình). Mặc định timeout 300 s. Chọn N đủ lớn và xác nhận
thời gian vượt overhead ở pilot sau correctness. TV1/TV2 tránh chạy benchmark đồng thời.
Các bước và ví dụ thật nằm trong [README](../README.md).

## Raw và thống kê

- `plan.json` gắn config ID, experiment IDs, checksum manifest/data, kích thước,
  seed, biến thể, threads và SHA-256 binary. Nếu cấu hình có file tâm đầu
  (`initial_centers` tính tương đối so với thư mục config), plan lưu SHA-256 file đó.
- `env.json` có OS/kernel, CPU, cores, affinity, RAM, cờ compiler, libgomp/probe,
  package versions, trạng thái Git, tải máy, governor và OMP env. GPU N/A cho CPU.
  Một checkout bẩn có SHA của thay đổi ngoài SHA commit; LaTeX từ chối run bẩn.
- `runs.jsonl` có từng trial, timestamp UTC, run/config ID, repetition, warmup,
  status và exit code, lỗi, đường dẫn log và JSON hợp lệ. `runs.csv` trải phẳng
  cấu hình, kết quả, timing, SHA/env ID cho đọc bằng spreadsheet; null thành ô trống.
  `manifest.json` lưu hash của năm artifact raw. Logs lưu stdout/stderr cục bộ
  để chẩn đoán; nhóm rà riêng tư trước khi chia sẻ.
- Runner exit 0 khi toàn bộ trial hợp lệ, 1 khi có trial lỗi/timeout hoặc binary đổi,
  2 khi setup/validation lỗi, 78 khi core pending và 130 khi bị ngắt.
  Một run có ID mới cho lần thử lại. Khi dừng ở warmup 78, runner ghi bản chẩn đoán.
- Summarizer kiểm tra lại hash, số lượt, warmup, schema, số luồng và số hữu hạn.
  Mỗi cấu hình cần đủ số lần thử dự kiến và ≥5 valid. Tất cả warmup phải thành công.
  Khi chủ động đo hơn 5 lần, lỗi được giữ và thống kê ghi số valid/failed.
  Median, min-max, Q1/Q3/IQR sử dụng percentile tuyến tính. Baseline tuần tự được ghép theo
  cùng run và cùng dataset/hash, tol, init, seed, tâm đầu và giới hạn vòng.
  Compute và total có speedup/efficiency riêng; thiếu baseline là JSON null/NA.
- Figure có min–max, nguồn run ID, đơn vị và biến khảo sát; E5 thêm các timing
  assignment/accumulation/merge, E6 có SSE, vòng lặp, init time. Đường trace median
  chỉ tạo khi tất cả lượt hợp lệ trong cấu hình có trace với cùng độ dài.
- `update_latex.py` dùng pin tường minh, đối chiếu summary/figure và SHA đo sạch,
  nhận văn bản người duyệt theo [mẫu ghi chú](../results/README.md). Fixture và run thiếu
  core bị từ chối. Chưa có run thật trong Phase A; cả hai PDF hiển thị pending.
