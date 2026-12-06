# PDF tiếng Việt

Từ root, bật TeX Live theo README rồi chạy `make -C latex check`.
Hai PDF công khai nằm trong `latex/build/slides.pdf` và `latex/build/report.pdf`.
Beamer 16:9 có 13 trang ở Phase A. Từng bài có phần viết tay trong `slides/sections/`
và `report/sections/`. `shared/` chứa thiết lập font Noto và nguồn UCI.

Thiếu tệp sinh tự động, cả hai PDF hiển thị “Chưa có số liệu thực nghiệm”.
Pipeline cập nhật bằng run ID đã chọn trong [README](../README.md).
`update_latex.py` ghi `generated/<algorithm>/{slide,report}.tex` và các bản sao PDF
biểu đồ cho run đó. `--pending` chọn lại văn bản trạng thái cho riêng bài đó.
Pin run ID A1/A2 trong biên bản nộp để tái lập PDF. Mẫu Phase A dùng mã TV1/TV2.
Bổ sung roster trong bản sao offline dành cho giảng viên, ví dụ
`latex/private/roster.local.tex`, rồi biên dịch/giữ PDF theo quy trình nội bộ.
