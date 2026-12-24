# K89-FINAL-INTEGRATION · TV1 · 23/12/2026 ICT

**07 · 24/12:** Clone mặc định theo [README](../README.md); review trên `feature/final-integration`
trước merge. [Phục hồi](FINAL_BENCHMARK.md) tách kiểm tra chỉ đọc, đo tiếp và xuất lại thống kê.
Không dùng HEAD mới để gán lại nguồn cho V2. Slide và LaTeX phát triển riêng.

> Cập nhật 24/12/2026 · 05–06: [V2 và tái lập](FINAL_BENCHMARK.md), [demo](DEMO_RUNBOOK.md).
> CTest hiện có 7 test gồm CLI 27 trường hợp. Kết quả và giới hạn cũ bên dưới là lịch sử.

## Checkpoint 04/04B — thay thế các giới hạn runner bên dưới

Chạy `python3 scripts/check_worker_masks.py build-release/kmeans "$DATA/kmeans/generated/km-medium/points.f64le"` trên Linux trước khi đo. P13 dùng env riêng, bỏ binding xung đột và đặt OMP_PROC_BIND=FALSE. Mặt nạ từng worker 4T/8T trên Rocky đã đổi từ 0,8 sang 0–15. Đây là quyền sử dụng CPU, không chứng minh lịch chạy. OpenMP dùng spread/cores. E1L mở rộng thêm cache_aware, simd và std_thread. So sánh full có trạng thái `max_iter` phải tách khỏi nhóm hội tụ. E6 kiểm tra hash tâm, seed, số vòng, hội tụ và SSE cả replay ngoài timer; silhouette trên mẫu cố định. CV ở dạng tỷ lệ, không phải phần trăm.

Runner kiểm tra RAM và disk trước từng trial, lưu từng dòng kèm fsync. `--resume` với cùng thư mục, build, kế hoạch, file đầu vào và nguồn chỉ bổ sung lượt thiếu của run gián đoạn; không sửa file thành công. Không tự nối khi raw bị hỏng hoặc đã có summary. Lưu lỗi trong failures.jsonl. Không đưa outputs vào Git. Chạy mỗi study bằng `python3 scripts/final_matrix.py --study E0 --build "$BUILD" --data "$DATA" --out "$OUT/E0" --approve` sau khi có clean build. Bằng chứng thực nghiệm sẽ được lưu ngoài Git; không xem số liệu cũ bên dưới là kết quả chính thức mới.

## Lịch sử trước checkpoint 04

> **Checkpoint 03 — chưa phát hành.** Correctness đã qua nhưng E1 chưa đủ điều kiện so sánh P13. `scripts/final_matrix.py:112–114,268–269` truyền cấu hình ghim luồng OpenMP cho cả `std_thread`. Trên Rocky, mặt nạ CPU khi nạp libgomp với `spread/cores` chỉ còn hai CPU logic cùng một lõi. Cần duyệt cách tách môi trường chạy và kiểm tra affinity của worker trước khi xếp hạng. Không có benchmark mới ở checkpoint này.

## Trạng thái sau checkpoint 02

Dispatcher `seq` và hai initializer đã được nối trong `core.cpp` và `parallel/lloyd.cpp`. Các entry point của TV2 và 14 kernel giữ nguyên. CTest 6/6 và CLI 27/27 trên Release, Debug, ASan+UBSan; pilot native trước đây thành công, không phải E6 chính thức. Các đoạn báo BLOCKED, `exit 78` và vị trí dòng bên dưới là lịch sử **trước** thay đổi này. TV2 phụ trách slide/LaTeX.

Trước khi đo, tạo build Release mới từ đúng SHA sạch đã duyệt, kiểm tra đường dẫn nguồn của CMake, flags, hash binary và chạy lại correctness. Runner lưu SHA nguồn và hash tệp nhưng không chứng minh binary thuộc SHA đó. Không thay đổi nguồn, môi trường hoặc dữ liệu trong lúc đo. Cần Linux, `fcntl`, GNU `/usr/bin/time`, đủ dung lượng và RAM. Không có kiểm tra dung lượng tự động hay resume từng trial: giữ nguyên thư mục gián đoạn và chạy lại study với đường dẫn mới. Không tổng hợp run thiếu lượt. `SIFT` dùng `sift-10m-view`; timeout 43.200 giây mỗi trial không phải giới hạn tổng. Không công bố đường dẫn tuyệt đối trong raw logs. Các cột internal trống khi không có mốc 1T cùng variant. Không sử dụng pilot làm speedup chính thức.

## K89-FINAL-INTEGRATION-01 · nhật ký lịch sử

**BLOCKED_BY_HUMAN_CORE_INTEGRATION** — mục tiêu TV1: chức năng 24/12, benchmark 25/12, thuyết trình 28/12. TV2 lo slide/LaTeX. Bản local chưa commit; không tự đổi nguồn thuật toán hoặc lịch sử. CTest không thay thế cổng CLI.

## Kiểm tra mã và điểm TV1 phải xử lý

- HEAD `61a3dc2`, main `0d70cfe`, base `94fe6a0`. `git merge-tree --write-tree origin/main HEAD` bằng HEAD tree `a4ce9000bc94581ce5f5c8cfaeae6ed66283174b`. Chưa merge; cần xin duyệt nếu phải đồng bộ lịch sử hoặc remote đổi. Không suy ra main là tổ tiên TV2.
- `include/group89/core.hpp`, `sequential.hpp`, `parallel.hpp`: cả hai API nhận `const KMeansInput&` và `const KMeansOptions&`, trả optional KMeansResult. Kết quả `nm -C` xác nhận cả ba entry point (kể cả dispatcher) hiện trong Release. CMake dùng chung object kernels giữa binary và đối chiếu. Test standalone có mock `PointStorage::value`, nên không link storage POSIX vào test đó; đối chiếu trực tiếp dùng backend thật.
- **TV1**: `src/kmeans/core.cpp:8–9` chỉ chuyển tiếp nhánh parallel; `seq` luôn nullopt kể cả có tâm. Nối API tuần tự thật ở dispatcher, giữ quy tắc một luồng. `src/kmeans/main.cpp:82–105` đã đọc CSV/f64le/u8bin và tâm tường minh; không đổi nullopt thành OK. Với tâm CSV trên u8bin, truyền `--centers-format csv`.
- **TV1**: `src/kmeans/parallel/lloyd.cpp:11–25` trả nullopt khi thiếu tâm ở dòng 22. Dùng lại `init_random_centers` và `init_kmeans_pp_centers` tại `src/kmeans/sequential/sequential.cpp:344–368`, cùng seed, không sao chép toàn bộ points. Tâm cung cấp ngoài luôn có ưu tiên, không chạy initializer lần hai. Bảo toàn kiểm tra shape/finite, thời gian khởi tạo trong init và compute. Không bỏ guard array_reduction. Soát các nhánh persistent/hybrid sau khi thay. Không chuyển code test thành dispatcher.
- TV2 seq: `sequential.cpp:370–407` validate/copy/init, so sánh nghiêm ngặt ở 324 chọn chỉ số nhỏ nhất khi bằng nhau, giữ tâm cũ cho cụm rỗng, dừng khi max dịch chuyển Euclid ≤ tol (495–496) trừ fixed; gán lại và tính SSE cuối (500–515). Đối chiếu `parallel/common/iteration.hpp`, `parallel/hybrid.cpp`, `parallel/lloyd.cpp:53–107`. Trace dùng nhãn trước lượt gán cuối, không thay SSE cuối bằng phần tử cuối trace. Compute bọc init và final assignment, không bao gồm đọc file. Seq fused không tách riêng thời gian accumulation. Không so tổng các timer con chồng lấn.
- Kiểm tra seed 123 trên fixture ở cả ba format: mỗi initializer gọi hai lần cho cùng byte tâm, nhất quán giữa format. Không giả định seed khác nhau luôn cho tâm khác nhau. Chưa chứng minh phân phối xác suất bằng thống kê.

## Build, test và điều kiện mở cổng

Trong venv từ requirements.txt, tại root, dùng thư mục build mới. Lệnh đã chạy thành công trừ cổng cuối:

```sh
cmake -S . -B build-release -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE="-O3 -DNDEBUG -ffp-contract=off"
cmake --build build-release --parallel 4
ctest --test-dir build-release --output-on-failure
cmake -S . -B build-debug -DCMAKE_BUILD_TYPE=Debug
cmake --build build-debug --parallel 4
ctest --test-dir build-debug --output-on-failure
build-release/sequential_test
build-release/compare_kmeans
python3 tests/correctness/test_dot_product.py --binary build-release/dot_product
python3 tests/correctness/check_parallel.py build-release/kmeans
python3 -m pytest -q -rs tests/infra
python3 tests/correctness/check_final_cli.py build-release
```

Release/Debug/ASan+UBSan 6/6 mỗi build, exit 0. GCC 14.4.1, CMake 3.31.8, OpenMP 4.5, Python 3.12.16. Sanitizer mặc định configure exit 1 do thiếu runtime; dùng hai RPM Rocky 14.4.1-5.el10_3 xác minh chữ ký rồi giải nén riêng, không cài hệ thống. Không kiểm TSan. `sequential_test` từ 10/11 (exit 1, kỳ vọng cũ dòng 535) lên 14/14, gồm K=1,N,0,>N; seed, nguồn tâm, duplicate/zero weight, empty, NaN/Inf, override, giới hạn vòng, tolerance và kết quả cuối. Dot 7/7 và dp-known cả 4 trả 32. Parallel oracle 756 đối chiếu, 45 cấu hình storage và 45 hybrid. Pytest 59 PASS, 6 SKIP vì thiếu raw/checkpoint riêng, không tính SKIP thành PASS.

### Ma trận thực đo correctness

Mỗi ô API so seq 1T với 4T thực, nhãn chính xác, centroid và SSE atol 1e-10 + rtol 1e-9, số vòng và cờ hội tụ giống nhau. `km-known` tâm (0,0)/(10,10): 2 vòng, SSE=4, labels [0,0,1,1], tâm (0,1)/(10,11). Hai ca N=1025 D=3 K=2 dùng tâm xuất từ API thật trước khi truyền chung: random 3 vòng cố định, ++ đến hội tụ. Cột CLI: chạy trực tiếp km-known trên CSV, f64le, u8bin với tâm ngoài, so đáp án tay, không phải seq CLI.

| ID | Variant | known API | random API | ++ API | CLI 3 format |
|---|---|---|---|---|---|
| P01 | `assignment` | PASS | PASS | PASS | PASS |
| P02 | `critical` | PASS | PASS | PASS | PASS |
| P03 | `atomic` | PASS | PASS | PASS | PASS |
| P04 | `lock` | PASS | PASS | PASS | PASS |
| P05 | `local` | PASS | PASS | PASS | PASS |
| P06 | `array_reduction` | PASS | PASS | PASS | PASS |
| P07 | `fused_reduction` | PASS | PASS | PASS | PASS |
| P08 | `persistent` | PASS | PASS | PASS | PASS |
| P09 | `cache_aware` | PASS | PASS | PASS | PASS |
| P10 | `simd` | PASS | PASS | PASS | PASS |
| P11 | `blocked` | PASS | PASS | PASS | PASS |
| P12 | `hybrid` | PASS | PASS | PASS | PASS |
| P13 | `std_thread` | PASS | PASS | PASS | PASS |
| P14 | `tasks` | PASS | PASS | PASS | PASS |

**Cổng CLI riêng: 6 PASS / 21 BLOCKED, exit 78**. 3 format × (seq có tâm + seq/local/hybrid không tâm cho cả random và ++). Sau TV1 sửa phải 27/27, không có exit 78; chạy lại toàn bộ test + pilot-gate. Không sửa test để che lỗi.

## Benchmark — chưa chạy chính thức

Dùng `scripts/final_matrix.py` (mặc định chỉ in kế hoạch). Tận dụng `dataset_index`, `verify_manifest`, `capture`, `validate`, `describe`, `write_csv`. Xuất CSV tâm bằng hai initializer thật qua `export_initial_centers` bên ngoài phép đo. Không dùng tâm P12 1T làm baseline. Đặt DATA trỏ vào thư mục mới; giữ riêng A1 và A2. Lệnh tạo data và pilot (OUT phải mới, ngoài repo, không dùng chung thư mục các run):

```sh
python3 scripts/generate_data.py --config configs/datasets.json --group standard --data-root "$DATA"
python3 scripts/generate_data.py --config configs/datasets.json --group sweeps --data-root "$DATA"
python3 scripts/fetch_all_data.py --small --data-root "$DATA"
python3 scripts/final_matrix.py
python3 scripts/final_matrix.py --data "$DATA" --study pilot-dot --out "$OUT/A1"
python3 scripts/final_matrix.py --data "$DATA" --study pilot-km --out "$OUT/A2"
python3 scripts/final_matrix.py --data "$DATA" --study pilot-gate --out "$OUT/A2-gate"
```

12 manifest cần cho ma trận chính đã xác minh. Pilot A1 dp-small 4 cấu hình, A2 km-small local/hybrid 1/4T 2 vòng 4 cấu hình, mỗi phần 20 lượt hợp lệ + 4 warmup. Không tính speedup seq cho A2 pilot. Pilot-gate dừng do seq exit 78 (runner exit 1), không có CSV thành công. Chưa xác minh end-to-end E6 hay SIFT. Muốn đo chính thức: phải có đồng ý của TV1, nguồn sạch đã commit, rebuild từ đúng SHA, test và gate xanh, không có tải khác. Mỗi lần chỉ chạy một study, thêm `--approve` và `--out` mới; khóa fcntl chỉ bảo vệ giữa các bản runner này. Không chạm Rocky89-A/B, Phase K.

- E0: seq 1T; critical/atomic/reduction 1,2,4,8,16T, 10K/1M/10M. E0XL riêng 100M nếu có dư thời gian (`dp-xlarge`, chưa tạo).
- E1: seq + P01–P14 4/8T trên 10K/100K. E1L 1M: seq/atomic/local/hybrid chỉ là shortlist dự kiến; xem lại E1 trước khi chốt. E2: 100K, 1/2/4/8/16T, cả fixed/đến hội tụ. E3 D=2/8/32/128; E4 K=4/8/16/32/64, giữ cùng điểm km-medium và đổi K yêu cầu, cả hai chế độ.
- E5 balanced/imbalanced/overlapping và Iris; SIFT riêng `sift-10m-view` qua `fetch_all_data.py --only sift-10m` nếu đã phê duyệt. 43.200 s/lượt, 600 vòng tối đa, timeout không phải dự báo. E6 km-small random vs ++ × seed 42–46 × seq/local/hybrid. Không truyền tâm ngoài cho E6; hash là **tâm kỳ vọng** xuất cùng seed, kiểm labels/iterations/SSE với replay ngoài timer, chưa có hash nội bộ CLI. Silhouette lấy mẫu 2.000 dòng seed 89 ngoài timer. Phải kiểm tra lại khi CLI hoạt động.
- Mỗi cấu hình 1 warmup + 5 repetitions; shuffle sau warmup; nonzero/thiếu trace/sai SSE/cờ hội tụ/số vòng/không hội tụ full thì chặn summary. Raw JSONL chứa trace; plan, env và SHA-256, peak RSS GNU time KiB. CSV median/mean/stdev mẫu/IQR/min/max. Compute, total CLI (không serialize) và wall tiến trình (có GNU time) riêng. Speedup Tseq/Tp; efficiency speedup/P; internal Tvariant(1)/Tp chỉ khi có 1T, trường trống nếu thiếu. Không đánh đồng lợi ích kernel với tăng tốc thuần do thread.

## Ngân sách dự kiến — KHÔNG phải thời gian benchmark thực tế

| Study | Cấu hình | Lượt kể cả warmup | Giây, 32 vòng | Giây, 300 vòng (SIFT 600) |
|---|---:|---:|---:|---:|
| E0 | 48 | 288 | 42.6 | 42.6 |
| E0XL | 16 | 96 | 384.5 | 384.5 |
| E1 | 58 | 348 | 14.2 | 14.2 |
| E1L | 7 | 42 | 17.9 | 17.9 |
| E2 | 32 | 192 | 66.3 | 557.2 |
| E3 | 12 | 72 | 3.5 | 3.5 |
| E4 | 30 | 180 | 116.8 | 983.5 |
| E5 | 12 | 72 | 20.8 | 188.6 |
| SIFT | 6 | 36 | 3018.8 | 50647.1 |
| E6 | 30 | 180 | 6.6 | 57.6 |

Ước lượng tuyến tính từ các median total đã đo thử ngày 23/12 trên cùng máy (lần 22:23, không đưa vào kết quả chính thức). Dot theo N; K-means theo N×D×K×(vòng+1), mốc 2 vòng cùng N gần nhất, dùng mức cao nhất đã đo tại N nếu thiếu variant/thread. Thêm 2 ms/lượt. Không mô hình hóa contention, SIMD, I/O lạnh, initializer, silhouette, retry hay khác biệt u8. Kịch bản không phải giới hạn trên. Ma trận chính 229 cấu hình/1.145 đo/1.374 kể warmup, khoảng 4,81–31,09 phút phần chạy, dự trù 1–2 giờ kể kiểm tra và chạy lại. SIFT riêng 0,84–14,07 giờ rất bất định; phải pilot nhỏ hơn trước, tách khỏi đường găng. Dữ liệu chính đã tạo khoảng 672 MiB; dự phòng 2 GiB đĩa + 4 GiB RAM khả dụng cho ma trận chính, 8 GiB đĩa + 8 GiB RAM nếu thêm optional (100M đôi vector khoảng 1,49 GiB, SIFT file 1.280.000.008 byte chưa kể bản nén/cache). Không giữ đồng thời nhiều benchmark. Thứ tự: gate → E0 → E1 → E2 → E1L sau review → E6 → E3/E4/E5 → tùy chọn.

## Theo dõi hiệu năng

Không tối ưu ở phiên này. Đo thời gian chờ barrier và contention atomic theo P; cache-line invalidation/false sharing, băng thông, locality/cache misses; báo cáo vectorizer và SIMD; chi phí tạo thread, reduction/merge, chênh workload từng luồng; so 8/16T để kiểm SMT với affinity cố định. So init với iteration_wall và phân bố số vòng/trace theo từng paired seed. Không kết luận bottleneck từ timing đơn lẻ.
