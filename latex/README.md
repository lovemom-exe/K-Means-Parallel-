# Dựng tài liệu nhóm 89

Chạy từ gốc repo. Bản V1 đã có hình, bảng và số liệu. Không cần Rocky,
SIFT10M, chạy benchmark, Python hay kết nối mạng sau khi cài TeX và font.
**Chưa xác minh quyền phân phối theme FRC.** Chỉ dùng gói offline khi được phép.
GitHub chỉ chứa source của nhóm và hình benchmark. Giữ theme và archive ngoài Git.

## Cài môi trường

Các lệnh cài dưới đây dành cho người quản trị, chưa chạy thử trên bản cài mới.
Arch Linux / Omarchy (hệ thống đã cập nhật đồng bộ)

```sh
sudo pacman -S --needed git make texlive-basic texlive-latex texlive-xetex texlive-latexrecommended texlive-pictures texlive-fontsrecommended ttf-liberation fontconfig poppler python
```

Ubuntu / Debian

```sh
sudo apt update
sudo apt install git make texlive-xetex texlive-latex-recommended texlive-pictures texlive-fonts-recommended fonts-liberation2 fontconfig poppler-utils python3
```

Windows WSL2 dùng Ubuntu. Nếu chưa có, chạy `wsl --install -d Ubuntu` trong
PowerShell với quyền quản trị, khởi động lại nếu được yêu cầu. Trong Ubuntu,
cài theo lệnh trên rồi clone dưới thư mục home Linux. Chạy make trong WSL,
mở thư mục PDF bằng `explorer.exe latex/build`.

TV1 kiểm thử trên Arch với TeX Live 2026 tạm, XeTeX 0.999998, Liberation
2.1.5, Python 3.14.10 và Poppler 26.11.0. Dùng XeLaTeX hai lượt cho slide, ba lượt cho báo cáo để ổn định mục lục, không cần
latexmk, BibTeX, Biber, shell escape hay chuyển SVG. Các gói chính gồm
Beamer, Boadilla, structure, fontspec, amsmath, amssymb, graphicx, booktabs,
array, tabularx, xcolor, PGF/TikZ, geometry, longtable, hyperref và bookmark.

## Dựng và kiểm tra

```sh
make -C latex public        # build/public.pdf, Boadilla không logo
make -C latex report        # build/report.pdf
```

Nếu có quyền dùng gói nội bộ, đặt FRC-offline.tgz ngoài repo rồi giải nén
từ gốc repo. Trên Rocky, đặt gói tại `$HOME/FRC-offline.tgz`. Archive đã chứa
đường dẫn `latex/HUST_THEME_BEAMER___LATEX_BY_FRC/`, gồm style và ba nền.

```sh
tar -xzf "$HOME/FRC-offline.tgz"
test -s latex/HUST_THEME_BEAMER___LATEX_BY_FRC/beamerthemeHUST.sty
make -C latex slides        # build/slides.pdf, HUST xanh 16:9
make -C latex all           # cả ba PDF
make -C latex clean         # dọn đầu ra, giữ generated và private
bash scripts/presentation/build_documents.sh
```

Đầu ra nằm trong `latex/build/`. Script chạy `make -C latex check` và kiểm tra
PDF, log, danh sách hình bằng Python và pdfinfo. `public-slides` tương đương
`public`. Kiểm tra nội dung còn chờ bằng `python3 scripts/presentation/validate_documents.py --strict`
(trả 2 khi còn PENDING). `make -C latex private` cần roster nội bộ trong
`latex/private/roster.local.tex`, xuất vào `latex/private/build/`. Không đưa
roster, PDF đầu ra hoặc theme chưa rõ quyền lên Git.

## Sửa tài liệu

- `latex/slides/main.tex` gọi `hust.tex`. Hai bản dùng chung `slides/sections/`
  và `slides/appendix/`. Sửa nội dung tại đó, giữ thứ tự trong hai wrapper.
- `latex/report/main.tex` nạp `report/sections/`, `report/appendix/` và
  `shared/references_inline.tex`. Đồng bộ mục tham khảo với `shared/references.bib`.
  Font, macro và trạng thái ở `latex/shared/`.
- Thêm ảnh có quyền sử dụng vào `latex/images/`, ghi nguồn và dùng
  `\includegraphics[width=\linewidth]{images/ten-anh.png}`. Đúng cả chữ hoa/thường.
- `latex/generated/kmeans/` chứa metrics.tex, figures (PDF đầu vào và PNG),
  tables và summaries CSV. Macro `\KFig{ten-hinh}` đọc bản PDF. Giữ A1 riêng.
  Chỉ khi nhóm duyệt lại dữ liệu V1 trong `results/kmeans/verified/`, làm trên
  nhánh riêng với NumPy và Matplotlib theo requirements.txt. Chạy lần lượt
  audit_results.py, generate_figures.py, generate_tables.py, generate_metrics.py
  bằng python3 trong scripts/presentation. Các script ghi lại đầu ra, cần
  kiểm tra diff, manifest và nguồn trước khi nhận. Không dùng để thay dữ liệu V2.

## Xử lý lỗi và phối hợp

Xem cuối `latex/build/<tên>-pass1.log` đến `-pass2.log` (báo cáo đến `-pass3.log`) và danh sách INPUT
trong .fls. Kiểm tra `xelatex --version`, `kpsewhich beamer.cls`,
`kpsewhich fontspec.sty`, `kpsewhich tikz.sty`. Cài lại nhóm gói tương ứng
nếu thiếu. Kiểm tra `fc-match "Liberation Sans"` và tương tự cho Serif, Mono.
Noto là dự phòng, có thể đổi ngắt dòng. Thiếu theme thì kiểm tra
`latex/HUST_THEME_BEAMER___LATEX_BY_FRC/beamerthemeHUST.sty` cùng thư mục
`images/` bên cạnh chứa hust-blue-169-{title,content-hust-thick,end-empty}.png.
Thiếu quyền thì dùng public và report. Không tự đổi tên public.pdf thành slides.pdf.

Sau khi nhánh được công bố, TV1 và TV2 dùng tài khoản riêng, thống nhất
phạm vi trong TASKS.md và tránh cùng sửa một tệp. Ví dụ TV2 làm trên nhánh riêng

```sh
git fetch origin
git switch -c docs/tv2-review origin/docs/final-presentation
# Sửa tệp đã nhận rồi kiểm tra
make -C latex public report
git add -p latex/slides/sections latex/report/sections
git diff --cached --stat
git diff --cached --check
git commit -m "docs: review presentation sections"
git push -u origin docs/tv2-review
```

Bổ sung log AI nếu có. TV1 và TV2 cùng duyệt thay đổi trước khi tích hợp.
