# Đối chiếu V1 và benchmark ngày 24/12/2026

TV1 và TV2 cần duyệt các điểm dưới đây trước khi cập nhật bài. Đối chiếu
[FINAL_BENCHMARK.md tại bd6d0c3](https://github.com/lovemom-exe/K-Means-Parallel-/blob/bd6d0c34d3b3a7578e458948066bb71a044bdcc2/docs/FINAL_BENCHMARK.md)
với metrics.tex, các bảng và phần PENDING hiện tại. Chưa thay số.
Hai đợt có giao thức khác nhau, không ghép các dòng để tính speedup.

| Mục | V1 | Bằng chứng mới cần duyệt |
|---|---|---|
| Phạm vi | 289 cấu hình, 1.480 lượt đo | V2 có 361 cấu hình, 1.805 lượt đo, 5 cấu hình không hội tụ, 22 hoãn. SIFT hội tụ bổ sung tính riêng. |
| A1 | PENDING | XDOTfast 100 triệu phần tử, reduction 4T 43,207 ms, 2,1936× so seq, 2,1856× nội bộ |
| Synthetic 100K | 188 vòng, 0,474 s | E4 K=64, 215 vòng, hybrid 8T 2,459 s, 8,0493× so seq |
| SIFT 1M | 497 vòng, 57,097 s | XFull1M 83 vòng, hybrid 8T 12,187 s, 6,5053× |
| SIFT 10M cố định | 1 update và final, 16T 1,656 s, 5,818× nội bộ | XScale10M cố định 2 vòng, 8T 3,820 s, 7,1538× so seq |
| SIFT 10M hội tụ | 377 vòng, 431,964 s | 266 vòng, seq 2.524,956 s, 8T 311,191 s (8,113846×), 16T 492,774 s (5,123965×) |
| E6 và khởi tạo | PENDING | km-small, seed 42–46, random và K-means++ lần lượt 31 và 2 vòng, 9,660 và 2,206 ms, Silhouette 0,5161 và 0,6891 |

Rà lại nhận định về seq, tốc độ chính thức, tình trạng triển khai và kiểm thử
chéo trong slide, báo cáo và ghi chú. Bảng benchmark không tự xác nhận các
test hay tình trạng merge. Không suy kết quả 5M từ các cấu hình hoãn.
