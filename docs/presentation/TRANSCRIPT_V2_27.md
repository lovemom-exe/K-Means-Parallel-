# Nhóm 89 · Lời thuyết trình cho 27 slide V2

**Mục tiêu: 15 phút, chưa tính hỏi đáp.** Đây là mốc tập nói dự kiến, chưa bấm giờ diễn tập. Các dòng trích dẫn là chỉ dẫn, không đọc thành lời. Nếu trình bày một mình, bỏ câu chuyển lời cuối slide 10 và mở slide 11 bằng “Nhóm đã triển khai 14 cách xử lý”.

| Người nói | Slide | Mốc dự kiến | Nội dung |
|---|---|---|---|
| TV2 | 01–10 | 00:00–04:54 | Mở đầu, Dot Product, Lloyd tuần tự |
| TV1 | 11–18 | 04:54–10:02 | 14 biến thể, thí nghiệm E1, chọn P12, PCAM và kiểm thử |
| TV1 | 19–27 | 10:02–14:51 | Kết quả, giới hạn và kết luận |

**Khi tập:** dành khoảng 90 giây cho chuyển trang, chỉ bảng và ngắt câu. Lời nói có 1.952 đơn vị tách bằng khoảng trắng, khoảng 145 đơn vị/phút trong 13 phút 30 giây nói. Đã dành thêm thời lượng tương đối cho mã biến thể và số thập phân. Nếu chậm, ở slide 11 chỉ nêu P01, P04, P07, P10 và P12; giữ đủ thời gian cho slide 23–24.

**Quy ước:** 4T là bốn luồng. Dấu phẩy là dấu thập phân. Với số liệu thời gian, đọc đơn vị trước khi so sánh. Các bảng lấy từ benchmark V2 (`c79b8c4`); mã slide: `latex/slides/sections/compact_v2.tex`. Không dùng số trang của ghi chú V1.

## Slide 01 · Tích vô hướng và K-means song song

> TV2 · 00:00–00:24 · Nhìn lên lớp, rồi chuyển trang.

Kính thưa thầy và các bạn, chúng em là nhóm 89. Hôm nay nhóm xin trình bày hai bài toán: tích vô hướng và phân cụm K-means. Chúng em bắt đầu bằng một câu hỏi: nếu cùng làm một công việc, vì sao có lúc tám luồng lại xong trước mười sáu luồng?

## Slide 02 · Bài toán: chia việc thế nào để không phải chờ nhau?

> TV2 · 00:24–00:51 · Chỉ từ ô trái sang ô phải.

Bên trái, mỗi cặp phần tử có thể nhân độc lập, nhưng cuối cùng tất cả phải cộng vào một tổng. Bên phải, mỗi điểm có thể tự tìm tâm gần nhất, nhưng nhiều điểm lại cùng góp vào một cụm. Cả hai bài đều dễ chia ở bước đầu. Điều khó là gộp kết quả sao cho vừa đúng vừa nhanh.

## Slide 03 · Ba câu hỏi nghiên cứu

> TV2 · 00:51–01:17 · Nhấn vào số nhân vật lý.

Nhóm sẽ lần lượt kiểm tra ba việc. Thứ nhất, nên cộng thẳng vào biến chung hay giữ tổng riêng? Thứ hai, trong K-means, bước nào nên chia theo điểm và bước nào nên chia theo cụm? Cuối cùng, trên máy có tám nhân vật lý và mười sáu luồng logic, tăng số luồng đến đâu thì còn có lợi?

## Slide 04 · Dot Product: từ ba phép nhân đến một tổng

> TV2 · 01:17–01:46 · Theo ba mũi tên xuống số 32.

Với hai vector trên slide, ba tích lần lượt là 4, 10 và 18. Cộng lại ta được 32. Bây giờ giả sử tổng đang là 4. Hai luồng cùng đọc số 4, một luồng cộng 10, luồng kia cộng 18. Nếu chúng lần lượt ghi 14 và 22 thì kết quả cuối chỉ còn 22. Một phép cộng đã bị mất dù từng phép nhân đều đúng.

## Slide 05 · Triển khai: đồng bộ ở đâu?

> TV2 · 01:46–02:18 · Chỉ ba hàng song song.

Bản tuần tự chỉ có một luồng giữ tổng. Với Critical, mỗi lần cộng phải đợi đến lượt vào vùng tới hạn. Atomic thu hẹp phạm vi bảo vệ xuống một phép cập nhật, nhưng các luồng vẫn ghi vào cùng địa chỉ. Reduction làm khác: mỗi luồng cộng phần mình trước, sau đó OpenMP gộp các tổng. Cả bảy kiểm thử tích vô hướng đều đạt. Bây giờ ta mới so thời gian.

## Slide 06 · Dot Product: 4 luồng nhanh nhất với Reduction

> TV2 · 02:18–02:45 · Chỉ thanh ngắn nhất rồi hai thanh dưới.

Với một trăm triệu phần tử, thanh càng ngắn càng tốt. Bản tuần tự mất gần 95 mili giây. Reduction bốn luồng chỉ mất khoảng 43 mili giây, nhanh gấp 2,19 lần. Nhưng nhìn hai thanh cuối, thời gian lại tăng khi dùng tám và mười sáu luồng. Vì vậy, với kích thước này, nhóm chọn bốn luồng cho Reduction.

## Slide 07 · Vì sao bảo vệ từng phép cộng lại tốn thời gian?

> TV2 · 02:45–03:18 · Đổi mốc tuần tự sang XDOTsync.

Ở bảng này, bản tuần tự được đo lại trong thí nghiệm riêng, mất khoảng 96 mili giây. Cùng bốn luồng, Critical mất hơn 4,7 giây, còn Atomic hơn 5 giây. Điểm đáng chú ý là ta chỉ làm một phép nhân trước mỗi lần tranh nhau cập nhật tổng. Nếu thay một tổng bằng nhiều tổng theo cụm, liệu cách cộng riêng có còn hiệu quả? Đó là câu hỏi của phần K-means.

## Slide 08 · K-means: tìm tâm đại diện cho từng nhóm điểm

> TV2 · 03:18–03:49 · Chỉ dấu nhân và các đoạn nét đứt.

Mỗi chấm là một điểm dữ liệu, còn dấu nhân là tâm cụm. Độ dài mỗi đoạn nét đứt là khoảng cách từ một điểm tới tâm được gán. Bình phương các khoảng cách đó rồi cộng lại, ta được SSE. Nhóm muốn giảm tổng này. Khi đã biết các điểm thuộc cụm nào, tâm tốt nhất theo tiêu chí ấy chính là trung bình cộng của các điểm trong cụm.

## Slide 09 · Lloyd tuần tự: một vòng cập nhật diễn ra thế nào?

> TV2 · 03:49–04:23 · Dừng ở bước gán cuối.

Thuật toán Lloyd bắt đầu bằng việc chọn các tâm. Mỗi điểm tìm tâm gần nhất, sau đó mỗi cụm tính lại tâm. Nếu hai tâm cách đều, nhóm chọn tâm có chỉ số nhỏ hơn. Nếu cụm rỗng, nhóm giữ tâm cũ. Ta lặp đến khi tâm dịch chuyển đủ ít hoặc chạm giới hạn số vòng. Vì lần cập nhật cuối có thể làm đổi tâm gần nhất, nhóm gán lại nhãn một lần nữa trước khi tính SSE.

## Slide 10 · Điểm nghẽn: đọc chung an toàn, ghi chung có rủi ro

> TV2 · 04:23–04:54 · TV2 chuyển lời cho TV1.

Ở bước gán, mỗi luồng chỉ đọc tâm và ghi nhãn cho những điểm mình phụ trách. Nhưng nếu hai điểm cùng chọn cụm thứ ba, cả hai luồng sẽ sửa cùng một bộ đếm và cùng dãy tổng tọa độ. Đây chính là tình huống mất cập nhật vừa thấy ở tích vô hướng. Em xin chuyển lời cho bạn cùng nhóm trình bày các cách xử lý và kết quả đo.

## Slide 11 · P01–P14: mỗi biến thể xử lý một vòng Lloyd thế nào?

> TV1 · 04:54–05:57 · TV1 nhận lời. Lần lượt chỉ P01–P07 và P08–P14.

Em xin tiếp tục với 14 cách triển khai. P01 chỉ chia bước gán. P02 dùng một khóa chung, P03 bảo vệ từng phép cộng, còn P04 khóa riêng từng cụm. P05 quét lại dữ liệu để cộng riêng. P06 giao cho OpenMP gộp mảng. P07 cộng ngay khi gán rồi gộp theo cụm. Sang cột phải, P08 giữ nhóm luồng qua nhiều vòng. P09 tái sử dụng bộ đệm căn chỉnh. P10 tính nhiều tọa độ cùng lúc bằng SIMD. P11 chia khối 256 điểm. P12 dùng khối 128 điểm, kết hợp SIMD với cộng riêng. P13 tự chia dải điểm cho luồng C++ và P14 giao các tác vụ cho OpenMP.

## Slide 12 · 14 biến thể: từ khóa chung đến bộ đệm riêng

> TV1 · 05:57–06:31 · So sánh P04 với P07.

Hãy lấy trường hợp phần lớn điểm cùng rơi vào một cụm. Dù P04 có một khóa cho mỗi cụm, các luồng vẫn phải xếp hàng ở khóa của cụm đông nhất. Với P07, mỗi luồng có một bản tổng riêng nên có thể cộng ngay. Đổi lại, ta cần thêm bộ nhớ và phải gộp các bản tổng. Các bảng tiếp theo cho thấy khi nào sự đánh đổi này có lợi.

## Slide 13 · Đo cùng công việc, so với đúng mốc tuần tự

> TV1 · 06:31–07:06 · Nêu đơn vị và điều kiện trước khi đọc bảng.

Nhóm dùng trung vị thời gian tính toán. Mỗi cấu hình chạy một lượt làm nóng không tính vào kết quả, sau đó đo năm lượt. Bộ V2 có 361 cấu hình đã đo, tương ứng 1.805 mẫu hợp lệ. Năm cấu hình chạm trần vòng lặp vẫn có số đo nhưng không được gọi là đã hội tụ. Để so 14 biến thể, trước hết nhóm cố định hai vòng cập nhật và một lượt gán cuối.

## Slide 14 · So sánh 14 biến thể trên 10.000 điểm

> TV1 · 07:06–07:44 · Chỉ P02 bên trái, P10 và P12 bên phải.

Bảng đầu có mười nghìn điểm, 32 chiều và tám cụm. Mốc tuần tự là 4,234 mili giây. Nhìn P02, số luồng tăng từ bốn lên tám nhưng thời gian lại tăng từ khoảng 4 lên gần 7 mili giây. Ngược lại, ở cột tám luồng, P10 mất 1,452 mili giây và P12 chỉ mất 0,849 mili giây. Liệu thứ tự này còn giữ khi số điểm tăng gấp mười?

## Slide 15 · So sánh 14 biến thể trên 100.000 điểm

> TV1 · 07:44–08:25 · Chỉ dòng P12, đối chiếu cùng cột với P10.

Ở một trăm nghìn điểm, bản tuần tự mất hơn 45 mili giây. Với tám luồng, P10 mất 22,452 mili giây, còn P12 mất 9,027 mili giây. Như vậy P12 nhanh gấp khoảng năm lần bản tuần tự. Quan trọng hơn, P12 đứng đầu ở cả hai cỡ dữ liệu, với cả bốn và tám luồng. Đó là lý do nhóm chọn P12 để khảo sát tiếp, chứ chưa kết luận rằng nó luôn nhanh nhất.

## Slide 16 · Thiết kế PCAM: chia theo điểm, gộp theo cụm

> TV1 · 08:25–08:56 · Đi qua bốn ô theo thứ tự P, C, A, M.

Để giải thích thiết kế, em dùng mô hình PCAM. Đầu tiên, chia điểm thành khối, nhưng mỗi điểm vẫn xét đủ các tâm. Về giao tiếp, các luồng đọc chung tâm và đồng bộ trước khi gộp. Về gom việc, ta cộng điểm ngay khi biết nhãn để khỏi đọc lại. Cuối cùng, OpenMP chia khối cho các luồng ở pha gán, rồi chia theo cụm ở pha gộp.

## Slide 17 · Vì sao chọn P12 Hybrid?

> TV1 · 08:56–09:29 · Lần theo một điểm qua bốn khối.

Với P12, một luồng nhận khối 128 điểm. Khi xử lý một điểm, nó dùng SIMD để tính khoảng cách theo nhiều chiều, chọn tâm gần nhất, ghi nhãn rồi cộng vào bộ đệm của mình. Sau khi tất cả hoàn tất, mỗi cụm được giao cho một luồng gộp. Vì chỉ có tám cụm, riêng pha gộp có nhiều nhất tám việc độc lập. Giới hạn này không áp dụng cho toàn bộ thuật toán.

## Slide 18 · Kiểm thử: cùng SSE đã đủ chưa?

> TV1 · 09:29–10:02 · Dùng tay tách hai cặp điểm.

Trước khi đọc các kết quả lớn, nhóm kiểm tra một ví dụ có thể tính tay. Hai điểm đầu có tâm ở không, một. Hai điểm sau có tâm ở mười, mười một. Mỗi điểm cách tâm đúng một đơn vị nên SSE bằng bốn. Nhưng chỉ kiểm tra tổng bằng bốn chưa đủ. Nhóm còn đối chiếu nhãn, tọa độ tâm và điều kiện dừng. Bộ kiểm thử chéo qua API đạt đủ 42 trường hợp.

## Slide 19 · Số chiều và số cụm ảnh hưởng thế nào đến tốc độ?

> TV1 · 10:02–10:38 · Chỉ rõ hai bảng có điều kiện dừng khác nhau.

Bảng trái giữ nguyên hai vòng. Khi tăng từ hai lên 128 chiều, thời gian của P12 tăng từ khoảng 2,1 lên gần 35 mili giây. Thời gian tăng nhưng mức tăng tốc so với tuần tự cũng tăng. Bảng phải lại đo đến hội tụ. Với 64 cụm, P12 nhanh gấp khoảng 8 lần bản tuần tự tương ứng. Vì số vòng có thể thay đổi, hai bảng trả lời hai câu hỏi khác nhau.

## Slide 20 · Số cụm và phân phối đều ảnh hưởng thời gian chạy

> TV1 · 10:38–11:08 · Nhấn vào 300 vòng chưa hội tụ.

Chẳng hạn, với tám cụm, thuật toán mất 97 vòng. Với 64 cụm, con số đó là 215. Như vậy vừa phải xét nhiều tâm hơn trong mỗi vòng, vừa phải chạy nhiều vòng hơn. Ngay cả khi giữ tám cụm, bộ dữ liệu mất cân bằng vẫn chạm trần 300 vòng mà chưa hội tụ. Vì thế nhóm cũng kiểm tra ảnh hưởng của cách chọn tâm ban đầu.

## Slide 21 · K-means++ có bù được chi phí chọn tâm?

> TV1 · 11:08–11:45 · Đọc theo hàng số vòng, sau đó SSE.

K-means++ ưu tiên chọn thêm những điểm cách xa các tâm đã có. Cách này tốn thêm công lúc đầu, nên nhóm ghép cặp năm seed để so với chọn ngẫu nhiên. Trên bộ mười nghìn điểm này, trung vị số vòng giảm từ 31 xuống 2. Thời gian tính giảm từ 9,66 xuống khoảng 2,21 mili giây, đồng thời SSE cũng giảm. Kết quả này ủng hộ K-means++ trên bộ đang xét, không bảo đảm cho mọi dữ liệu.

## Slide 22 · SIFT10M: thêm luồng có còn giúp giảm thời gian?

> TV1 · 11:45–12:24 · Chỉ thanh 1T, 8T rồi 16T.

Bây giờ xét SIFT với mười triệu điểm, mỗi điểm 128 chiều. Ta vẫn chỉ chạy hai vòng để so số luồng. Hybrid một luồng mất 16,279 giây, tám luồng mất 3,820 giây. So với chính Hybrid một luồng, mức tăng tốc là 4,26 lần. So với mã tuần tự riêng, mức tăng tốc là 7,15 lần. Cả hai phép tính đều chia cho 3,820 giây. Chỉ thời gian làm mốc ở tử số thay đổi. Muốn biết chạy xong thực sự mất bao lâu, ta phải đo đến hội tụ.

## Slide 23 · SIFT10M: từ 42 phút xuống 5 phút 11 giây

> TV1 · 12:24–13:01 · Dừng hai giây ở hàng Hybrid 8T.

Đây là kết quả chính của nhóm. Cả ba cấu hình dùng cùng dữ liệu, cùng tệp tâm ban đầu và cùng ngưỡng dừng. Cả ba tự hội tụ sau 266 vòng, với SSE cuối tương đương trong dung sai. Bản tuần tự chạy khoảng 42 phút. Hybrid tám luồng chỉ mất 5 phút 11 giây, nhanh gấp 8,114 lần. Mười sáu luồng mất gần 493 giây. Đây là thời gian đo trực tiếp, không phải nhân kết quả hai vòng lên.

## Slide 24 · Vì sao 16 luồng chậm hơn và hiệu suất 8T vượt 100%?

> TV1 · 13:01–13:34 · Tách điều đo được khỏi giả thuyết.

Vậy vì sao mười sáu luồng chậm hơn? Máy có tám nhân vật lý, và ta vừa thấy pha gộp chỉ có tám cụm. Đây là những điểm cần kiểm tra, nhưng nhóm chưa có số đo để kết luận nguyên nhân chính. Còn hiệu suất trên một trăm phần trăm là do lấy mức tăng tốc so với một bản tuần tự khác rồi chia cho tám. Con số này không phải phần trăm sử dụng CPU.

## Slide 25 · Tổng hợp: chọn cấu hình theo công việc

> TV1 · 13:34–14:01 · Chỉ cột cấu hình thay vì đọc lại từng dòng.

Nếu phải chọn cấu hình ngay trên máy này, với tích vô hướng một trăm triệu phần tử, nhóm chọn Reduction bốn luồng. Với hai bộ SIFT đã đo đến hội tụ, nhóm chọn Hybrid tám luồng. Không nên nối các dòng thành một đường tăng tốc theo kích thước vì số cụm, số chiều và cả số vòng cũng thay đổi.

## Slide 26 · Kết luận: giảm ghi chung trước khi tăng số luồng

> TV1 · 14:01–14:36 · Quay lại câu hỏi mở đầu.

Câu trả lời của nhóm là nên xem các luồng phải chờ nhau ở đâu trước khi tăng số luồng. Với tích vô hướng, ta giữ tổng riêng. Với K-means, ta gán và cộng trong cùng một lượt rồi gộp theo cụm. Trên SIFT mười triệu điểm, cách này giúp tiết kiệm gần 37 phút so với tuần tự. Bước tiếp theo là đo thời gian chờ và băng thông để giải thích rõ hơn chênh lệch giữa tám và mười sáu luồng.

## Slide 27 · Cảm ơn thầy và các bạn!

> TV1 · 14:36–14:51 · Dừng và hướng về giảng viên.

Phần trình bày của nhóm 89 đến đây là hết. Chúng em cảm ơn thầy và các bạn đã lắng nghe. Chúng em xin nhận câu hỏi và góp ý ạ.
