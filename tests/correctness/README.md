# Cổng correctness do TV1 và TV2 thực hiện

Phase A kiểm tra I/O và giao diện. Test thuật toán chờ core sinh viên.
Thống nhất sai số và chính sách trong [DESIGN.md](../../docs/DESIGN.md),
sau đó đăng ký test thật với CTest hoặc pytest.

- TV2 (H-01) đối chiếu `expected_dot` trong bốn manifest `data/dot_product/samples/*`,
  thêm N không chia hết số luồng, dữ liệu lớn, cancellation và biến thể 1/2/4 luồng.
- TV2 (H-02/H-05) dùng `data/kmeans/samples/km-known`, truyền tâm ban đầu
  để đối chiếu kết quả tay, bổ sung K=1, K=N, N<K, tie, điểm trùng, cụm rỗng và chạm max_iter.
- TV1 và TV2 (H-06) đối chiếu baseline với atomic/local trên cùng tâm đầu và dữ liệu;
  so centroid và labels sau khi quy đồng hoán vị, so SSE với dung sai đã ghi.
  Chỉ kiểm tra tính đơn điệu của trace nếu chính sách update bảo đảm điều đó.
- Ghi lệnh, phiên bản OpenMP, kết quả race/deadlock, sai số và rò rỉ theo công cụ phù hợp.
  Ghi rõ giới hạn của TSan với runtime OpenMP đang dùng và phần cần review thủ công.
