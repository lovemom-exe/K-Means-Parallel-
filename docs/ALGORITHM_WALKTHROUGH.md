# Từ một điểm đến 14 cách song song hóa Lloyd

**Cách đọc:** mở `src/kmeans/parallel/lloyd.cpp:6–107` cạnh tài liệu này. Mọi đường dẫn C++ rút gọn bên dưới đều nằm trong `src/kmeans/parallel/`. Dòng tham chiếu theo bản Phase K. Đừng học thuộc tên P01–P14: hãy trả lời «ai đọc tâm, ai ghi nhãn, ai cộng tổng, khi nào được đổi tâm?».

## 1. Bất biến chung

Điểm $x_i\in\mathbb R^D$, tâm $\mu_c$, nhãn $z_i$. Khi gán nhãn, **mọi luồng đều đọc cùng một phiên bản tâm**:

$$z_i=\operatorname*{argmin}_{0\le c<K}\sum_{j=0}^{D-1}(x_{ij}-\mu_{cj})^2.$$

Không cần căn bậc hai vì căn tăng đơn điệu. Khi bằng nhau theo giá trị tính được, giữ chỉ số nhỏ hơn: duyệt tăng dần, chỉ thay bằng `<` (`common/iteration.hpp:22–35`). Một tọa độ nguyên và centroid double vẫn cho khoảng cách double. Thứ tự cộng khác nhau có thể làm hai giá trị gần bằng không còn bằng nhau theo bit.

Với $n_c=\sum_i [z_i=c]$, $S_c=\sum_{i:z_i=c}x_i$, cập nhật $\mu'_c=S_c/n_c$ nếu $n_c>0$, giữ $\mu_c$ nếu rỗng. Đếm đủ $\sum_c n_c=N$. Độ dịch là $\Delta=\max_c\Vert\mu'_c-\mu_c\Vert_2$, không phải thay đổi tương đối SSE. Xem `lloyd.cpp:52–84` và nhánh riêng `persistent_region.cpp:25–63`.

```text
nhận tâm đầu cố định; kiểm tra kích thước và số hữu hạn
lặp đến giới hạn:
    xóa tổng và số đếm, không xóa tâm
    chia các điểm cho luồng; tìm tâm gần nhất theo tâm cũ
    đưa mỗi điểm đúng một lần vào tổng của nhãn đó
    đồng bộ, gộp tổng; tính tâm mới và độ dịch lớn nhất
    ghi trace trên nhãn vừa có và tâm mới
    nếu không chạy fixed và độ dịch <= tol thì dừng
chạy lại assignment theo tâm cuối; trả nhãn cuối, SSE cuối và nguyên nhân dừng
```

Trace tại vòng $t$ là $\sum_i\|x_i-\mu^{t+1}_{z_i^t}\|^2$. SSE trả về dùng nhãn gần nhất với **tâm cuối**: $\sum_i\min_c\|x_i-\mu_c^{\mathrm{cuối}}\|^2$. Bởi vậy hai số có thể khác. Dừng ở `max_iter` không tự chứng minh hội tụ. `--fixed-iterations yes` luôn chạy đủ vòng; không xếp nó chung hàng với thời gian đến hội tụ.

**Bài tập tay:** trên một trục có các điểm 0, 1, 2 và tâm 0, 2, điểm 1 cách đều, chọn cụm 0. Hãy tự tính tâm mới rồi gán lại. Thêm một tâm trùng tâm 2 để thử trường hợp cụm rỗng. Lần theo `tests/correctness/check_parallel.py`, hàm `oracle`, để đối chiếu. Oracle này dùng kiểm thử, không phải sản phẩm sequential của TV2.

## 2. Bản đồ implementation và pseudocode của từng nhánh

Điểm rẽ: `lloyd.cpp:29–51`. P05 là nhánh mặc định **sau** kiểm tra allowlist. P08 có vòng Lloyd riêng. P12 và P13 có đường gán cuối riêng. Còn lại chia sẻ nhiều phần, nhất là trace và gán cuối. Đây là 14 phương án thi hành cùng thuật toán, không phải 14 thư viện hay 14 đối chứng độc lập về thống kê.

| ID · CLI | Tệp, hàm | Pseudocode và điểm cần bảo vệ |
|---|---|---|
| P01 `assignment` | `assignment.cpp:3–16`, `assignment` | `parallel i: label[i]=nearest(i); serial i: add(i,label[i])`. Không đua ghi tổng nhưng phần đuôi tuần tự và đọc lại điểm. |
| P02 `critical` | `critical.cpp:3–15`, `critical` | `parallel i: c=nearest; critical {add(i,c)}`. Một vùng loại trừ cho tất cả cụm. Khoảng cách vẫn tính ngoài khóa. |
| P03 `atomic` | `atomic.cpp:3–20`, `atomic` | `atomic count[c]++; for j: atomic sum[c,j]+=x[i,j]`. Không khóa cả vector. Không được đọc vector giữa chừng; chỉ đọc sau khi cả đội kết thúc. |
| P04 `lock` | `cluster_lock.cpp:4–26`, `cluster_lock` | `lock[c]; add; unlock[c]`. Mỗi lần chỉ giữ một khóa. Cụm đông vẫn gây hàng đợi. `Locks` quản vòng đời khóa. |
| P05 `local` | `local_reduction.cpp:3–36`, `local_reduction` | `for i: label; for i: local[t,label]+=x; merge t`. Hai lượt, hai vùng song song, dùng số luồng thực của vùng cộng. |
| P06 `array_reduction` | `array_reduction.cpp:3–22`, `array_reduction` | `reduction(+: sums[:KD], counts[:K])`. Runtime gộp theo phần tử; chi phí scratch phụ thuộc runtime. Thiếu khả năng compiler thì không giả vờ dùng P05. |
| P07 `fused_reduction` | `fused_reduction.cpp:3–27`, `fused_reduction` | `parallel i: c=nearest; partial[t,c]+=x; parallel c: merge`. Gán và cộng trong một lượt; vùng merge riêng. |
| P08 `persistent` | `persistent_region.cpp:3–68`, `persistent_region` | `parallel { repeat: private reset; for i; single update; for trace; single publish; break cùng nhau }`. Giữ đội qua các vòng, không bỏ hàng rào phụ thuộc. |
| P09 `cache_aware` | `cache_aware.cpp:4–36`, `cache_aware` | `allocate aligned once; clear; fused i; parallel merge c`. Căn và đệm lát từng luồng. Không có tile/SIMD distance riêng như P12. |
| P10 `simd` | `simd.cpp:3–34`, `simd` | `parallel i; for c: simd reduction j; private accumulate`. SIMD theo chiều D không phải thêm luồng CPU. Phải kiểm tra mã máy, không suy ra độ rộng từ pragma. |
| P11 `blocked` | `blocked.cpp:3–27`, `blocked` | `parallel block 256; for i in block: all K; serial merge`. Chặn theo N, không cắt tỉa centroid, không phải MiniBatch. |
| P12 `hybrid` | `hybrid.cpp:27–137`, `closest`, `visit`, `hybrid` | `parallel tile; typed row; SIMD nearest; fused private; merge by c`. Xem `HYBRID_EXPLAINED.md`. |
| P13 `std_thread` | `std_thread.cpp:4–54`, `std_thread`, `thread_objective` | `chia N/P và phần dư; launch; join; merge`. Không dùng OpenMP để làm thay các vòng chính của P13. Tạo và nối lại đội có chi phí. |
| P14 `tasks` | `tasks.cpp:3–25`, `tasks` | `single tạo taskloop grainsize(256); task lấy ID worker lúc thực thi; merge sau team`. Grainsize là điều khiển chia việc, không khẳng định kích thước mọi task đúng 256. |

## 3. PCAM và chi phí

- **Partition:** chia N vì mỗi nhãn chỉ có một người ghi và đọc cùng bảng tâm. Nếu chỉ chia theo K, khi K nhỏ sẽ thiếu việc và phải gộp các ứng viên gần nhất cho từng điểm.
- **Communication:** đọc chung tâm; gộp $S_c,n_c$; công bố tâm mới và cờ dừng. Không cần truyền cả bảng khoảng cách.
- **Agglomeration:** ghép nhiều điểm thành tile hoặc task, giữ partial theo luồng; tile quá lớn khiến số việc độc lập giảm.
- **Mapping:** OpenMP `schedule(runtime)` hoặc `std::thread` chia tĩnh. Phân biệt chia điểm với merge theo cụm. Đội merge theo K có tối đa K công việc hữu ích.

Một update: gán $\Theta(NKD)$, cộng và trace $\Theta(ND)$, tính tâm $\Theta(KD)$, gộp riêng $\Theta(PKD)$ nếu có partial. Với T vòng còn một lần gán cuối $\Theta(NKD)$. Chỉ phần cân bằng tốt mới gần chia P. P01 còn $\Theta(ND)$ nối tiếp; P02 có tới N lần vào vùng critical; P03 có $N(D+1)$ cập nhật nguyên tử; P04 phụ thuộc độ lệch phân bố. Dữ liệu chiếm $ND$ phần tử theo dtype, nhãn $N$, tâm và tổng $KD$, trace $T$. Bộ đệm riêng thêm $O(PKD)$; P12 thêm $O(PD)$ cho dòng chuyển đổi. Không cấp phát $N\times K$ khoảng cách.

## 4. Bốn chỗ dễ gây race khi sửa

1. P08: hàng rào ở cuối `omp for` bảo vệ trước `single` cập nhật. `single` công bố `trace=0`, `done` và tâm mới trước vòng reduction. Không thêm `nowait` tùy tiện. Mọi luồng phải thấy cùng cờ dừng để không bỏ lại luồng ở barrier.
2. P14: ID trong thân task là ID của worker thực thi, không phải ID của người tạo. Không chèn điểm chuyển task giữa đọc và ghi partial. `taskloop` hiện không dùng `nogroup`; merge sau vùng parallel.
3. P06: các phần mảng reduction phải đúng độ dài và trỏ tới bộ nhớ hợp lệ suốt vùng. Không dùng alias ngoài reduction để ghi ngược lên mảng chung. Kiểm tra kích thước scratch khi K, D, P tăng.
4. P12: không xóa hoặc cấp phát lại bộ đệm đang được luồng khác đọc. Barrier sau vòng tile là điều kiện để merge an toàn. Merge chia theo c, không chia theo t rồi cùng ghi một c.

Đối chiếu thêm: quy tắc `taskloop`, `taskgroup` và `Task Scheduling` của OpenMP. Kiểm thử động chỉ quan sát những lịch đã chạy.

## 5. Bài tập đọc trace để tự kiểm tra

Lấy `build-k89/ten/000/ok-1.json`, đối chiếu SHA-256 của JSON mà marker trỏ tới. Mở `result.inertia_trace`, `iterations`, `converged`, `fixed_iterations` và `inertia`. Với lượt này phải có 377 phần tử, `true`, `false` cho hai cờ theo thứ tự vừa nêu. Trace thứ t đo với nhãn ở bước assignment và tâm sau update. Final SSE dùng lại assignment trên tâm cuối; vì mỗi điểm được quyền chọn lại tâm gần nhất, SSE cuối không lớn hơn giá trị trace cuối ngoài sai số số học. Không biểu diễn final SSE như một lần cập nhật thứ 378.

Ví dụ hai điểm trong một chiều và hai tâm bằng nhau: `<` chọn chỉ số nhỏ khi khoảng cách tính được bằng nhau, nên có thể có cụm rỗng. Việc giữ tâm cũ của cụm rỗng tránh chia cho 0, nhưng không bảo đảm mọi cụm sẽ có điểm. So sánh `common/iteration.hpp:22–35`, `lloyd.cpp:52–84`, `persistent_region.cpp:25–62`, `hybrid.cpp:27–44`. Việc 14 đường thực thi cùng dùng quy tắc này không khiến chúng thành 14 bản sao; phần khác nhau là phân công, lưu scratch, đồng bộ và gộp kết quả.
