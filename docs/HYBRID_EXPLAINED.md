# P12 Hybrid Optimized — diễn giải theo đường đi của một điểm

P12 là **ứng viên**. Không coi việc gộp nhiều kỹ thuật thành bằng chứng từng kỹ thuật đều làm nhanh hơn. Mở `src/kmeans/parallel/hybrid.cpp` cạnh tài liệu. Các dòng tham chiếu theo bản Phase K có cờ đối chứng.

## 1. Khi vào `hybrid(s,false)`

`lloyd.cpp:29–51` chọn phương pháp. `hybrid.cpp:64–85` lấy $D,K$ và khởi tạo đúng một `Scratch` cho mỗi luồng yêu cầu khi chưa có cache. `Scratch::padded` (dòng 7–23) cấp dư rồi căn đầu vùng `sums` và `counts` theo 64 byte. Vector là chủ sở hữu bộ nhớ; không resize sau khi đã lấy con trỏ căn chỉnh. `s.cache_sums` giữ nguyên đối tượng qua các vòng cùng lời gọi. Không mang tổng từ vòng trước sang vòng sau.

Mỗi worker cần xấp xỉ $8KD+8K$ byte cho tổng và đếm trên host này, cộng $8D$ byte đệm dòng và phần dư căn chỉnh. Với $K=8,D=128$, tổng và đếm là 8.256 byte/worker. Bản thân bảng tâm chung là 8.192 byte. Căn 64 byte là lựa chọn của mã, không chứng minh false sharing từng là nút thắt.

## 2. Pseudocode và ownership

```text
nếu chưa có team: cấp scratch riêng theo số luồng yêu cầu
parallel reduction SSE:
    t = id của worker
    nếu đang cập nhật: xóa partial của t
    single: ghi số luồng thực
    for mỗi tile điểm được giao (mặc định 128):
        i chạy từ start đến min(start+tile,N)-1
        row = địa chỉ dòng hoặc decode một lần vào scratch[t].row
        best = 0; min = vô cùng
        với từng tâm c:
            sum = SIMD reduction_j (double(row[j]) - center[c,j])²
            nếu sum < min: cập nhật min, best
        label[i] = best
        nếu final: cộng min vào SSE riêng của luồng
        nếu không: counts[t,best]++, sums[t,best,:] += row
    barrier ngầm cuối for
    nếu không final: for từng c, một worker duy nhất cộng partial[t,c] theo t
ra khỏi vùng parallel, trả tổng SSE nếu final
```

`hybrid.cpp:87–110`: worker lấy số thứ tự trong team đang chạy. `schedule(runtime)` điều phối **tile**, không phải point. `static,4` ở đây là 4 tile/chunk. 128 dòng `uint8` D128 có payload 16.384 byte; không có lệnh nào sao chép toàn tile vào cache hay bảo đảm mọi dòng ở L1. Nếu N nhỏ hơn một tile, chỉ một worker nhận việc gán dù team đủ P.

**Ví dụ đường dữ liệu.** Điểm i thuộc cụm c. Các điểm khác cũng có thể thuộc c, nhưng luồng t chỉ ghi `team[t].counts[c]` và `team[t].sums[c*D+j]`. Không cần atomic trong đoạn nóng. Đến merge (`hybrid.cpp:122–136`), mỗi c được giao cho một worker đọc các lát của tất cả t. Khi $P>K$, một số worker không có c để merge. Không được xóa barrier trước đoạn đọc này.

## 3. Điểm khác P09 và P10

- P09 (`cache_aware.cpp:4–36`) đã có padding, tái dùng partial, gộp song song. Nó gọi `State::nearest`, không dùng cùng kernel khoảng cách hay cùng đường final với P12.
- P10 (`simd.cpp:12–34`) có `omp simd`, nhưng gọi `s.point(i,j)` bên trong vòng khoảng cách, bộ đệm và merge khác. So P10–P12 không cô lập lợi ích SIMD.
- `closest<T>` (`hybrid.cpp:26–44`) biết kiểu con trỏ trước vòng D. `visit<T>` (47–61) nối phép tìm nhãn với cộng dồn, bỏ cập nhật partial trong final. Dòng double đã nằm trong `x.points` hoặc uint8 AoS liên tục có đường trực tiếp. `raw f64` không mặc nhiên đi cùng đường với `f64le`. Storage khác đi qua đệm D phần tử của luồng, không đổi toàn dataset thành double. Trace vẫn dùng `s.point()` trong `lloyd.cpp:72–81`.
- `hybrid(s,true)` đánh giá lại nhãn trên tâm cuối. Như vậy thời gian compute bao gồm cả tác động của đường gán cuối; không nên giải thích toàn bộ chênh lệch bằng tốc độ update.

## 4. Thí nghiệm chỉ đổi một yếu tố

`scripts/phase_k_controls.py:8–35` biên dịch lại riêng `hybrid.cpp`, liên kết với các object native đã tái lập. Bản base có cùng SHA-256 như binary native cũ. Mỗi binary qua oracle trước khi đo. Cờ không có hiệu lực nếu không định nghĩa khi biên dịch. Không dùng chúng để thay hành vi mặc định trong sản phẩm.

| Control | Thay đổi so với base | Phần không được suy diễn |
|---|---|---|
| `nosimd` | Bỏ pragma SIMD của P12 | Trình biên dịch vẫn được tự vector hóa. |
| `unfused` | Ghi nhãn trước, đọc lại theo tile rồi mới cộng partial | Lượt đọc và barrier mới là một phần chi phí của tách pha. |
| `fresh` | Bỏ cache scratch khi vào hàm, kể cả final | Có chi phí giải phóng, cấp phát và khởi tạo. |
| `unaligned` | Dùng địa chỉ gốc của vector, không yêu cầu căn 64 byte cho sums/counts | Vẫn căn tự nhiên và `alignas(64)` trên descriptor. Không cố ép lệch địa chỉ. |
| `serialmerge` | `single` thay `omp for` theo c | Vẫn giữ cùng thứ tự cộng t và đồng bộ sau merge. |
| `notile` | Một điểm mỗi đơn vị, tương đương tile=1 | Compiler có thể đơn giản hóa loop. |
| `generic` | Bỏ đường con trỏ uint8 trực tiếp của vòng gán, decode qua scratch | Không tắt mọi tối ưu bên trong `State::point`. |
| `tile32/64/256/512/1024` | Chỉ thay hằng số tile | Base là 128, không chạy thêm một bản 128 trùng. |

Đọc `PERFORMANCE_ANALYSIS.md` trước khi kết luận. Trên SIFT100K, tín hiệu lớn nhất trong các đối chứng ban đầu là bỏ SIMD. Chênh lệch nhỏ hơn nhiễu không đủ để thay mặc định 128. Với D nhỏ, phí khởi động team và đồng bộ có thể quan trọng hơn vector hóa.

## Đọc P12 cùng số liệu kiểm chứng

1. Theo một điểm ở `hybrid.cpp:94–111`. Với u8 AoS, `visit` nhận thẳng con trỏ. Với f16 hay SoA, dòng được giải mã vào scratch rồi tái dùng cho K tâm. Nhìn vào `closest:27–44`: biến được reduction là tổng bình phương theo chiều, không phải chỉ số tâm. Vòng c vẫn duyệt tăng dần.
2. Tại `visit:47–61`, `final` quyết định có cộng partial hay chỉ lấy khoảng cách và nhãn. Sau vòng tile, mọi worker đã ghi xong partial mới đến `hybrid.cpp:122–136`. Mỗi c do một worker gộp, đọc tất cả worker khác. Khi P>K, phần merge này không thể dùng hiệu quả quá K worker, dù assignment vẫn chia trên N.
3. Với D=128, K=8, riêng các tổng double của một worker chiếm 8 KiB; tại P=8 là 64 KiB, chưa tính số đếm, padding, scratch và nhãn. Khi K=64, riêng các tổng tăng lên 64 KiB/worker. Đây là **kích thước suy từ mã**, không phải số cache miss đo được.
4. Với SIFT100K, bốn update + final, cờ `K89_NO_SIMD` nâng median compute 58,672 → 107,836 ms; ở lượt perf riêng, số lệnh tăng từ khoảng 2,61 lên 5,64 tỷ. Chỉ có thể kết luận về việc bỏ pragma trong build này; compiler vẫn có thể tự vector hóa. Tile 32 không đủ bằng chứng để thay 128. Xem `PERFORMANCE_ANALYSIS.md` §4 và `scripts/phase_k_controls.py:flags`.
5. Khi so với P09 cần tính cả final assignment. `lloyd.cpp` gọi lại `hybrid(s,true)` cho P12, trong khi P09 dùng `nearest` chung. Chênh lệch đo toàn compute vì thế không thể gán riêng cho cách gộp tổng.
