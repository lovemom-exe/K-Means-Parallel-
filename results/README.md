# Kho kết quả

Mỗi bài có `<algorithm>/{raw,summary,figures,notes}`, được script tạo khi cần.
Phase A chưa có số đo hợp lệ; chẩn đoán exit 78 được lưu trong `build/phase-a.*/`.
Đường dẫn trên áp dụng tương đối với `--results-root`. Đo chính thức ở checkout sạch
và ghi vào một thư mục ở ngoài checkout; có thể lưu bản chứng cứ đã rà soát vào đây sau khi đo.

Ghi chú do người viết, tại `<algorithm>/notes/<run-id>.md`. Mẫu đầu tệp:

```text
run_id: <run-id>
algorithm: <dot_product hoặc kmeans>
status: DRAFT
reviewer: <TV1 hoặc TV2>

[Câu hỏi, cấu hình, số liệu có nguồn, quan sát, giả thuyết và giới hạn.]
```

Sau khi đọc raw/summary và đối chiếu quan sát, người duyệt đổi trạng thái thành
`REVIEWED` và thay ký hiệu mẫu bằng mã thật. Có thể ghi `reviewer: TV1, TV2`.
Phần dưới dòng trống là văn bản thuần, tách đoạn bằng dòng trống.
