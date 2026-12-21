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

## Implemented parallel mapping — 12/12/2026 (human review pending)

Partition: row indices (or 256-point blocks/tasks), K independent of P; all threads
read the same centroids until the assignment barrier. Communication: sums/counts
use critical, atomic, cluster locks, compiler reduction or local arrays; update
occurs only after all points finish. Persistent uses single+implicit barriers for
update, trace reset and stopping. Agglomeration: fused local accumulation avoids
an extra point pass; P09 separates worker buffers by cache-line stride. Mapping:
OpenMP schedule(runtime), explicit std::thread quotient/remainder, or taskloop.
Memory: O(N) labels, O(KD) centers, at most O(PKD) scratch, no distance matrix.
SIFT mmap retains uint8 storage and converts individual coordinates to double.

## K89-C · Rocky source review, 13/12/2026 (TV1, human review pending)

| Method | Parallel unit and mechanism | Cost / audit point |
|---|---|---|
| P01 assignment | omp for on N; serial accumulation | serial tail, second pass |
| P02 critical | N, named critical on shared vector | serializes every point |
| P03 atomic | N, count + D atomic updates | contention for popular clusters |
| P04 lock | N, one lock per cluster, RAII | no nested locks; imbalance and lock-line sharing |
| P05 local | two N passes, private K×D, serial merge | record actual accumulation team even if dynamic teams differ |
| P06 array_reduction | N, OpenMP array sections | compiler probe, runtime-private scratch/stack |
| P07 fused_reduction | one N pass, private sums, merge on K | second region; merge included in fused time, not additive |
| P08 persistent | team survives iterations | single update/stop and barriers around trace; serial merge |
| P09 cache_aware | N, aligned/padded per-thread buffers reused | K-way merge; no lock in hot loop |
| P10 simd | N, OpenMP SIMD on D | SIMD reduction order can change near ties |
| P11 blocked | N tiles of 256, all K centers | simple N blocking, not centroid pruning |
| P12 hybrid | 128-row tiles, SIMD over D, fused accumulation, 64-byte aligned reusable scratch | parallel merge by K; handles native u8 and double, decodes non-contiguous rows once per point per assignment; same distance routine for final labels |
| P13 std_thread | contiguous quotient/remainder partition of N | join after each phase, launch overhead incl. trace/final |
| P14 tasks | taskloop grainsize 256; worker-local partials | implicit taskgroup, no task scheduling point while updating partials |

No N×K distance matrix. Trace uses updated centers with previous assignment;
final assignment is recomputed. Phase times can overlap: rank using compute and total,
not their sum with phase fields. Static inspection and timeouts are not proof of race
freedom. TSan returned 66 on the standalone valid OpenMP reduction probe; no clean
OpenMP race verdict. Recheck with an OpenMP-aware detector before claiming one.
