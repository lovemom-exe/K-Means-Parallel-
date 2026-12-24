# Benchmark cuối · nhóm 89 · 24/12/2026

## Đọc kết quả V2

Đo tại `c79b8c44edd5593980250596396078ed1e92e6c8`, **không phải** HEAD review 06.
Rocky Linux, i9-11900H (8 lõi vật lý, 16 luồng logic, RAM 30,84 GiB), governor performance,
GCC 14.4.1, C++17, OpenMP, Release `-O3 -DNDEBUG -ffp-contract=off`. SHA-256 của `kmeans`:
`ef995121281818c876044ee00305fecaa1f93e725b885bd783cc597b1c0feba7`.
V2 lưu ngoài Git: `summary/counts.json`, `summary/summary.csv`, `logs/deferred.json`,
`raw/`, `environment/`, `checksums/`, `manifests/`. Các tệp JSONL và ZIP không cần đưa vào Git.

24 study, **361 cấu hình**, 361 warmup riêng và **1.805 lượt đo hợp lệ**, 0 lượt lỗi được ghi nhận.
5 cấu hình chạm giới hạn, **không hội tụ** (E5: 3, XInitSyn: 2). Không tính chúng là lỗi thực thi.
22 cấu hình hoãn: XFull5M (2) và XInit1M (20); không có kết quả thay thế. E0XL và SIFT là
kế hoạch riêng, không cộng thêm vào V2. Các `pilot-*` không phải phép đo chính thức.

| Study và dữ liệu | So với seq 1T | Median compute | Speedup compute |
|---|---|---:|---:|
| XDOTfast · hai vector 100 triệu phần tử | reduction 4T | 43,207 ms | 2,1936× |
| E4 · synthetic 100K, K=64, hội tụ 215 vòng | hybrid 8T | 2,459 s | 8,0493× |
| XFull1M · SIFT 1M, hội tụ 83 vòng | hybrid 8T | 12,187 s | 6,5053× |
| XScale10M · SIFT 10M, **cố định 2 vòng** | hybrid 8T | 3,820 s | 7,1538× |

Speedup = median thời gian `seq` / median phương pháp, cùng phạm vi đo, bỏ warmup.
Hiệu suất = speedup / số luồng. Scaling nội bộ thay tử số bằng **cùng variant 1T**:
reduction 4T đạt 2,1856× nội bộ, không phải 2,1936× nội bộ. Không suy ra thời gian hội tụ từ fixed.

### SIFT10M đến hội tụ · `sift-10m-view`, D=128, K=8

Cùng prefix uint8, seed 89, CSV tâm random tường minh, tol 0,0001, tối đa 600 vòng.
Mỗi cấu hình tự dừng ở 266 vòng; SSE cuối xấp xỉ 1,095870 × 10¹², khớp trong dung sai.
Sequential đo ở phiên bổ sung, không chạy đồng thời với P12. `compute` tính thuật toán,
`total` là thời gian nội bộ gồm nạp dữ liệu, `wall` tính từ tiến trình cha, gồm khởi động và I/O.

| Study | Phương pháp | Compute (s) | Total (s) | Wall (s) | Speedup compute | Hiệu suất |
|---|---|---:|---:|---:|---:|---:|
| XFull10Mseq | seq 1T | 2524.956367 | 2524.956616 | 2524.959316 | 1.000000× | 100.000% |
| XFull10M8 | hybrid 8T | 311.191059 | 311.191402 | 311.195245 | 8.113846× | 101.423% |
| XFull10M16 | hybrid 16T | 492.773903 | 492.774256 | 492.776999 | 5.123965× | 32.025% |

8T nhanh hơn 16T trên máy này. Tỷ lệ >100% so với seq là tỷ lệ giữa hai implementation,
không phải mức sử dụng CPU. Không quy nguyên nhân cho SMT hay cache khi chưa có profiling.

**Chất lượng E6:** `km-small` (10.000 × 32, K=8), hybrid 8T, seed ghép cặp 42–46.
Median các median từng seed, random → K-means++: 31 → 2 vòng, compute 9,660 → 2,206 ms,
SSE 703.997,18 → 320.069,91; Silhouette mẫu 2.000 điểm 0,5161 → 0,6891.
Đánh giá chất lượng ngoài timer. Không suy rộng kết quả này sang SIFT hay mọi seed.

## Tái lập từ clone sạch

Bắt đầu ở root với môi trường và `build-release` theo [README](../README.md). Xem
[nguồn dữ liệu](../DATASETS.md). Linux, GNU time tại `/usr/bin/time`, đủ dung lượng và CPU.
Kế hoạch không cần payload, không tạo lượt đo:

```bash
python3 scripts/final_matrix.py
python3 scripts/final_matrix.py --study XFull10Mseq
python3 scripts/final_matrix.py --plan-json
python3 -m pytest -q tests/infra/test_extreme.py tests/infra/test_recovery.py tests/infra/test_final_matrix.py
```

31 study gồm 28 kế hoạch chính và 3 pilot. `XFull10Mseq 1 configs; 6 invocations`.
`configs/final_matrix.json` và `configs/extreme_matrix.json` được ghép khi đọc.
`--plan-json` liệt kê từng cấu hình, timeout giây, RAM/disk tối thiểu (byte), CPU, seed dữ liệu
(null cho dữ liệu công khai), seed khởi tạo, chính sách tâm, affinity. D/K và tâm không áp dụng với A1.
OpenMP dùng spread/cores, static, dynamic tắt; P13 tắt binding, loại bỏ biến ràng buộc.
E6 và XInit gọi initializer native, kiểm lại với tâm tường minh ngoài timer.

Lệnh chuẩn bị lớn và đo dưới đây **SKIP trong 06**. Chỉ dùng khi được duyệt, một máy, một build,
thư mục mới ngoài repo, không có tải nặng khác. `--all` gồm SIFT và các view; `dp-xlarge` sinh riêng.

```bash
python3 scripts/fetch_all_data.py --all
sha256sum -c data/datasets-v1/PAYLOAD.sha256
python3 scripts/generate_data.py --config configs/datasets.json --algorithm dot_product --group xlarge
python3 scripts/verify_data.py data/dot_product/generated/dp-xlarge/manifest.json data/kmeans/public/sift-10m-view/manifest.json
export OMP_DYNAMIC=FALSE OPENBLAS_NUM_THREADS=1
RUN=$(mktemp -d ../k89-run.XXXXXXXX)
for study in E0 E1 E1L E2 E3 E4 E5 E6 XDOTfast XDOTsync XScreenSyn XScreen100K XScreen1M XScreen5M XScreen10M XScale1M XScale5M XScale10M XFull1M XInitSyn XInit100K XFull10M8 XFull10M16 XFull10Mseq; do
  python3 scripts/final_matrix.py --study "$study" --build build-release --data data --out "$RUN/$study" --approve || break
done
```

Đây là tái lập **workload**, không khẳng định cùng binary, thứ tự giữa study hay timing V2.
Giữ plan, env, raw, summary, checksums riêng từng study. Chỉ đối chiếu các lượt mới với nhau.
Không trộn đầu ra `benchmark.py` cũ với `final_matrix.py`.

### Phân biệt đo dở, xuất kết quả dở và bằng chứng hỏng

Chỉ khi runner cũ đã dừng, giữ nguyên `$RUN`, `$study`, source, binary, đường dẫn, input,
tâm, affinity và môi trường. Không chạy `--resume` trên gói V1/V2. Dùng thư mục runner gốc
và giữ bản sao độc lập. Trước hết xác minh mà không ghi đầu ra hay đo thêm:

```bash
python3 scripts/final_matrix.py --study "$study" --build build-release --data data --out "$RUN/$study" --approve --verify-only
```

`--verify-only` chỉ thành công khi hoàn tất. Nếu chưa xong, đọc trạng thái trước khi quyết định:

| Trạng thái | Xử lý |
|---|---|
| `RAW_INCOMPLETE` | Chưa có đầu ra cuối. `--resume` có thể chạy **chỉ các lượt thiếu**; cần quyền đo. |
| `RAW_COMPLETE` | Đủ warmup và lượt đo. `--resume` dựng lại bảng từ raw, không đo lại. |
| `FINALIZATION_INTERRUPTED` | Có dấu vết xuất dở phù hợp. Sao lưu rồi hoàn tất CSV, checksum và xác nhận cuối. |
| `COMPLETED_VERIFIED` | Kết quả và checksum khớp. Không ghi đè, kể cả khi gọi lại `--resume`. |
| `CORRUPTED_OR_INCONSISTENT` | Dừng, giữ mọi tệp, nhờ TV1 so với bản gốc. Không xóa checksum hay tự sửa raw. |

Sau khi đã kiểm tra và được phép tiếp tục:

```bash
python3 scripts/final_matrix.py --study "$study" --build build-release --data data --out "$RUN/$study" --approve --resume
```

Runner đối chiếu cấu hình trước khi nối. Chỉ bản ghi cuối chưa kết thúc, có dấu hiệu JSON dở,
mới được tách vào `.quarantine`. JSON hợp lệ thiếu LF được giữ lại và thêm LF. Xem `.bak`,
SHA-256 và sự kiện prepared/applied trong `recovery.jsonl`. Dừng nếu dòng giữa hỏng, trùng trial,
sai hash, payload, warmup hoặc repetition. Không xóa thủ công dòng lỗi. Chỉ trial thiếu chạy lại
ở thứ tự dựa trên seed cũ. Hành vi recovery được kiểm bằng fixture tạm, không thử phá dữ liệu thật.

Phục hồi bước cuối chỉ chấp nhận phần đầu khớp từng byte với CSV dựng lại hoặc JSON checksum
đang ghi dở, không chấp nhận JSON hoàn chỉnh sai hash. Đối chiếu cả warmup, số lượt, payload,
seed, file tâm, input, binary, cấu hình và mã nguồn. E4/E6 và các study có kiểm tra chất lượng
có thể chạy lại bước xác minh ngoài timer; không điền số liệu còn thiếu. `publication.json` ghi
ý định trước khi xuất, `complete.json` xác nhận sau cùng. Tệp được ghi tạm cùng thư mục, fsync,
đối chiếu nội dung, thay thế nguyên tử rồi fsync thư mục. Xem `*.bak` và `finalization.jsonl`
để tra SHA-256 trước sửa. Manifest mới loại trừ log, tệp tạm và backup.

Runner cũ không có marker: kiểm tra toàn bộ manifest hiện có. Nếu runner thay đổi, chỉ dùng
`--legacy-sha` kèm SHA đầy đủ đã xác minh và `--verify-only` hoặc `--resume` khi raw đã đủ,
Git có phiên bản runner cũ và `env.json` lưu hash runner cùng phạm vi timer. Không nối phép đo
giữa hai phiên bản. Thiếu metadata hoặc khác kế hoạch thì dừng; dùng quy trình chỉ đọc V2 bên dưới
cho gói lịch sử. Không có checksum độc lập thì không thể chứng minh dữ liệu chưa từng bị sửa trước
khi xuất; nếu nghi ngờ, không tự phục hồi.

### Tổng hợp chỉ đọc

Với bộ đo mới đã hoàn tất (SKIP trong 06):

```bash
python3 scripts/aggregate_full.py "$RUN/XFull10Mseq" "$RUN/XFull10M8" "$RUN/XFull10M16"
```

Với bản V2 đã nhận từ TV1, đặt `V2` trỏ đến thư mục giải nén có `SHA256SUMS`. SHA-256 ZIP:
`9e7b9d18a641176473b11511c6083b1107b9907cfb8d2042021e0bd76baf0271`.

```bash
(cd "$V2" && sha256sum -c SHA256SUMS)
python3 scripts/aggregate_full.py --bundle "$V2" XFull10Mseq XFull10M8 XFull10M16
```

Chỉ nhận mỗi study một cấu hình full, tâm explicit và một đối chứng seq 1T duy nhất cho cả nhóm.
So SHA nguồn, binary, input, manifest, tâm, cấu hình, môi trường, timer và kết quả. Thiếu baseline,
khác điều kiện hoặc chưa hội tụ: không xuất speedup. Xem CSV stdout, thời gian ms, efficiency dạng tỷ lệ.
Các ngưỡng tài nguyên là điều kiện tối thiểu, không đảm bảo đủ bộ nhớ cho mọi máy.
