# Figure & Evidence Index — K89-DOCS-FINAL-V1

Tất cả 19 biểu đồ đã sinh đều được tạo trực tiếp từ dữ liệu kiểm chứng trong `results/kmeans/verified/` (hoặc fixture thật `data/kmeans/samples/km-known/`). Không có biểu đồ giả lập cho các mục `PENDING`.

| Figure ID | Câu hỏi nghiên cứu | Nguồn | Run / Group | Dataset | Cấu hình | Metric | n hợp lệ | Giới hạn | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| `fig01_methods_r1` | Runtime 14 phương pháp cùng workload | `rocky89-a/official.csv` | `r1` | km-small/medium, sift-100k | P=4, K=8, 2 upd+final | Median compute (ms), min–max | 5 | Không phải hội tụ | GENERATED |
| `fig02_sync_comparison` | Critical/Atomic/Lock vs Reduction | `rocky89-a/official.csv` | `r1` | km-small/medium, sift-100k | P=4, K=8, 2 upd+final | Median compute (ms) | 5 | Không có lock counter | GENERATED |
| `fig03_scaling_runtime` | Runtime theo P (SIFT10M) | `phase-k/checked.csv` | `scale` | SIFT10M | K=8, D=128, 1 upd+final | Median compute (s) ± IQR/2 | 5 | Không phải hội tụ | GENERATED |
| `fig04_scaling_speedup` | Internal speedup theo P | `phase-k/checked.csv` | `scale` | SIFT10M | K=8, D=128, 1 upd+final | $T_1 / T_P$ nội bộ | 5 | Không thay $S_P^{\text{seq}}$ | GENERATED |
| `fig05_scaling_efficiency` | Internal efficiency theo P | `phase-k/checked.csv` | `scale` | SIFT10M | K=8, D=128, 1 upd+final | $S_P^{\text{int}}/P$ (%) | 5 | P=16 thuộc vùng SMT | GENERATED |
| `fig06_scaling_n_p12` | Mở rộng theo N khi hội tụ (P12) | `phase-k/checked.csv` | `full,five,ten` | syn/sift 100K–10M | P=8, K=8, tol=1e-4 | Compute (s) & ms/vòng | 5 | D=32 vs D=128 khác nhau | GENERATED |
| `FIG07` | Quét cô lập riêng chiều D | — | — | — | — | — | — | Chưa có lượt chỉ đổi D | NOT PLOTTED |
| `fig08_k_sweep` | Ảnh hưởng K | `phase-k/checked.csv` | `kgrid` | SIFT100K | P=8, K=4..64, 2 upd+final | Median compute (ms) | 5 | P03 không đơn điệu | GENERATED |
| `fig09_shape_workloads` | Hình dạng đa dạng (lệch/chồng lấn) | `rocky89-b/official.csv` | `shape` | km-d2/d8/d128/imbal/overlap | P=8, 2 upd+final | Median compute (ms) | 5 | Nhiều biến đổi cùng lúc | GENERATED |
| `FIG10` | Timing breakdown rời rạc | — | — | — | — | — | — | Scope timer chồng lấn | NOT PLOTTED |
| `fig12_conv_1m` | Hội tụ đầy đủ 1M | `phase-k/checked.csv` | `full,million` | syn1m, s1m | P=8, K=8, tol=1e-4 | Median compute (s) | 5 | Nhóm đo khác thời điểm | GENERATED |
| `fig13_conv_100k` | Hội tụ đầy đủ 100K | `phase-k/checked.csv` | `full,compare` | syn100, s100 | P=8, K=8, tol=1e-4 | Median compute (s) | 5 | Nhóm đo khác thời điểm | GENERATED |
| `fig14_sse_traces` | Đường cong giảm SSE chuẩn hóa | `traces.csv` + `checked.csv` | `full,five,ten` | syn/sift 100K–10M | P=8, K=8, rep=1 | $\mathrm{SSE}_t / \mathrm{SSE}_1$ | 1 | Chuẩn hóa tương đối | GENERATED |
| `fig15_silhouette_k` | Silhouette & SSE cuối theo K | `silhouette.json` | `full,kconv` | SIFT100K (mẫu 2.048) | seed 89, P12, P=8 | Silhouette & SSE cuối | 1 | Thăm dò 1 seed | GENERATED |
| `fig16_ablation_p12` | Ablation từng yếu tố P12 | `phase-k/checked.csv` | `ablate` | SIFT100K | P=8, 4 upd+final | Compute (ms) & % vs base | 5 | Bỏ pragma vẫn cho autovec | GENERATED |
| `fig17_tile_size` | Ảnh hưởng kích thước tile | `phase-k/checked.csv` | `ablate` | SIFT100K | tile=1..1024 | Compute (ms) ± IQR/2 | 5 | Chênh 32 vs 128 < IQR | GENERATED |
| `fig18_storage_dtype_layout` | Dtype (10M) & layout×backend (1M) | `phase-k/checked.csv` | `storage,layout` | SIFT10M / SIFT1M | P12, P=8, 1 upd+final | Compute+Load / Total | 5 | f16/f32/f64 có finite-scan | GENERATED |
| `fig19_affinity_smt` | Affinity, SMT và IQR | `phase-k/checked.csv` | `affinity` | SIFT100K | P12, 2 upd+final | Median compute (ms) | 10 | Không lặp đỉnh 126ms R6 | GENERATED |
| `fig20_peak_rss` | Bộ nhớ đỉnh RSS | `phase-k/checked.csv` | `full,five,ten,storage` | syn/sift 100K–10M | P12, P=8, K=8 | `ru_maxrss` (MiB/GiB) | 5 | Gồm cả mmap/runtime | GENERATED |
| `FIG21` | Sequential vs Parallel speedup | — | — | — | — | — | — | Chờ `seq` TV2 | PENDING |
| `FIG22` | Random vs K-means++ | — | — | — | — | — | — | Chờ initializer TV2 | PENDING |
| `FIG23` | Dot Product E0 | — | — | — | — | — | — | Chờ merge PR #2 & đo E0 | PENDING |
| `fig24_dispersion_iqr` | Phân tán từng mẫu SIFT10M P12 | `raw.jsonl` | `scale` (hybrid) | SIFT10M | P=1..16, K=8 | Compute (s) từng mẫu | 5 | n=5 chỉ mô tả phân tán | GENERATED |
| `fig_km_known_fixture` | Minh họa K-means bằng fixture thật | `data/kmeans/samples/km-known/` | fixture | km-known | N=4, D=2, K=2 | Tọa độ 2D, SSE=4 | 1 | Minh họa thuật toán | GENERATED |

Metadata máy đọc được: `latex/generated/figure_index.json`.
