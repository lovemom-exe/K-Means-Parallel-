# Demo offline · 28/12/2026

Dùng Bash tại root, `build-release` đã build và hai fixture trong Git. Chạy lần lượt trong cùng shell.
Không có ước lượng thời lượng từng demo; đây là kiểm tra kết quả, không đo tốc độ trên bốn điểm.

## 1. A1 · dp-known

```bash
python3 scripts/verify_data.py data/dot_product/samples/dp-known/manifest.json data/kmeans/samples/km-known/manifest.json
build-release/dot_product --left data/dot_product/samples/dp-known/left.csv --right data/dot_product/samples/dp-known/right.csv --format csv --n 3 --variant seq --threads 1
```

Hai manifest phải hợp lệ và `result=32`. Nếu lỗi kiểm tra file CSV và chạy `ctest --test-dir build-release -R dot_product_correctness --output-on-failure`.

## 2. A2 · km-known

```bash
d=$(mktemp -d)
printf '0,0\n10,10\n' > "$d/centers.csv"
build-release/kmeans --input data/kmeans/samples/km-known/points.csv --format csv --n 4 --d 2 --k 2 --seed 89 --max-iter 100 --tol 0.0001 --emit-solution yes --variant seq --threads 1 --init random --initial-centers "$d/centers.csv" --centers-format csv
```

Tâm ngoài có ưu tiên hơn `--init random`. Kỳ vọng labels `[0,0,1,1]`, centroids phẳng `[0,1,10,11]`, SSE (`inertia`) 4. Nếu sai, kiểm tra thứ tự tâm và `build-release/sequential_test`.

## 3. Hybrid so với Sequential

```bash
build-release/kmeans --input data/kmeans/samples/km-known/points.csv --format csv --n 4 --d 2 --k 2 --seed 89 --max-iter 100 --tol 0.0001 --emit-solution yes --variant hybrid --threads 4 --init random --initial-centers "$d/centers.csv" --centers-format csv
```

So với demo 2: cùng tâm, labels, SSE và 2 vòng; 4 thread thực. Nếu máy giới hạn luồng, dùng `build-release/compare_kmeans` trên máy đã kiểm thử, không đổi số luồng rồi công bố speedup.

## 4. Random và K-means++

```bash
build-release/kmeans --input data/kmeans/samples/km-known/points.csv --format csv --n 4 --d 2 --k 2 --seed 89 --max-iter 100 --tol 0.0001 --emit-solution yes --variant seq --threads 1 --init random
build-release/kmeans --input data/kmeans/samples/km-known/points.csv --format csv --n 4 --d 2 --k 2 --seed 89 --max-iter 100 --tol 0.0001 --emit-solution yes --variant seq --threads 1 --init kmeans++
```

Không truyền file tâm. Trên Rocky cả hai đạt SSE 4, 2 vòng với seed 89. ID cụm có thể hoán vị. Nếu lỗi chạy `python3 tests/correctness/check_final_cli.py build-release` (27/27, không chấp nhận 78).

## 5. SIFT10M lưu sẵn

Chuẩn bị V2 đã giải nén theo [hướng dẫn](FINAL_BENCHMARK.md), không cần payload SIFT.

```bash
python3 scripts/aggregate_full.py --bundle "$V2" XFull10Mseq XFull10M8 XFull10M16
xdg-open "$V2/figures/sift10m_full_runtime_comparison.pdf"
```

CSV: 266 vòng; speedup compute 8,113846× và 5,123965×. Trình xem GUI **SKIP** trên server.
Không có GUI hoặc thiếu bundle: trình chiếu bảng đã xác minh trong `docs/FINAL_BENCHMARK.md`, nêu rõ là dữ liệu lưu sẵn.
