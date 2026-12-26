# THIRD_PARTY — Nguồn và giấy phép

Đối chiếu 06/12/2026 với package cài thực tế, metadata/LICENSE của wheel,
nguồn upstream và trang UCI. Dùng các dependency nguyên bản ở môi trường
local. Repo chứa script/config của nhóm và fixture tự tạo. Wheel, toolchain,
font và dataset UCI tải về được giữ ngoài Git. LICENSE của repo được giữ nguyên.

| Thành phần | Phiên bản hoặc nhận dạng | Giấy phép và nguồn |
|---|---|---|
| GCC/G++ và libgomp | 16.2.1, `libgomp.so.1`, OpenMP 5.2 qua CMake | GCC GPL-3.0-or-later. Libgomp GPL-3.0-or-later với GCC Runtime Library Exception 3.1. [Header upstream](https://github.com/gcc-mirror/gcc/blob/master/libgomp/parallel.c) · [Runtime Exception](https://www.gnu.org/licenses/gcc-exception-3.1.html) |
| CMake/CTest | 4.5.1 | BSD-3-Clause của CMake, thành phần kèm theo theo notice upstream. Đối chiếu `/usr/share/licenses/cmake/LICENSE.rst`. [Nguồn chính thức](https://cmake.org/licensing/) |
| GNU Make | 4.4.1 | GPL-3.0-or-later. [GNU Make](https://www.gnu.org/software/make/) |
| Git | 2.56.1 | GPL-2.0-only, theo COPYING chính thức. [Git](https://git-scm.com/about/free-and-open-source) |
| Python/venv; pip trong venv | 3.14.10; 26.2.2 | PSF-2.0 và thông báo lịch sử của Python; pip MIT. [Python](https://docs.python.org/3.14/license.html) · [pip](https://github.com/pypa/pip/blob/main/LICENSE.txt) |
| uv | 0.13.12, dùng một lần để resolve pin | MIT OR Apache-2.0. `setup.sh` dùng pip trong venv. [uv](https://github.com/astral-sh/uv) |
| NumPy | 2.5.5, generator/verification/stats | BSD-3-Clause; wheel ghi thêm 0BSD, MIT, Zlib và CC0-1.0 cho thành phần đi kèm. [NumPy](https://github.com/numpy/numpy/blob/main/LICENSE.txt) |
| pandas | 3.1.2, nhập dữ liệu UCI | BSD-3-Clause. [pandas](https://github.com/pandas-dev/pandas/blob/main/LICENSE) |
| Matplotlib | 3.11.2, xuất hình | [Giấy phép Matplotlib dựa trên PSF](https://matplotlib.org/stable/project/license.html) và giấy phép cho phần kèm theo, xem LICENSE wheel. |
| scikit-learn | 1.9.1, cài/import thành công | BSD-3-Clause. Dự phòng cho đánh giá ngoại tại; core hiện tại là placeholder. [scikit-learn](https://github.com/scikit-learn/scikit-learn/blob/main/COPYING) |
| ucimlrepo | 0.0.7, cài/import thành công | MIT theo classifier và upstream. Downloader dùng CSV/API UCI trực tiếp để lưu bản raw byte-for-byte. [ucimlrepo](https://github.com/uci-ml-repo/ucimlrepo) |
| psutil | 7.2.2, capture CPU/RAM | BSD-3-Clause. [psutil](https://github.com/giampaolo/psutil/blob/master/LICENSE) |
| pytest | 9.2.0, infra tests | MIT. [pytest](https://github.com/pytest-dev/pytest/blob/main/LICENSE) |
| TeX Live/XeTeX | 2026 / 0.999998 | TeX Live quản lý các package có giấy phép riêng. XeTeX theo CTAN là X11. [TeX Live](https://tug.org/texlive/LICENSE.TL) · [XeTeX](https://ctan.org/pkg/xetex) |
| latexmk | 4.90 | GPL-2.0-or-later theo phần đầu của script upstream cài thực tế. [CTAN](https://ctan.org/pkg/latexmk) |
| Beamer | 3.78 | GPL-2.0-or-later, LPPL 1.3c và GFDL cho các phần theo mô tả của package. [CTAN](https://ctan.org/pkg/beamer) |
| LaTeX/fontspec/booktabs/bookmark/longtable | LaTeX2e 2026-11-01; 2.9h / 1.61803398 / 1.33 / 4.28 | LPPL, kiểm tra notice package theo từng thành phần. [LaTeX](https://ctan.org/pkg/latex-base) · [fontspec](https://ctan.org/pkg/fontspec) · [booktabs](https://ctan.org/pkg/booktabs) · [bookmark](https://ctan.org/pkg/bookmark) · [longtable](https://ctan.org/pkg/longtable) |
| Noto Sans và Noto Serif | Arch `noto-fonts 1:2026.12.01-1`, fontconfig version 132055 | OFL-1.1, đối chiếu `/usr/share/licenses/noto-fonts/LICENSE`. [Noto](https://github.com/notofonts/latin-greek-cyrillic/blob/main/OFL.txt) |

Dependency Python bắc cầu ghi version theo `requirements.txt`. Giấy phép chính
kiểm bằng metadata hoặc LICENSE trong distribution đã cài. Danh mục này không
thay thế notice kèm theo wheel nếu nhóm phân phối lại binary.

| Giấy phép chính | Dependency |
|---|---|
| MPL-2.0 | [certifi](https://pypi.org/project/certifi/) |
| BSD-3-Clause | [cloudpickle](https://pypi.org/project/cloudpickle/), [contourpy](https://pypi.org/project/contourpy/), [cycler](https://pypi.org/project/cycler/), [joblib](https://pypi.org/project/joblib/), [kiwisolver](https://pypi.org/project/kiwisolver/), [python-dateutil](https://pypi.org/project/python-dateutil/), [SciPy](https://pypi.org/project/scipy/), [threadpoolctl](https://pypi.org/project/threadpoolctl/) |
| MIT | [fonttools](https://pypi.org/project/fonttools/), [iniconfig](https://pypi.org/project/iniconfig/), [narwhals](https://pypi.org/project/narwhals/), [pluggy](https://pypi.org/project/pluggy/), [pyparsing](https://pypi.org/project/pyparsing/) |
| BSD-2-Clause | [Pygments](https://pypi.org/project/Pygments/) |
| Apache-2.0 | [tzdata](https://pypi.org/project/tzdata/) |
| Apache-2.0 OR BSD-2-Clause | [packaging](https://pypi.org/project/packaging/) |
| MIT-CMU | [Pillow](https://pypi.org/project/pillow/) |

## Dataset UCI

| Dataset | Tác giả, DOI, giấy phép | Cách dùng |
|---|---|---|
| Iris, ID 53 | R. A. Fisher (1936), [10.24432/C56C76](https://doi.org/10.24432/C56C76), [UCI CC BY 4.0](https://archive.ics.uci.edu/dataset/53/iris) | 150×4, features cast float64 và nhãn tách riêng |
| Pendigits, ID 81 | E. Alpaydin và F. Alimoglu (1996), [10.24432/C5MG6K](https://doi.org/10.24432/C5MG6K), [UCI CC BY 4.0](https://archive.ics.uci.edu/dataset/81/pen-based%2Brecognition%2Bof%2Bhandwritten%2Bdigits) | 10.992×16, features cast float64 và nhãn tách riêng |
| Covertype, ID 31 | J. Blackard (1998), [10.24432/C50K5N](https://doi.org/10.24432/C50K5N), [UCI CC BY 4.0](https://archive.ics.uci.edu/dataset/31/covertype) | 581.012×54, features cast float64 giữ scale và nhãn tách riêng |

Khi chia sẻ dữ liệu, ghi credit, DOI, liên kết đến [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
và nêu thay đổi. Bản Phase A chỉ cung cấp downloader và manifest chứa SHA-256 của tệp raw,
feature và nhãn. [Bằng chứng tải](data/manifests/phase-a.json)

## Theme Beamer HUST

Bundle `latex/HUST_THEME_BEAMER___LATEX_BY_FRC/` do TV1 đưa vào workspace
ngày 07/12/2026. Header của `beamerthemeHUST.sty` ghi phiên bản 2025/12/12 và
credit Habee, FRC – FaMI Rebel Club. File style và các PNG được dùng trực tiếp
cho slide. Khung nội dung `Slide_HUST.tex` đã được thay bằng nội dung nhóm 89.
Chưa tìm thấy notice giấy phép đi kèm hoặc nguồn upstream khớp bundle.
Điều kiện tái phân phối theme và ảnh nhận diện cần TV1 xác nhận.

## BIGANN verification — 12/12/2026

[Official NeurIPS21 dataset table](https://big-ann-benchmarks.com/neurips21.html)
lists BIGANN as uint8, 128 dimensions, L2, [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
Source: https://dl.fbaipublicfiles.com/billion-scale-ann-benchmarks/bigann/base.1B.u8bin
Only the first 10M vectors are requested. [USearch format reference](https://unum-cloud.github.io/USearch/benchmarks.html)
is consulted for context; no USearch code or library is used in K-means.
New parallel implementations are Codex-authored project code, not copied third-party kernels.

## datasets-v1 · 14/12/2026

Synthetic and hand-built examples: Group 89, MIT (repository LICENSE). Iris, Pendigits and Covertype: separate notices under `data/datasets-v1/manifests/`, exact source CSV plus float64 features and separated labels. The descriptors in SIFT10M are the first ten million originals, with only the count header changed; CC0 per the BIGANN listing. No raw photos or re-encoded dtype copies. `NOTICE.txt` is included in each ZIP. Source links apply to data, not an endorsement of the project. The supplied HUST style and images remain offline pending clearance.

## K89-DOCS-01 · 25/12/2026

Chưa xác minh giấy phép cho bộ Habee / FRC ngày 2025/12/12 và ảnh nhận diện.
Bản V1 dùng style gốc và ba nền xanh 16:9 (title, content-hust-thick,
end-empty). Giữ riêng cả bộ, kể cả khi đã staged. Không áp dụng MIT của
repo cho các tệp này. Font Liberation 2.1.5 (SIL OFL 1.1) dùng từ hệ thống,
không phân phối tệp font. Xem [Liberation Fonts](https://github.com/liberation-fonts/liberation-fonts).

## K89-HUST-01 · 26/12/2026 · supersedes offline-only notes above
TV1 confirmed permission to publish the HUST Beamer theme (2025/12/12) by Habee, FRC – FaMI Rebel Club, and its three blue 16:9 backgrounds in this repository. Original assets unchanged. No independent license verification or MIT relicensing. Archive and private roster excluded.
