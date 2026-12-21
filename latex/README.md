# PDF tiếng Việt

Từ root, bật TeX Live theo README rồi chạy `make -C latex check`.
Hai PDF công khai nằm trong `latex/build/slides.pdf` và `latex/build/report.pdf`.
Beamer của nhóm dùng theme HUST xanh 16:9, hiện có 16 trang. Sửa slide trong
[Slide_HUST.tex](HUST_THEME_BEAMER___LATEX_BY_FRC/Slide_HUST.tex) và
[sections/](HUST_THEME_BEAMER___LATEX_BY_FRC/sections/) cùng thư mục. Tài liệu
gốc của theme ghi credit FRC trong `beamerthemeHUST.sty`.
`slides/main.tex` là điểm vào của Makefile. Dùng `make -C latex slides` để nạp
đúng theme ở máy khác. `report/sections/` dành cho báo cáo, `shared/` chứa font
Noto và nguồn UCI.

Thiếu tệp sinh tự động, cả hai PDF hiển thị “Chưa có số liệu thực nghiệm”.
Pipeline cập nhật bằng run ID đã chọn trong [README](../README.md).
`update_latex.py` ghi `generated/<algorithm>/{slide,report}.tex` và các bản sao PDF
biểu đồ cho run đó. `--pending` chọn lại văn bản trạng thái cho riêng bài đó.
Pin run ID A1/A2 trong biên bản nộp để tái lập PDF. Bản PDF công khai dùng mã TV1/TV2.
## PDF riêng dành cho giảng viên

Danh sách họ tên, STT và MSSV của TV1/TV2 đã được lưu trong tệp nội bộ
`latex/private/roster.local.tex`. Từ root, chạy:

```bash
make -C latex private
```

Trang bìa của `latex/private/build/slides.pdf` và
`latex/private/build/report.pdf` dùng thông tin trong tệp này. Cả thư mục
`latex/private/` được Git bỏ qua. Các target `slides`, `report` và `check`
xuất PDF công khai dùng mã TV1/TV2. Trên máy khác, TV1 cung cấp tệp roster
qua kênh nội bộ nếu cần build bản riêng.

## Bản thảo dữ liệu Rocky · 14/12/2026

Chạy `bash scripts/build_public_docs.sh` từ root với XeLaTeX, Beamer, font Liberation và Poppler. Không cần latexmk. `latex/build/report.pdf` là báo cáo nháp, `public.pdf` là bộ slide Beamer không dùng logo. `slides.pdf` chọn HUST khi có bộ theme TV1 tại máy; clone công khai mặc định dùng nội dung công khai. Không đưa `latex/private`, PDF, ảnh nhận diện hay bộ FRC chưa rõ quyền phân phối lên GitHub. Bảo vệ ngày 26/12/2026. Nội dung A1 chưa có số liệu. Sửa các trang đo trong `slides/sections/rocky.tex`.
