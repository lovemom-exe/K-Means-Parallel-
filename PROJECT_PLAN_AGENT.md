# PROJECT_PLAN — Parallel K-means | Nhóm 89

- Học phần: Lập trình tính toán song song; chủ đề 6: K-means song song.
- Repository: https://github.com/lovemom-exe/K-Means-Parallel-
- Bắt đầu kế hoạch: 06/12/2026 (ICT, UTC+7).
- Mốc TV1 chốt ngày 13/12: hoàn thành nội bộ 24/12/2026; bảo vệ 26/12/2026.
- Nhóm: 2 sinh viên. Dùng mã TV1 và TV2 trong tài liệu giao agent; thông tin định danh đầy đủ giữ ở bản kế hoạch nội bộ, không gửi cho dịch vụ AI công cộng hoặc commit vào repo công khai.
- Trạng thái: Phase A có hạ tầng và bằng chứng ở [RUNBOOK](docs/RUNBOOK.md);
  Phase B/C do TV1/TV2 thực hiện. Phần dưới giữ kế hoạch gốc và lịch dự kiến.
- Repo đã kiểm tra qua GitHub ngày 06/12/2026: public, default branch `main`, chỉ có `LICENSE`, initial commit `8aace17750cbd0d0933c6055a6e245ad21805d7d` ngày 27/10/2026. Phải kiểm tra lại hiện trạng local/remote trước khi sửa; ngày bắt đầu đồ án chưa được xác nhận nên không kết luận đã đáp ứng mốc tạo Git trong hai tuần đầu.

## 0. Chỉ thị bắt buộc cho agent

### Amendment effective 12/12/2026 — explicit authorization

The lead member authorizes Codex to implement Parallel K-means P01–P14,
its storage, tests and benchmark tools on `feature/parallel-kmeans`.
This supersedes the original prohibitions below **only for that scope**.
Dot Product, sequential K-means and official initializers remain teammate-owned.
Use fixed external initial centers until their integration. No replacement baseline.
AI code must be disclosed; student review, understanding, verification and final
responsibility remain mandatory. No autonomous commit/push/merge or sudo.
Updated TV1 milestones: internal completion 24/12/2026; defense 26/12/2026.
The original plan below is retained as history, subject to this amendment.

**Vai trò: Infrastructure / Reproducibility / Documentation Assistant, không phải người thực hiện thuật toán.** Hai sinh viên tự viết code thuật toán, tự lựa chọn phương án tối ưu, đo, kiểm chứng, phân tích và bảo vệ. Agent hỗ trợ setup, tạo khung, sinh dữ liệu, tooling, gợi ý test, giải thích lỗi, phản biện phương án và soạn tài liệu dựa trên bằng chứng. Chỉ thực hiện Phase A (INFRA-00 đến INFRA-07) trong phiên đầu; kết thúc bằng handoff. Phase B/C chỉ thực hiện các tác vụ hỗ trợ khi sinh viên yêu cầu sau này.

- Không viết, hoàn thiện, sửa, refactor hoặc tối ưu kernel Dot Product, Lloyd K-means, bước assignment/update, random/k-means++ initializer, atomic/reduction, SIMD hoặc MPI. Không chèn thuật toán qua script, thư viện có sẵn hay test helper để lách giới hạn. Không dùng AI thay sinh viên làm toàn bộ đồ án.
- Chỉ tạo interface, target build và placeholder báo `NOT_IMPLEMENTED` (exit khác 0, ví dụ 78); không trả kết quả giả, không ghi số 0 giả. Nếu chưa có thuật toán, benchmark thật phải fail rõ ràng hoặc skip có lý do. Không sửa file core do sinh viên đang viết nếu không được cho phép rõ ràng; ngay cả khi được hỏi về core, chỉ giải thích/gợi ý, không tự thực hiện.
- Không sinh số liệu, log, biểu đồ, trích dẫn hoặc nhận xét thực nghiệm giả. Không đánh dấu done nếu chưa kiểm chứng. Không tạo biểu đồ minh họa có thể bị nhầm với kết quả chính thức. Smoke test chỉ chứng minh hạ tầng, không chứng minh K-means đúng hoặc nhanh.
- Không chia sẻ MSSV, tên người khác, email, khóa truy cập, mã nguồn riêng tư hoặc đề chưa công bố lên dịch vụ AI công cộng. Không tải nguyên đề của giảng viên lên agent; sử dụng checklist yêu cầu đã tóm tắt, sau khi người dùng xác nhận được phép. Kiểm tra bí mật và thông tin cá nhân trước mọi commit/push. Không đưa roster vào README, logs, GitHub issues, PDF công khai. Bản trình bày cho thầy có thể bổ sung roster offline.
- Không force push, reset --hard, clean -fd, rewrite history, tự đổi Git identity, giả mạo commit của thành viên, xóa LICENSE, cài gói hệ thống bằng sudo, thay đổi service hoặc cấu hình máy chủ khi chưa được duyệt. Không tự push/merge; báo diff để người dùng kiểm tra. Chỉ commit khi người dùng cho phép; không gán đóng góp của AI thành code tự viết của sinh viên.
- Mỗi thành viên dùng tài khoản Git riêng, commit có ý nghĩa xuyên suốt. Ghi AI_USAGE trước khi kết thúc mỗi phiên; ghi trung thực cả phần bị từ chối hoặc chưa kiểm chứng. Không lưu chain of thought; chỉ lưu prompt/tóm tắt, hành động, bằng chứng và quyết định thực tế.
- Nếu workspace đang dirty, có xung đột, thiếu dependency, thiếu quyền hoặc core chưa sẵn sàng: ghi blocker, không phá dữ liệu hiện có; làm những việc độc lập an toàn rồi handoff.

## 1. Checklist yêu cầu học phần (nguồn: tài liệu giảng viên do nhóm cung cấp)

| ID | Yêu cầu | Bằng chứng cần có |
|---|---|---|
| R01 | Nhóm tối đa 3; bài chung tích vô hướng hai vector | Thành viên; source, test, benchmark Dot Product |
| R02 | Chủ đề riêng: K-means; dữ liệu tổng hợp hoặc công khai phù hợp | Dataset manifest; mô tả bài toán |
| R03 | Thiết kế theo PCAM | docs/PCAM.md; báo cáo, slide |
| R04 | Tuần tự và song song; song song cả gán cụm và cập nhật tâm; xử lý tranh chấp cộng dồn | Core code do sinh viên viết; test; so sánh atomic và local reduction (phương án nhóm đề xuất) |
| R05 | Đo tổng và phạm vi thành phần; phân tích speedup/efficiency | Raw CSV, thống kê, biểu đồ |
| R06 | Khảo sát số điểm, số chiều, số cụm, cách khởi tạo, số tài nguyên; thời gian và chất lượng hội tụ | Ma trận E1–E6, SSE, số vòng lặp |
| R07 | >=3 kích thước dữ liệu, một đủ lớn; >=5 lần chạy mỗi cấu hình; median và độ phân tán (min-max/IQR/SD) | Config, raw runs, summary |
| R08 | Ghi CPU/GPU, core, RAM, OS, compiler, cờ tối ưu và thư viện | env manifest; GPU không dùng ghi N/A |
| R09 | Git tạo trong 2 tuần đầu; commit có ý nghĩa, tài khoản riêng; nguồn/giấy phép thư viện ngoài | Git history, THIRD_PARTY.md |
| R10 | Source, script build/run, tests, dữ liệu mẫu nhỏ hoặc script sinh dữ liệu lớn, README tái lập | Repo và clean-checkout test |
| R11 | Báo cáo PDF/Word, slide, CSV/JSON và script tạo biểu đồ | latex/, results/, scripts/ |
| R12 | AI_USAGE.md/docx, CONTRIBUTIONS.md/docx; hiểu mọi dòng code, kiểm tra race/deadlock/sai số/rò rỉ | Nhật ký, review và test thật |

## 2. Phạm vi kỹ thuật và phân công đề xuất (hai thành viên xác nhận trước khi thực hiện)

- Core: C++17, OpenMP CPU, CMake + CTest; Python 3 với môi trường ảo cho data/benchmark/plot; XeLaTeX + latexmk cho báo cáo và Beamer 16:9 tiếng Việt. Lựa chọn này là đề xuất, không phải ràng buộc của đề.
- V0: K-means tuần tự; V1: song song assignment (đối chứng trung gian, nếu đủ thời gian); V2: assignment + cập nhật tâm với atomic; V3: assignment + thread-local accumulation/reduction. V0, V2, V3 ưu tiên bắt buộc nội bộ; hai initializer Random và K-means++ do sinh viên tự cài. Không bắt buộc SIMD/MPI/CUDA/frontend; chỉ mở rộng nếu đã hoàn thành thực nghiệm chính.
- TV1: đề xuất phụ trách OpenMP atomic, local reduction, PCAM phần mapping/communication, phân tích hiệu năng.
- TV2: đề xuất phụ trách Dot Product tuần tự/song song, K-means tuần tự, initializer, correctness.
- Cả hai: thống nhất API, review chéo, benchmark, kiểm chứng số liệu, phân tích, báo cáo và tập bảo vệ. Không mặc định đây là đóng góp đã thực hiện.
- Agent: chỉ các module hạ tầng và tài liệu trong mục 4; không thay thế phần TV1/TV2.

## 3. Cây thư mục mục tiêu

```text
K-Means-Parallel-/
├── LICENSE                         # giữ nguyên
├── README.md
├── AGENTS.md                       # quy tắc ngắn, trỏ về kế hoạch
├── PROJECT_PLAN_AGENT.md           # bản kế hoạch không có roster
├── AI_USAGE.md                     # nhật ký AI theo yêu cầu thầy
├── CONTRIBUTIONS.md                # đóng góp thực tế theo commit, không tự điền công trạng
├── WORKLOG.md                      # nhật ký kỹ thuật của nhóm và agent
├── THIRD_PARTY.md                  # nguồn, phiên bản, license
├── .gitignore
├── CMakeLists.txt
├── CMakePresets.json              # nếu phù hợp bản CMake
├── requirements.txt              # version đã kiểm tra, không đoán phiên bản cài sẵn
├── configs/
│   ├── smoke.json
│   └── experiments.json           # ma trận dự kiến, chưa có kết quả
├── include/                       # API/kiểu dữ liệu, sinh viên review
├── src/
│   ├── common/                    # CLI, IO, timing scaffolding
│   ├── dot_product/               # HUMAN CORE — placeholder
│   └── kmeans/                    # HUMAN CORE — placeholder
├── tests/
│   ├── infra/                     # kiểm thử generator/schema/parser/build
│   └── correctness/               # đặc tả test, sinh viên viết/duyệt test thuật toán
├── data/
│   ├── dot_product/               # samples/, generated/ (large ignored)
│   └── kmeans/                    # samples/, generated/, public/ (large ignored)
├── scripts/
│   ├── setup.sh                   # kiểm tra và hướng dẫn setup Linux
│   ├── capture_env.py
│   ├── generate_data.py
│   ├── download_datasets.py
│   ├── benchmark.py
│   ├── summarize.py
│   ├── plot_results.py
│   └── update_latex.py
├── results/
│   ├── dot_product/               # raw/, summary/, figures/, notes/
│   └── kmeans/                    # raw/, summary/, figures/, notes/
├── docs/
│   ├── REQUIREMENTS.md
│   ├── DESIGN.md
│   ├── PCAM.md
│   ├── EXPERIMENTS.md
│   ├── RUNBOOK.md
│   ├── HANDOFF.md
│   └── ai_logs/                   # tóm tắt phiên, chỉ dữ liệu đã loại nhạy cảm
└── latex/
    ├── README.md
    ├── Makefile                   # slides, report, clean, check
    ├── shared/                    # preamble, macros, references.bib
    ├── slides/
    │   ├── main.tex
    │   └── sections/
    ├── report/
    │   ├── main.tex
    │   └── sections/
    ├── generated/                 # dot_product/, kmeans/; summary thật
    ├── private/                   # roster.local.tex, PDF riêng; gitignored
    └── build/                     # output local, gitignored
```

Agent được điều chỉnh tên/path để phù hợp repo, phải cập nhật kế hoạch/README và giải thích. Không tạo folder rỗng vô nghĩa; README ngắn hoặc .gitkeep nếu cần. Không ghi đè file kế hoạch hoặc log cũ. Không copy nguyên mã nguồn bên ngoài mà thiếu nguồn/giấy phép.

**Đường dẫn đã chọn trong Phase A.** Tách ma trận E0 và E1–E6 thành
`configs/dot_product.json` và `configs/kmeans.json` để chạy độc lập; cấu hình
sinh input ở `configs/datasets.json`. Nguồn ba bộ UCI đặt trong
`latex/shared/sources.tex` vì hai PDF dùng chung một danh mục ngắn.
Thư mục kết quả và nội dung LaTeX sinh tự động được tạo lúc chạy.
Xem lệnh thực tế trong [README](README.md) và [RUNBOOK](docs/RUNBOOK.md).

## 4. Phase A — nhiệm vụ agent phiên đầu (06–09/12)

| ID | Nhiệm vụ | Nghiệm thu |
|---|---|---|
| INFRA-00 | Audit repo, Git status, OS, compiler, Python, CMake, OpenMP, LaTeX; kiểm tra quyền và tài nguyên; đọc AGENTS.md nếu có | Snapshot thực tế, blocker, danh sách tool đã kiểm tra; không cài global khi chưa duyệt |
| INFRA-01 | Khởi tạo AI_USAGE, WORKLOG, CONTRIBUTIONS, THIRD_PARTY, AGENTS, README; ghi lượt ChatGPT lập kế hoạch từ log người dùng cung cấp và lượt agent thực tế hiện tại | Không trùng entry; log có tool/date/prompt/mục đích/kết quả/phần dùng/chỉnh sửa/kiểm chứng/commit; ghi phần chưa xác minh |
| INFRA-02 | Tạo layout, CMake, CLI scaffolding, interface đề xuất, .gitignore, build presets; giữ LICENSE | CMake configure/build smoke chạy được nếu môi trường đủ; core chưa có phải báo NOT_IMPLEMENTED; không chứa kernel thuật toán |
| INFRA-03 | Setup script idempotent + Python venv, dependency manifest; capture môi trường runtime | Hướng dẫn Rocky Linux và Linux/WSL2; kiểm tra OpenMP bằng chương trình probe đơn giản không phải bài tập; cài hệ thống chỉ sau duyệt; không tuyên bố đã cài nếu chưa chạy |
| INFRA-04 | Dataset generator reproducible, manifest, small samples; test shape/seed/hash/input validation | Sinh mẫu thật, lặp seed cho cùng hash trong môi trường ghi nhận, test pass thật; dữ liệu lớn sinh theo yêu cầu, không commit |
| INFRA-05 | Benchmark runner/validator/summarizer/plot pipeline và config E1–E6; chỉ kiểm thử infra | Khi thiếu core fail/skip đúng; dữ liệu kiểm thử parser đặt riêng, ghi rõ fixture, không vào results hay slide |
| INFRA-06 | LaTeX Beamer + report skeleton tiếng Việt, placeholder có nhãn, pipeline đồng bộ số liệu và notes đã duyệt | Compile cả hai nếu đủ tool; không có dữ liệu thật thì hiển thị “Chưa có số liệu thực nghiệm”; không có đồ thị giả |
| INFRA-07 | Chạy smoke test, review diff, privacy scan, cập nhật README/RUNBOOK/HANDOFF và log | Danh sách file, lệnh thật + exit code, PASS/FAIL/SKIP, blocker, việc sinh viên cần làm; dừng, không tự viết core hoặc push |

### 4.1 Môi trường và lệnh mục tiêu

Ưu tiên phát triển Linux/WSL2; benchmark trên một máy Linux ổn định (có thể chọn máy Rocky Linux riêng nếu được phép). Không trộn kết quả từ các máy để tính speedup. Agent phải nhận diện OS và kiểm tra version thực tế trước. Các lệnh dưới đây là giao diện mục tiêu, chưa được xác nhận đã chạy:

```bash
# Clone chỉ khi chưa có workspace; nếu đã có, không tạo clone lồng nhau.
git clone https://github.com/lovemom-exe/K-Means-Parallel-.git
cd K-Means-Parallel-
git status --short
bash scripts/setup.sh --check
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
ctest --test-dir build --output-on-failure
python scripts/capture_env.py --output results/env.json
python scripts/generate_data.py --config configs/smoke.json
python scripts/benchmark.py --config configs/experiments.json --dry-run
make -C latex slides
make -C latex report
```

Thiết kế `--check` chỉ đọc, `--dry-run` không đo/ghi raw. Agent chỉnh lệnh theo implementation thật, ghi README và log. Nếu LaTeX thiếu gói, báo tên gói/lệnh cài đề xuất, xin duyệt trước khi cài hệ thống. Không giả định `perf`, `latexmk`, OpenMP đã có. Dùng font tiếng Việt có sẵn và ghi tên/version; tài liệu không phụ thuộc font thương mại.

### 4.2 Giao diện giữa infra và core (đề xuất, sinh viên review)

- Executable `dot_product` nhận input vector hoặc N/seed được mô tả rõ, variant sequential/critical/atomic/reduction, threads; `kmeans` nhận dataset, K, variant seq/assignment/atomic/local, threads, init random/kmeans++, seed, max_iter, tol, đường dẫn tâm ban đầu tùy chọn. Không tự cài phần tính toán.
- Điểm dữ liệu là ma trận N x D row-major float64 (đề xuất); CSV mẫu không header với manifest chứa shape/dtype; dữ liệu lớn dùng binary little-endian float64 nếu nhóm thống nhất và có loader đã kiểm tra. `dataset_id` + SHA-256; ground-truth labels nếu có lưu riêng, không cung cấp cho thuật toán phân cụm.
- Contract output machine-readable JSON: schema_version, status, algorithm/variant, N/D/K, init, seed, threads_requested/actual, iterations, converged, inertia, timing (ms: load, init, assignment, accumulation, merge_update, iteration_wall, compute, total), và output labels/centroids/convergence trace nếu bật. Giữ stdout JSON, stderr log. Dot product có result và timing tương ứng; trường không áp dụng là null/absent có schema rõ. Không dùng thời gian thành phần chồng lắp để cộng thành tổng. Không serialize non-finite; báo lỗi rõ.
- Khi core chưa có, trả trạng thái NOT_IMPLEMENTED, exit khác 0. Benchmark không coi là kết quả hợp lệ.
- Chính sách hội tụ, tie-breaking, empty clusters, sai số số học, final assignment/inertia và phép đo phải giống nhau giữa các variant; sinh viên quyết định và ghi docs/DESIGN.md. Dùng khoảng cách Euclidean bình phương cho objective; không yêu cầu lấy căn nếu chỉ so sánh khoảng cách.

### 4.3 Sinh dữ liệu và test đề xuất

Generator dùng RNG với seed cố định, tham số N/D/K, distribution (Gaussian blobs cân bằng, chồng lấn, lệch cụm, uniform), dtype; thêm vector cho Dot Product. Lưu seed, phiên bản generator/dependency, SHA-256, kích thước, phân phối, tham số và source/license vào manifest. Sinh mẫu nhỏ dễ kiểm tra tay và dữ liệu lớn theo config; không mặc định sinh mọi tổ hợp. Dữ liệu công khai theo catalog cập nhật bên dưới; ghi nguồn/giấy phép thực tế.

Test infra: deterministic theo seed trong môi trường được ghi nhận, shape, dữ liệu hữu hạn, invalid args, đọc/ghi đúng, missing results, parser rejects NOT_IMPLEMENTED, summary rejects thiếu reps, LaTeX compile không dữ liệu. Test thuật toán để sinh viên triển khai: dot product biết đáp án/âm/zero/N không chia hết thread; K-means N nhỏ biết cụm, K=1, K=N, N<K không hợp lệ, duplicate points, empty clusters, tie, max_iter, N không chia hết thread, threads 1/2/4, đối chiếu SSE/centroid với tolerance và label permutation; kiểm tra objective không tăng đáng kể theo từng vòng nếu chính sách update bảo đảm điều đó. Review race, deadlock, rò rỉ, sai số; sanitizer/Valgrind khi tương thích, ghi rõ giới hạn (TSan với OpenMP có thể không đáng tin tùy runtime). Không ghi PASS trước khi chạy đúng test.

## 5. Phase B — sinh viên cài thuật toán, 07–18/12

- 07–12/12: TV1/TV2 thống nhất interfaces, tiêu chuẩn dừng và test; hoàn thành Dot Product + sequential K-means + random init; baseline correctness. PCAM: Partitioning theo điểm/vector, Communication chia sẻ tâm và tổng/count; Agglomeration gom chunk thread-local; Mapping lên OpenMP threads; đối chiếu thiết kế với code thật.
- 13–16/12: TV1 cài atomic, thread-local reduction; TV2 cài k-means++ và test; V1 assignment-only nếu có thời gian. So sánh sequential/parallel cùng initial centers, seed và tiêu chuẩn dừng; review chéo. Có thể dùng agent giải thích lỗi hoặc phản biện, log đầy đủ; không nhờ agent code core.
- 17–18/12: correctness gate, pilot benchmark xác định cấu hình đủ lớn, kiểm tra số thread thực tế, xác định hotspot; nhóm tự tinh chỉnh. Không đo chính thức trước khi code/test ổn định.


### 5.1. Dataset catalog và chuẩn bị dữ liệu — cập nhật 06/12/2026

Danh mục này chốt phạm vi INFRA-04 cho cả A1 (Dot Product) và A2 (K-means). Tối thiểu ba kích thước cho mỗi bài, không phải ba bộ dữ liệu công khai bắt buộc. Các giá trị dưới đây là cấu hình đề xuất, không phải số liệu đo. Dùng float64 little-endian row-major mặc định để đồng nhất contract hiện có; float32 chỉ là thí nghiệm riêng nếu được sinh viên duyệt. Seed dữ liệu 42, seed khởi tạo 123.

| ID | N | D | K | Phạm vi |
|---|---:|---:|---:|---|
| KM-Small | 10000 | 32 | 8 | bắt buộc |
| KM-Medium | 100000 | 32 | 8 | bắt buộc |
| KM-Large | 1000000 | 32 | 8 | bắt buộc |
| KM-XLarge | 5000000 | 32 | 8 | tùy pilot |
| DP-Small | 10000 | — | — | bắt buộc |
| DP-Medium | 1000000 | — | — | bắt buộc |
| DP-Large | 10000000 | — | — | bắt buộc |
| DP-XLarge | 100000000 | — | — | tùy pilot |

- K-means synthetic: Gaussian blobs cân bằng, chồng lấn (điều chỉnh độ phân tán hoặc khoảng cách tâm), lệch cụm (ví dụ một cụm 80%, phần còn lại chia đều); uniform tùy chọn. Giữ D, K, distribution, seed cố định khi khảo sát N. Ghi phân bố cụ thể, tham số generator và hash; không coi seed đơn lẻ là đủ để tái lập xuyên phiên bản.
- Dot Product: hai vector float64 cùng N, RNG uniform [-1,1], seed 42, hai lần lấy mẫu độc lập từ cùng RNG. Fixture kiểm tay: [1,2,3]·[4,5,6]=32; [-1,2,-3]·[4,-5,6]=-32; zero và vector trực giao. Không viết kernel tính tích vô hướng trong agent tooling.
- Dữ liệu thực K-means (tải nếu kết nối được; không thay thế benchmark synthetic):

| ID | N | D | K tham khảo | Nguồn |
|---|---:|---:|---:|---|
| iris | 150 | 4 | 3 | https://archive.ics.uci.edu/dataset/53/iris |
| pendigits | 10992 | 16 | 10 | https://archive.ics.uci.edu/dataset/81/pen-based+recognition+of+handwritten+digits |
| covertype | 581012 | 54 | 7 | https://archive.ics.uci.edu/dataset/31/covertype |

- Tải qua Python `ucimlrepo.fetch_ucirepo(id=53/81/31)` trong venv hoặc nguồn UCI chính thức; xác minh shape, missing/nonfinite, dtype, hash, nguồn và giấy phép thực tế. Covertype có 10 biến định lượng, 44 biến nhị phân; giữ bản raw, nếu chuẩn hóa thì ghi rõ chính sách (đề xuất standardize 10 biến định lượng, giữ nhị phân), lưu metadata và hash bản xử lý. Với Iris/Pendigits cân nhắc chuẩn hóa đặc trưng và ghi phương pháp. Nhãn thực để riêng, chỉ dùng đánh giá ngoại tại tùy chọn (ARI/NMI), không đưa vào đầu vào clustering. K tham khảo không phải bảo đảm cụm khớp lớp. Không so trực tiếp SSE tuyệt đối qua các dataset khác scale/D.
- Tách `data/dot_product/{samples,generated}` và `data/kmeans/{samples,generated,public}`; tách `results/{dot_product,kmeans}/{raw,summary,figures,notes}` và `latex/generated/{dot_product,kmeans}`; giữ build targets độc lập, config riêng hoặc trường algorithm rõ ràng. Cập nhật README và config E0–E6 theo catalog này. `scripts/download_datasets.py` hoặc CLI tương đương có manifest, idempotent, xác minh lỗi tải; không giả lập dữ liệu tải thất bại.
- Tối 06/12: ưu tiên scaffolding, venv, tải ba bộ public nếu có mạng, sinh fixture và Small/Medium cho cả hai; sinh Large nếu đủ RAM/disk và thời gian, XLarge on-demand. Dữ liệu lớn không commit. Ma trận KM-Large float64 chiếm 256 MB; KM-XLarge 1.28 GB; DP-Large 160 MB; DP-XLarge 1.6 GB, chưa tính bộ nhớ phụ. Không chạy benchmark chính thức khi core NOT_IMPLEMENTED. Kiểm tra shape/hash/seed/size bằng lệnh thật; ghi PASS/FAIL/SKIP và log AI.
- Git: commit generator/download scripts, manifest không chứa đường dẫn cá nhân, config, fixture nhỏ được phép phân phối, README và .gitignore; không commit venv, build, cache, raw dataset lớn, MSSV hoặc secret. Ghi nguồn/copyright/license trong THIRD_PARTY.md. Nếu không tải được, ghi blocker và lệnh tái lập; không tự khai đã tải. Người dùng review và tự commit/push.

## 6. Phase C — thực nghiệm và báo cáo, 19–26/12

### 6.1 Ma trận thực nghiệm đề xuất (thông số dự kiến, chỉnh sau pilot)

Baseline N=100,000 hoặc 1,000,000 sau pilot; D=32, K=8, init random, max_iter=100, tol=1e-4 (định nghĩa tol do nhóm chốt), data seed=42, init seed=123; `seq` chạy 1 thread. p mặc định 1/2/4/8/16 nếu máy hỗ trợ, thêm 1 thread cho các variant OpenMP để đo overhead. Không dùng 16 threads nếu máy không có đủ logical cores; ghi số nhân vật lý/logical thật. Mỗi cấu hình >=5 lần đo hợp lệ, warmup không tính. Không chạy mọi tích Descartes; thay một nhóm biến mỗi lần, dedup cấu hình trùng.

| ID | Biến khảo sát | Cấu hình / so sánh |
|---|---|---|
| E0 | Dot Product | N=10K, 1M, 10M; tùy pilot 100M; seq/critical/atomic/reduction, p; >=5 lần |
| E1 | N, scaling | 10K, 100K, 1M; tùy pilot thêm 5M; seq/atomic/local, p=1,2,4,8,16 hợp lệ |
| E2 | Strong scaling | N đủ lớn cố định; seq/atomic/local; p như trên; phân tích 8 core vật lý vs SMT nếu đúng máy |
| E3 | D | 2, 8, 32, 128; giữ N,K; seq/local (atomic nếu còn thời gian) |
| E4 | K | 4, 8, 16, 32; giữ N,D; seq/atomic/local; đánh giá overhead cập nhật |
| E5 | Tranh chấp | Gaussian cân bằng vs lệch cụm; atomic/local; cùng dữ liệu cho mỗi so sánh; thời gian accumulation/merge |
| E6 | Khởi tạo và hội tụ | Random vs K-means++; 5 seed ghép cặp trở lên; mỗi seed/config >=5 lần đo nếu dùng để so thời gian; iterations, final SSE, init time, convergence trace; ít nhất seq/local |

N đủ lớn được chọn dựa trên thời gian đủ vượt overhead timer, RAM, thời lượng thực nghiệm và pilot thật; nếu 1M chưa đủ, tăng N/D phù hợp rồi ghi lý do. Không giả định speedup sẽ tăng tuyến tính. Với so sánh khác N/D/K, không dùng SSE tuyệt đối giữa các dataset để kết luận chất lượng; có thể báo SSE/N, ghi rõ vẫn phụ thuộc scale/shape.

### 6.2 Protocol đo

- Build Release, cùng compiler/flags/precision, cùng code revision cho baseline và parallel; ghi OpenMP runtime, số core/thread, RAM, OS/kernel, compiler, library versions, affinity/OMP_PROC_BIND/OMP_PLACES/OMP_DYNAMIC, tình trạng tải máy và power policy nếu đọc được. Không thay đổi service/power config trái phép. Không benchmark nhiều cấu hình đồng thời. Ghi thời gian UTC+7, host alias không tiết lộ định danh nhạy cảm.
- Cùng dataset hash, initial centers (hoặc seed + xác minh hash tâm), K, tol, max_iter, tiêu chuẩn dừng, empty-cluster policy và timing scope; nếu iteration khác thì báo và không che sai khác. Phân biệt compute wall time và end-to-end wall time; tách I/O/init/assignment/accumulation/merge-update theo khả năng đo; không dùng tổng CPU time thay wall time.
- Chạy warmup riêng, >=5 valid repetitions; xen kẽ/thứ tự chạy có seed nếu thực tế phù hợp để hạn chế drift. Ghi cả lỗi/timeouts/outliers; không xóa số liệu để làm đẹp. Rerun với ID mới, không overwrite; loại run chỉ theo tiêu chí định trước và ghi lý do. Không dùng benchmark CI/shared runner làm số chính thức.
- `Speedup(p)=median(T_seq)/median(T_p)` và `Efficiency(p)=Speedup(p)/p*100%` với p là số thread thực tế; cùng scope, dataset, init, host, build và tiêu chuẩn dừng. Báo median, min/max, IQR (quy ước percentile cố định), số valid/failed; không lấy trung bình speedup tùy tiện. Nếu missing baseline hoặc invalid time, kết quả NA, không điền 0. Có thể dùng throughput N / compute_seconds và RAM nếu có đo đúng.
- Chất lượng hội tụ: SSE/inertia = tổng khoảng cách bình phương điểm tới tâm cụm được gán, số iterations, converged, trace theo iteration (nếu đo trace ảnh hưởng timing, chạy riêng và ghi rõ). Đối chiếu tolerance và label permutation khi cần. Không tuyên bố cluster quality tốt hơn chỉ vì chạy nhanh hơn. Nhận xét phải có số liệu nguồn và điều kiện đo.

### 6.3 Lưu bằng chứng và tự động cập nhật LaTeX

```text
Sinh viên hoàn thành core + test
  -> benchmark.py (run ID, stdout/stderr, metadata, raw rows)
  -> results/<algorithm>/raw/<run_id>/ [runs.csv, env.json, config.json, manifest.json, logs/]
  -> summarize.py -> results/<algorithm>/summary/<run_id>/ [summary.csv, summary.json]
  -> plot_results.py -> results/<algorithm>/figures/<run_id>/ [PDF/PNG]
  -> results/<algorithm>/notes/<run_id>.md (nhận xét, evidence, trạng thái review)
  -> update_latex.py --run-id <run_id> -> latex/generated/<algorithm>/
  -> latexmk / make -> Beamer PDF + report PDF
```

Raw tối thiểu: run_id, repetition, timestamp, git_sha, build_flags, env_id, dataset_id/hash, variant, N,D,K, init, data_seed, init_seed, initial_centers_hash (nếu có), threads_requested/actual, tol/max_iter, iterations/converged, inertia, timing_ms theo scope, status, exit_code, error. Dot Product có trường result; trường không áp dụng không giả. Nếu working tree dirty, lưu hash diff/đánh dấu dirty, không coi là kết quả final cho tới khi chạy trên commit xác định. Ghi provenance và version schema. Raw chỉ append hoặc run mới. Summary và figures tái tạo từ raw, có manifest liên kết ID và input hash. Không upload raw lớn hay log nhạy cảm; chỉ commit dữ liệu đã rà soát phù hợp dung lượng hoặc cung cấp cách tái lập.

Mỗi nhận xét lưu theo mẫu: câu hỏi; cấu hình và run ID; số liệu cụ thể; quan sát; giả thuyết nguyên nhân; giới hạn; người kiểm chứng; trạng thái DRAFT/REVIEWED. Agent được đề xuất nhận xét từ số liệu thật, không tự ghi nhận xét chưa duyệt là kết luận. `update_latex.py` chỉ render dữ liệu valid và notes REVIEWED, xác nhận run ID và artifact tồn tại, escape LaTeX đúng, không sửa phần handwritten. Nếu chưa có số liệu/thiếu >=5 reps hoặc thiếu baseline, hiển thị pending/NA và nêu lý do. Có thể pin một hoặc nhiều run ID đã duyệt trong manifest cho bản final. Không chọn “latest” mù quáng. Tự động generate bảng/figure refs; không tự chỉnh nội dung sinh viên viết. Tách `latex/private/roster.local.tex` (chỉ tạo bằng tay, offline) khỏi prompt, Git và CI; PDF có MSSV chỉ xuất riêng để nộp thầy.

Các biểu đồ chính: runtime vs N/p, speedup và efficiency vs p (ideal chỉ là đường lý thuyết có nhãn), breakdown assignment/update, runtime theo D/K, atomic vs local ở phân phối khác nhau, SSE theo iteration và init. Dùng error bars min-max/IQR khi phù hợp; nguồn run ID/caption, đơn vị, cấu hình. Không tạo figure thực nghiệm khi chưa có raw hợp lệ.

### 6.4 Slide và báo cáo sống

Beamer 16:9, tiếng Việt, 12–16 slide dự kiến (chưa biết thời lượng thầy cấp); report tách riêng. Section: (1) tên đề tài/nhóm; (2) yêu cầu và mục tiêu; (3) Dot Product và kết quả; (4) bài toán K-means, objective, độ phức tạp; (5) PCAM; (6) baseline/flow; (7) song song assignment/update; (8) atomic vs reduction, race và bộ nhớ phụ; (9) setup và protocol; (10) speedup/efficiency; (11) N/D/K và contention; (12) khởi tạo/hội tụ; (13) kết luận, giới hạn; (14) phân công, tài liệu tham khảo, QR/link repo nếu phù hợp. Có thể tách/gộp slide theo số liệu thật. Để placeholder rõ “Chưa có số liệu thực nghiệm” đến khi có kết quả; không điền kết luận trước. Báo cáo thêm thiết kế chi tiết, pseudocode do sinh viên cung cấp, test, bảng kết quả, hướng tái lập, nguồn/giấy phép, AI usage và contributions. Không bịa tài liệu tham khảo.

## 7. Lịch 3 tuần và cổng nghiệm thu

| Mốc (ICT) | Owner đề xuất | Deliverable / gate |
|---|---|---|
| 06/12 | TV1 + agent | Kế hoạch, log AI đầu tiên, audit repo |
| 07–09/12 | Agent hỗ trợ + cả hai duyệt | INFRA-00..07, skeleton, dataset, LaTeX, smoke; không có core giả |
| 10–12/12 | Hai sinh viên | Dot Product, sequential, random init, PCAM nháp, test baseline |
| 13–16/12 | Hai sinh viên | Atomic/local reduction, k-means++, test cross-variant, review |
| 17–18/12 | Hai sinh viên | Correctness gate, pilot, chọn cấu hình, chốt mã đo |
| 19–22/12 | Hai sinh viên; agent hỗ trợ tooling | Benchmark E0–E6, >=5 valid reps/config, raw/env/summary/figures |
| 23–24/12 | Hai sinh viên | Phân tích, slide/report cập nhật, freeze chức năng 24/12 |
| Trước 24/12 | Hai sinh viên | Reproduce clean checkout, kiểm tra AI_USAGE, contributions, source/license, sửa lỗi thiết yếu |
| 25/12 (đề xuất) | Hai sinh viên | Tổng duyệt, PDF offline có roster, chuẩn bị demo và bản dự phòng |
| 26/12 | Hai sinh viên | Thuyết trình; mang bản PDF và kết quả đã kiểm chứng |

Nếu trễ: bỏ V1, SIMD/MPI/dashboard trước; giảm số tổ hợp dư thừa nhưng vẫn đủ >=3 N, >=5 reps/config và tất cả chiều khảo sát bắt buộc; không hy sinh correctness, raw logs, PCAM, Dot Product, R01–R12. Ưu tiên code đúng hơn thêm tính năng. Timeline là kế hoạch, không phải deadline khác do thầy công bố.

## 8. Quy trình Git, log AI và handoff

### Git

Mỗi người dùng account của mình; kiểm tra `git status`, `git log`, remote và branch; không đổi lịch sử. Branch đề xuất: `chore/infra-bootstrap`, `feature/dot-product`, `feature/kmeans-seq`, `feature/kmeans-openmp`, `experiment/benchmark`, `docs/latex`. Review chéo và commit theo phần hoàn thành thật, ví dụ `chore: add reproducible data generator`, `test: verify dataset manifest`, `docs: record AI-assisted scaffold`. Không dồn tất cả vào cuối, không chia commit giả để làm đẹp lịch sử. Nếu agent chuẩn bị commit, người dùng kiểm tra diff và xác nhận, ghi AI-assisted; không tự nhận tác giả của công việc chưa làm. Mỗi phiên cập nhật file log trước khi handoff, có thể dùng branch/issue khi SHA chưa có; bổ sung SHA thật sau commit, không đoán.

### AI_USAGE.md — bắt buộc theo mẫu thầy

Mỗi tương tác AI có đóng góp đáng kể ghi một entry (có thể nhóm các prompt liên quan, nhưng giữ đủ prompt chính và ngày). Tạo ID `AI-YYYYMMDD-NNN`, append hoặc bổ sung phần kiểm chứng thực tế, không ghi ngược thời gian như đã làm. Không ghi chain of thought, secret, PII hoặc nguyên đề chưa công bố. Dùng người sử dụng TV1/TV2 trên bản public, mapping nội bộ khi nộp.

```markdown
### AI-YYYYMMDD-NNN
- Thời gian: YYYY-MM-DD HH:MM ICT (giờ thực tế; nếu không biết ghi chưa rõ)
- Người sử dụng: TV1/TV2
- Công cụ/mô hình: tên hiển thị thực tế; nếu không rõ ghi chưa xác định
- Mục đích:
- Prompt hoặc tóm tắt prompt chính:
- Kết quả AI đề xuất / file do AI hỗ trợ:
- Phần đã sử dụng:
- Chỉnh sửa của nhóm:
- Kiểm chứng: lệnh thật, kết quả thật, reviewer, hoặc PENDING
- Commit/issue liên quan: SHA/link thật hoặc chưa commit
- Trạng thái: PROPOSED / ACCEPTED / VERIFIED / REJECTED (theo thực tế)
```

Tuyên bố: Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp. Mã do AI gợi ý (infra) cần review, test, kiểm tra race/deadlock/sai số/rò rỉ ở phần áp dụng. Mọi người phải hiểu những gì đưa vào repo; không che giấu AI usage. Nếu dùng Codex, Claude Code, Antigravity hoặc AI khác để review hoặc giải thích core, ghi cả nội dung đề xuất và quyết định của sinh viên, không tự triển khai.

### WORKLOG, CONTRIBUTIONS và HANDOFF

- WORKLOG: thời gian, actor human/AI hỗ trợ, task ID, file paths, action, commands + exit code + evidence path, trạng thái TODO/DOING/BLOCKED/DONE, vấn đề, next action. Không log output chứa secret; lưu summary thay vì terminal dump. `docs/ai_logs/` chỉ lưu bản tóm tắt đã rà soát; AI_USAGE.md là nguồn khai báo chính.
- CONTRIBUTIONS: TV1/TV2, phần phụ trách (planned), phần thực hiện (actual), commit/PR link, review/test do ai làm, AI support nếu có. Không ghi phần dự kiến như đóng góp đã hoàn thành; không đếm số commit làm thước đo duy nhất.
- HANDOFF: current git branch/SHA/dirty status, task done/blocker/next, cách chạy, test thật, file sinh viên được phép viết tiếp, chưa làm gì về thuật toán, các quyết định API cần duyệt. Cập nhật mỗi phiên để agent khác đọc trước khi làm.

## 9. Checklist giao nộp (chỉ tick khi có bằng chứng)

- [ ] Dot Product tuần tự/song song; tests và benchmark.
- [ ] K-means tuần tự, atomic, local reduction; Random và K-means++ do sinh viên thực hiện.
- [ ] PCAM phù hợp code thực; phân tích độ phức tạp và chi phí đồng bộ.
- [ ] Test correctness, race/deadlock/sai số/rò rỉ ở phạm vi phù hợp; hai người review.
- [ ] >=3 N (1 đủ lớn), >=5 valid reps/config, tất cả biến khảo sát và quality convergence.
- [ ] Raw CSV/JSON, env/config/hash/commit, summary, plots, notes reviewed.
- [ ] README và scripts có thể chạy lại từ clean clone; dataset mẫu/generator.
- [ ] Báo cáo PDF + Beamer PDF, roster offline đúng, không dữ liệu giả; backup.
- [ ] AI_USAGE và CONTRIBUTIONS trung thực, nguồn/giấy phép, lịch sử Git tài khoản riêng.
- [ ] Tổng duyệt: mỗi người giải thích core, PCAM, race/atomic/reduction, speedup, efficiency, hội tụ và giới hạn.

## 10. Điều kiện kết thúc phiên agent đầu tiên

Báo cáo đúng format: (1) branch/working tree; (2) INFRA-00..07 status; (3) file đã tạo/chỉnh; (4) lệnh kiểm chứng + exit code, PASS/FAIL/SKIP; (5) dependency/blocker; (6) core untouched/NOT_IMPLEMENTED; (7) hướng dẫn sinh viên bắt đầu tự code; (8) log AI cập nhật; (9) commit đề xuất, chưa push/merge. Không tuyên bố project hoàn thành. Không bắt đầu Phase B.

## 11. Bổ sung: phối hợp nhiều agent và hai sinh viên

`AGENTS.md` là quy tắc chung; `TASKS.md` là bảng phân công, `docs/HANDOFF.md` là trạng thái thực tế, `AI_USAGE.md` là khai báo AI. Áp dụng cho mọi công cụ, không riêng Codex. Đọc các file này theo prompt, kể cả khi công cụ không tự nạp. Mỗi phiên có mã session riêng, ghi tool/model thực tế, người sử dụng TV1/TV2, task, phạm vi, lệnh kiểm chứng và commit thật. Nếu chạy đồng thời, dùng branch/worktree riêng, một người/agent sở hữu một task và file trong cùng thời điểm; log phiên riêng dưới docs/ai_logs rồi tích hợp tuần tự vào AI_USAGE, không mất entry hoặc ghi đè code. Tất cả agent chỉ hỗ trợ hạ tầng/tài liệu/kiểm chứng theo mục 0; không tự code core. Hai sinh viên xác nhận phân công trong TASKS.md trước khi nhận task. Bootstrap chỉ một agent thực hiện để tránh xung đột.

## 12. V2 — pre-seeded mandatory documentation and acceptance gate
README.md, CONTRIBUTIONS.md, WORKLOG.md, THIRD_PARTY.md, .gitignore and docs/{REQUIREMENTS,RUNBOOK,PCAM,DESIGN,EXPERIMENTS}.md are now supplied at bootstrap. INFRA-01 updates existing files rather than reinitializing; INFRA-07 checks README/RUNBOOK commands in clean staging snapshot or clean checkout/worktree, records scope and limitations, and updates R01–R12 evidence/status. Final clean clone from committed SHA remains required before delivery. No PASS based solely on file existence. Keep contribution records factual and distinguish AI-assisted work from planned roles. All other rules, deadlines, dataset choices, and human core boundaries remain unchanged. See BOOTSTRAP_PROMPT.md V2 gate.
