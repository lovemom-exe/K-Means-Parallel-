# Dữ liệu dùng chung · Nhóm 89

## datasets-v1 · bộ dữ liệu dùng chung cho TV1 và TV2

`data/datasets-v1/index.json` ghim SHA-256 và số byte của ZIP, từng file và notice. Bốn bộ nhỏ đi theo mã nguồn ở `small/`: dp-small, km-small, Iris, Pendigits. Năm fixture trong `data/*/samples/` luôn có sẵn. Cấu hình xlarge không thuộc đợt chia sẻ này. Mỗi archive độc lập, dưới 2 GiB; không dùng Git LFS. Mã tải không yêu cầu token. Dùng venv theo README, chạy tại root:

```bash
.venv/bin/python scripts/fetch_all_data.py --small
.venv/bin/python scripts/fetch_all_data.py --all
# Chỉ chọn một số bộ; không tải nhóm khác:
.venv/bin/python scripts/fetch_all_data.py --only dp-large km-large sift-10m
# Chỉ nguồn gốc và generator, không phụ thuộc GitHub Release:
.venv/bin/python scripts/fetch_all_data.py --all --source official
# Nếu TV1 gửi thư mục ZIP offline:
.venv/bin/python scripts/fetch_all_data.py --all --assets /path/to/datasets-v1
sha256sum -c data/datasets-v1/PAYLOAD.sha256
.venv/bin/python scripts/verify_data.py data/dot_product/generated/*/manifest.json data/kmeans/generated/*/manifest.json data/kmeans/public/{iris,pendigits,covertype,sift-10k,sift-100k,sift-1m,sift-5m,sift-10m-view}/manifest.json
```

Để kiểm thử đúng GitHub sau khi xuất bản, dùng `--all --source release` trong clone mới. Mặc định `auto`: nếu Release chưa có hoặc mạng không truy cập được thì dùng generator có seed và nguồn UCI/BIGANN. `--source offline` cấm tải; không thay file cục bộ sai checksum. Nếu file có thay đổi, sao lưu rồi chuyển riêng nó ra ngoài trước khi chạy lại. Tệp `.part` trong `data/.datasets-v1-cache/` hỗ trợ tiếp tục theo Range khi server hỗ trợ; nếu server trả 200 thì khởi động lại file tạm. Kiểm SHA-256 cuối trước khi dùng. Cache có thể cần thêm dung lượng trên đĩa.

### Định dạng và kiểm chứng

- Dot Product: hai dãy `left.f64le` và `right.f64le`, mỗi dãy N số double little-endian không header. Dùng cùng `--n` từ manifest. Fixtures CSV nhỏ dùng `--format csv`.
- Synthetic K-means và UCI: `points.f64le`, N hàng, D cột, row-major, không header. `labels.csv` tách riêng; không đưa nhãn vào feature. Nguồn UCI được lưu nguyên CSV. Cột Feature chuyển sang float64, giữ thang đo. Dữ liệu synthetic PCG64 seed 42; pin NumPy như requirements. File đơn lẻ bên ngoài `data/` không được script tự ý ghi đè.
- BIGANN: `data/kmeans/public/sift-10m/points.u8bin` có header hai uint32 little-endian `(10000000,128)` rồi 1.280.000.000 byte u8. Đúng file đã dùng trên Rocky, không phải file 1B đầy đủ. SHA-256 `3f92342f582ebe3aa50751be105791e11894c4caac5b9d3321999457c56b054d`. Các view 10K/100K/1M/5M và 10M-view là symlink tương đối và manifest riêng; dùng `--n` của view, không lấy toàn N từ header. Cần filesystem hỗ trợ symlink. Chỉ dữ liệu uint8 được chia sẻ. Dùng `scripts/convert_storage.py` với `--source`, `--output`, `--n`, `--dtype` và `--layout` để tái tạo raw (u8/u16/f16/f32/f64; aos/soa/aosoa). Không nạp đồng thời nhiều bản lớn.
- Tâm đầu: `results/kmeans/verified/centers/<sha256>.f64le` là ma trận K×D không header, double little-endian. Mỗi cấu hình ghi đường dẫn, hash, N/D/K, seed, tolerance, `max_iter`, fixed/converge trong `cases.json`. Seed 89 và `--init random` là tham số CLI trong các thí nghiệm này, **không** tái sinh ngẫu nhiên tâm. Dùng K hàng đầu cố định, cùng chính xác các byte. Khi bằng khoảng cách chọn chỉ số nhỏ nhất; cụm rỗng giữ tâm; độ dịch Euclid lớn nhất ≤ tol thì dừng nếu không fixed. Luôn gán nhãn cuối. Đạt cap không tự động là hội tụ.
- Synthetic/fixtures do dự án tạo theo MIT. Iris, Pendigits, Covertype: CC BY 4.0, nguồn và DOI trong từng `NOTICE.txt` cùng [THIRD_PARTY.md](THIRD_PARTY.md). BIGANN: CC0 theo bảng NeurIPS 2021; giữ nguyên vector, thay header số hàng. Không đưa dữ liệu riêng vào archive.

### Đối chiếu artifact (SHA-256 cho ZIP, không phải file sau giải nén)

| Archive | Byte | SHA-256 |
|---|---:|---|
| `dp-small.zip` | 162500 | `24b89f781e3ac7e5f91178272c652954c41571b3bc7ec6af6a5ddbccc5062dff` |
| `dp-medium.zip` | 16002511 | `c39c8c71288464b36a9fbd7994b0cbe8ff2a42f15121f49d2cb48cd6de94f52f` |
| `dp-large.zip` | 160002515 | `64f5d339bdd0635b76f00d6845d00cee986dd6fc721944e76eca9320de495c1e` |
| `km-small.zip` | 2582567 | `c5d5169902c24706410b1c23209b66d7d16a6fededf753170d3bf395980ed0e1` |
| `km-medium.zip` | 25802573 | `91189794308839846ceceeba9f52a79b5ce33b8ead16b7b06bea8905d53fc5af` |
| `km-large.zip` | 258002577 | `962afb0af914f7ad08c68fca20d810fceb453f22d0f7e73288bd4f03057f8278` |
| `km-d2.zip` | 1802564 | `f011a6bcdfcb6f1179c547697293100b6cda98093d13c7566b8af470c9f99e43` |
| `km-d8.zip` | 6602564 | `d7a3736354399f6d9bc2b241c9558477d4dd7bbcb6f2da9adbbb624fdaeb157a` |
| `km-d128.zip` | 102602572 | `51920320d8f525675ec217e430e40a885d7be4d3914b9c6d2aca4c2e4bfc7cd0` |
| `km-k4.zip` | 25802567 | `33ef15139afc75493bcb8fc4fde4223070d4d6e0fdb8e068f135316428ffd690` |
| `km-k16.zip` | 25840069 | `b3dd52395739dc4acdc1c3f44e75aa490674374e24ba6898b8a24107bc5d0150` |
| `km-k32.zip` | 25871319 | `ce05215970ea2367a39ad5b528190055c4011ca5d7ffdd30f897006c878d4de1` |
| `km-imbalanced.zip` | 25802576 | `8a659e2a872b067a6e554f8d9d3de3b8aec23ec70304111795fda96bb76c8902` |
| `km-overlapping.zip` | 25802579 | `6bc739c74fd4aee14f772b584e3985b2d2a8054d22285ef26b95d4a5c858790a` |
| `iris.zip` | 13757 | `a24b36ad10a0aa8cc32f4b7e13c12bbb5b14f4cb1ff6f9c8179590d9b55c8f96` |
| `pendigits.zip` | 1971294 | `4e42fead8a28d080093097332e4443be2465fcc38fe164b4b0383eb44f1d5ec6` |
| `covertype.zip` | 327913562 | `bd0bf7cf7ccf9354d300576fba904b23155dc7f43587339d3eb64bd9c494bef0` |
| `sift-10m.zip` | 1280001776 | `a692340ef2cfd3d704b78fd8066d502421739ad361b02392b050c25608f00385` |

`data/datasets-v1/SHA256SUMS` để kiểm tra khi đã có cả thư mục ZIP. `PAYLOAD.sha256` kiểm tra riêng 56 file sau khôi phục từ root. Nội dung sau là mô tả lịch sử, không thay thế chính sách trên.

## Danh mục gốc và ghi chú lịch sử

Primary benchmark: generated data, >=3 sizes for each of the two problems; >=5 valid runs/config. float64 default, seed 42 for generation, 123 for initialization. Exact format/interface as in plan.

| Problem | Small | Medium | Large | XLarge (optional) |
|---|---:|---:|---:|---:|
| A1 Dot Product: elements per vector | 10,000 | 1,000,000 | 10,000,000 | 100,000,000 |
| A2 K-means: N (D=32, K=8) | 10,000 | 100,000 | 1,000,000 | 5,000,000 |

A1 uniform [-1,1], two independent draws; fixtures with known answers. A2 Gaussian balanced, overlapping, imbalanced; balanced is default for size sweep. Large on demand if resources limited, XLarge optional. Record generator version, RNG, distribution, shape, dtype, SHA-256 and input provenance. No big data in Git.

Public K-means dataset sources (official UCI landing pages; use fetch_ucirepo(id=...) or download link on source page):

| Name | ID | N x D | K reference | Source |
|---|---:|---|---:|---|
| Iris | 53 | 150 x 4 | 3 | https://archive.ics.uci.edu/dataset/53/iris |
| Pendigits | 81 | 10992 x 16 | 10 | https://archive.ics.uci.edu/dataset/81/pen-based%2Brecognition%2Bof%2Bhandwritten%2Bdigits |
| Covertype | 31 | 581012 x 54 | 7 | https://archive.ics.uci.edu/dataset/31/covertype |

Install ucimlrepo in venv. Agent creates idempotent downloader using `from ucimlrepo import fetch_ucirepo` and IDs 53,81,31; `dataset.data.features` and `dataset.data.targets` separately. Verify actual shape, availability, license, checksums and nonfinite/missing values; preserve source raw and preprocessing metadata, no labels as features. If fetch fails, use official source download after checking terms, or report blocked; no fabricated data. Do not claim data downloaded before verifying. Use synthetic data for controlled scaling. K is a reference, not guarantee of class recovery.

## Dữ liệu đã kiểm tra trong Phase A

`configs/smoke.json` có 4 fixture A1 và 1 fixture A2 hữu hạn; đáp án tay A1
lưu trong manifest. `configs/datasets.json` có các nhóm `standard`, `sweeps`,
`xlarge`. Ở phiên này đã sinh `standard` và `sweeps`; nhóm `xlarge` để chạy theo nhu cầu.

`scripts/download_datasets.py` dùng API metadata UCI theo ID và tải trực tiếp
CSV chính thức để giữ nguyên byte của nguồn. Cột `Feature` lấy theo metadata
và được cast sang float64. Cột `Target` ghi một tệp riêng. Covertype được giữ
nguyên scale ở Phase A; trước khi so hội tụ giữa dataset, nhóm chốt preprocessing.
NumPy 2.5.5, PCG64, seed 42 đối với dữ liệu sinh; pandas 3.1.2 khi nhập CSV UCI.
Giấy phép của ba dataset là CC BY 4.0, kèm DOI và nguồn trong [THIRD_PARTY.md](THIRD_PARTY.md).

Xem [snapshot manifest](data/manifests/phase-a.json) cho N/D/K, dtype, biến thể,
seed, SHA-256 inputs, CSV nhãn và nguồn raw. Kiểm chứng tệp cục bộ bằng
`scripts/verify_data.py` theo lệnh trong [README.md](README.md).

## SIFT10M prefix workflow — 12/12/2026

Official BIGANN listing: https://big-ann-benchmarks.com/neurips21.html
(uint8, D=128, L2, CC0). Downloader: `python3 scripts/download_sift.py`.
Only bytes 0–1280000007 are requested from base.1B.u8bin; exact HTTP 206,
Content-Range/length and source header [1000000000,128] are mandatory.
The published subset header becomes [10000000,128], size 1280000008 bytes.
SHA-256 records original prefix and rewritten subset; these are local integrity
hashes, not an independently published upstream prefix checksum.
Resume appends to source-prefix.part; reserve 256 MiB disk. No full 1B fallback.
Manifest lists logical 10K/100K/1M/5M/10M views of the same read-only mapping.
Existing UCI/synthetic files are preserved. No CSV 10M or dtype copies by default.
Full source, raw subset and scratch stay under ignored data/kmeans/public/.

Downloader now uses four bounded 1MiB range requests in a sliding window (at most
4MiB payload buffered), ordered append with no holes. `--workers 1` is available.
Each response is independently validated. A resume sidecar pins source identity;
legacy partials require matching source header and last 64KiB before adoption.
This continuity check does not replace a trusted upstream checksum.

### Verified local acquisition — 12/12/2026

SIFT10M download/resume completed, exact size 1280000008 bytes and rewritten
header [10000000,128]. SHA-256 `3f92342f582ebe3aa50751be105791e11894c4caac5b9d3321999457c56b054d`.
All five logical manifests passed `verify_data.py`; idempotent downloader recheck
passed. The real SIFT-100K uint16 AoSoA representation (25,600,000 bytes) passed
chunked readback and matched uint8 pilot SSE through mmap and memory backends.
Other full-scale dtype copies are not generated. No complete storage tournament claimed.
