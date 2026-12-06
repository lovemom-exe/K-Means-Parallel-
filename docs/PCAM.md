# PCAM — draft for human review

Hai sinh viên thiết kế và xác nhận theo code cuối, chưa phải mô tả implementation đã hoàn tất.

| Giai đoạn | A1 Dot Product | A2 K-means |
|---|---|---|
| Partitioning | Dự kiến chia cặp phần tử | Dự kiến chia điểm dữ liệu |
| Communication | Dự kiến tổng hợp partial sums | Dự kiến tổng hợp tổng tọa độ/count và đồng bộ tâm |
| Agglomeration | Dự kiến gom đoạn vector | Dự kiến gom block điểm và vùng nhớ cục bộ |
| Mapping | Dự kiến thread OpenMP | Dự kiến thread OpenMP |

Nhóm bổ sung sơ đồ, phạm vi độc lập/phụ thuộc, chi phí truyền thông/đồng bộ, xử lý race, cân bằng tải, lựa chọn scheduling, bằng chứng code/test và giải thích đánh đổi. TV1/TV2 review: pending.

## Đối chiếu dự kiến để TV1 và TV2 duyệt

| Giai đoạn | Câu hỏi cần trả lời bằng mã và test |
|---|---|
| Partitioning | A1 chia phần tử và A2 chia điểm thế nào khi N không chia hết p? Tâm đọc chung thuộc vòng nào? |
| Communication | A1 đồng bộ phép gộp ở đâu? A2 có biên đồng bộ nào giữa gán, cập nhật và vòng tiếp theo? |
| Agglomeration | Kích thước chunk và bộ nhớ phụ theo p, K, D là bao nhiêu? Phân bố lệch tác động thế nào? |
| Mapping | Scheduling nào được chọn? Số luồng yêu cầu/thực và cách đặt affinity được xác nhận ở đâu? |

Slide A1/A2 và báo cáo có mô tả dự kiến tương ứng. Sau H-03/H-06, cập nhật bảng
bằng đường dẫn mã, test đa luồng, số đo E0/E5 và giới hạn lựa chọn. Người duyệt pending.
