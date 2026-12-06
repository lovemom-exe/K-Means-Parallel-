# Dataset catalog — group 89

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
