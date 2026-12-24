# Danh sách nội dung PENDING chờ TV2 & tích hợp PR #2

Trạng thái được kiểm chứng read-only tại thời điểm **21/12/2026** trên:
- `main`: commit `6bc26027f4d053e696c4620f74d1b9613f2aff8b` (sau PR #1)
- `origin/feature/sequential-and-dot-product` (PR #2): commit `954f2d86d0377000ef1454e1b051ce8a41e94771`

| ID | Nội dung | Phụ trách | File cần cập nhật | Input / Bằng chứng nghiệm thu | Slide / Chương liên quan | Trạng thái (21/12/2026) |
|---|---|---|---|---|---|---|
| `PENDING-A1-BENCHMARK` | Benchmark E0 cho Dot Product (`seq`, `critical`, `atomic`, `reduction`) | TV2 (+ TV1 review) | `latex/generated/dot_product/`, `01_intro_dotproduct.tex`, Ch. 3 | PR #2 đã merge + raw/summary E0 trên cùng máy Rocky (N=10K/1M/10M, ≥5 mẫu) | Slide 04 / Chương 3 | **Code có trên PR #2** (chưa merge `main`, chưa đo E0) |
| `PENDING-KMEANS-SEQUENTIAL` | Triển khai `run_kmeans(variant="seq")` độc lập (không OpenMP) | TV2 | `src/kmeans/core.cpp`, `02_kmeans_pcam.tex`, Ch. 4 | Output JSON `status=OK`, không gọi OpenMP, qua oracle | Slide 06, 21 / Chương 4, 8 | **PENDING** (trên `main` trả exit 78) |
| `PENDING-RANDOM-INIT` | Khởi tạo `init=random` chính thức theo seed | TV2 | `src/kmeans/`, `02_kmeans_pcam.tex`, Ch. 4 | Tái lập theo seed, qua kiểm thử phân phối/biên | Slide 06, 19 / Chương 4 | **PENDING** |
| `PENDING-KMEANS-PLUSPLUS` | Khởi tạo `init=kmeans++` chính thức | TV2 | `src/kmeans/`, `02_kmeans_pcam.tex`, Ch. 4 | Xác suất $D(x)^2$, tái lập theo seed, qua kiểm thử | Slide 06, 19 / Chương 4 | **PENDING** |
| `PENDING-CROSS-VARIANT-TEST` | Kiểm thử chéo 14 biến thể song song vs `seq` chính thức | TV2 + TV1 | `tests/correctness/` | Tất cả biến thể khớp `seq` trong tolerance cùng tâm đầu | Phụ lục A8 / Chương 8 | **PENDING** (chờ `seq`) |
| `PENDING-OFFICIAL-SPEEDUP` | Speedup chính thức $S_P^{\text{seq}} = T_{\text{seq}} / T_P$ | TV1 + TV2 | `latex/generated/kmeans/`, Slide 21, Ch. 10.4 | Benchmark `seq` và `hybrid` cùng host, cùng binary flags, cùng tâm | Slide 21 / Chương 10 | **PENDING** (cấm dùng P=1 thay `seq`) |
| `PENDING-OFFICIAL-EFFICIENCY` | Parallel efficiency chính thức $E_P^{\text{seq}} = S_P^{\text{seq}} / P$ | TV1 + TV2 | `latex/generated/kmeans/`, Slide 21, Ch. 10.4 | Tính trực tiếp từ $S_P^{\text{seq}}$ đã xác minh | Slide 21 / Chương 10 | **PENDING** |
| `PENDING-E6-CONVERGENCE` | Thí nghiệm E6: Random vs K-means++ (nhiều seed) | TV2 + TV1 | `latex/generated/kmeans/`, Slide 19, Ch. 10.11 | So số vòng, thời gian hội tụ, SSE trên cùng dataset | Slide 19 / Chương 10 | **PENDING** |
| `PENDING-FINAL-AUTHORSHIP` | Xác nhận đóng góp cuối cùng & ký duyệt `CONTRIBUTIONS.md` / `AI_USAGE.md` | TV1 + TV2 | `CONTRIBUTIONS.md`, `AI_USAGE.md` | Hai sinh viên dùng tài khoản Git riêng xác nhận | Phụ lục A9 / Phụ lục B | **PENDING** |
| `PENDING-FINAL-REVIEW` | Rà soát cuối cùng, clean-clone reproducibility & tổng duyệt | TV1 + TV2 | `FINAL_CHECKLIST.md`, `build/*.pdf` | Clone mới tại commit nộp, build lại PASS, không còn warning lớn | Toàn bộ | **PENDING** (25/12 rehearsal) |

## Lệnh cập nhật sau khi TV2 bàn giao

```bash
# 1. Sau khi merge PR #2 và bổ sung kết quả E0 / seq / E6 đã xác minh:
python3 scripts/presentation/audit_results.py
python3 scripts/presentation/generate_figures.py
python3 scripts/presentation/generate_tables.py
python3 scripts/presentation/generate_metrics.py

# 2. Build và kiểm tra lại:
bash scripts/presentation/build_documents.sh
python3 scripts/presentation/validate_documents.py --strict
```

## Ghi chú riêng về PR #2

Nhánh `origin/feature/sequential-and-dot-product` (PR #2) đã triển khai:
- `src/dot_product/core.cpp` (4 biến thể `seq`, `critical`, `atomic`, `reduction`, `run_dot_product`).
- `tests/correctness/test_dot_product.py` (483 dòng test correctness & contract).
- Tài liệu bàn giao H-01.

**Trạng thái chính xác:** *"Đã triển khai trên nhánh phát triển, đang chờ tích hợp và nghiệm thu."*
Không đánh đồng trạng thái feature branch với trạng thái `main`.
