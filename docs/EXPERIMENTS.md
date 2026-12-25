# Experiment protocol — proposed

> Historical proposal, superseded by [V2: executed studies, timers and baselines](FINAL_BENCHMARK.md). Do not add proposed workloads to the measured counts.

Nguồn kế hoạch: PROJECT_PLAN_AGENT.md §6, DATASETS.md. E0 Dot Product; E1 N; E2 strong scaling; E3 D; E4 K; E5 contention; E6 init/convergence. ≥3 sizes cho mỗi bài, ≥5 lần đo hợp lệ/cấu hình, median/min-max/IQR; giữ host/build/dataset/seed/timing scope đồng nhất trong từng so sánh. Warmup riêng; raw bất biến theo run ID; ghi lỗi/outlier và lý do loại. K-means lưu SSE, iterations, converged và thời gian từng bước. Tính speedup/efficiency theo baseline cùng điều kiện. Không có kết quả đo hiện tại.

Agent điền exact config paths, commands, output schema và kiểm tra valid/invalid run. Sinh viên duyệt thiết kế, chạy và kiểm chứng benchmark. Ghi nhận xét DRAFT/REVIEWED gắn run ID; chỉ đưa nhận xét REVIEWED và số liệu thật vào LaTeX.

## Config và lệnh

| Config | Phạm vi |
|---|---|
| `configs/dot_product.json` | E0, ba N, seq/critical/atomic/reduction |
| `configs/kmeans.json` | E1 ba N, E2 strong scaling, E3 D, E4 K, E5 cân bằng/lệch cụm, E6 Random/K-means++ với 5 seed ghép cặp |
| `configs/{dot_product,kmeans}_smoke.json` | Một cấu hình fixture mỗi bài để xác nhận CLI/runner, không đưa vào figure/LaTeX |
| `configs/datasets.json` | Dataset tham chiếu theo ID, nhóm standard/sweeps/xlarge |

Runner chạy từng subprocess tuần tự. `OMP_DYNAMIC=FALSE`, loại p lớn hơn affinity
hoặc `--max-threads`; xác minh số luồng thật theo JSON. Mặc định 1 warmup và
5 lần đo, xáo thứ tự cấu hình theo từng lượt với order seed 42 và bỏ cấu hình trùng
(E1/E2 có thể trỏ chung cấu hình). Mặc định timeout 300 s. Chọn N đủ lớn và xác nhận
thời gian vượt overhead ở pilot sau correctness. TV1/TV2 tránh chạy benchmark đồng thời.
Các bước và ví dụ thật nằm trong [README](../README.md).

## Raw và thống kê

- `plan.json` gắn config ID, experiment IDs, checksum manifest/data, kích thước,
  seed, biến thể, threads và SHA-256 binary. Nếu cấu hình có file tâm đầu
  (`initial_centers` tính tương đối so với thư mục config), plan lưu SHA-256 file đó.
- `env.json` có OS/kernel, CPU, cores, affinity, RAM, cờ compiler, libgomp/probe,
  package versions, trạng thái Git, tải máy, governor và OMP env. GPU N/A cho CPU.
  Một checkout bẩn có SHA của thay đổi ngoài SHA commit; LaTeX từ chối run bẩn.
- `runs.jsonl` có từng trial, timestamp UTC, run/config ID, repetition, warmup,
  status và exit code, lỗi, đường dẫn log và JSON hợp lệ. `runs.csv` trải phẳng
  cấu hình, kết quả, timing, SHA/env ID cho đọc bằng spreadsheet; null thành ô trống.
  `manifest.json` lưu hash của năm artifact raw. Logs lưu stdout/stderr cục bộ
  để chẩn đoán; nhóm rà riêng tư trước khi chia sẻ.
- Runner exit 0 khi toàn bộ trial hợp lệ, 1 khi có trial lỗi/timeout hoặc binary đổi,
  2 khi setup/validation lỗi, 78 khi core pending và 130 khi bị ngắt.
  Một run có ID mới cho lần thử lại. Khi dừng ở warmup 78, runner ghi bản chẩn đoán.
- Summarizer kiểm tra lại hash, số lượt, warmup, schema, số luồng và số hữu hạn.
  Mỗi cấu hình cần đủ số lần thử dự kiến và ≥5 valid. Tất cả warmup phải thành công.
  Khi chủ động đo hơn 5 lần, lỗi được giữ và thống kê ghi số valid/failed.
  Median, min-max, Q1/Q3/IQR sử dụng percentile tuyến tính. Baseline tuần tự được ghép theo
  cùng run và cùng dataset/hash, tol, init, seed, tâm đầu và giới hạn vòng.
  Compute và total có speedup/efficiency riêng; thiếu baseline là JSON null/NA.
- Figure có min–max, nguồn run ID, đơn vị và biến khảo sát; E5 thêm các timing
  assignment/accumulation/merge, E6 có SSE, vòng lặp, init time. Đường trace median
  chỉ tạo khi tất cả lượt hợp lệ trong cấu hình có trace với cùng độ dài.
- `update_latex.py` dùng pin tường minh, đối chiếu summary/figure và SHA đo sạch,
  nhận văn bản người duyệt theo [mẫu ghi chú](../results/README.md). Fixture và run thiếu
  core bị từ chối. Chưa có run thật trong Phase A; cả hai PDF hiển thị pending.

## Parallel tournament status — 12/12/2026

Current work is Round 0 correctness and exploratory pilot, not a completed tournament.
`prepare_parallel_screening.py` creates a pilot configuration (three synthetic sizes,
D=32,K=8,P=1/4,max_iter=3,tol=0, one warmup/one measured trial, seed 89 order).
The iteration cap permits early convergence; it is **not** a forced fixed-iteration mode.
Runner accepts repetitions<5 only with explicit `study_mode=pilot_*`; summarizer and
publication gate still reject insufficient repetitions. Preserve failed/interrupted raw.
Pilot A/B interrupted and unsuitable for ranking (overlap/affinity changes); C uses a
fixed CPU mask 0–7 and tests/builds mask 8–11. Background dataset download means C
also remains screening evidence, not official timing. Initial centers are fixed first-K
points per dataset and their hash is included in the plan.

Summaries now expose `internal_speedup` and `internal_efficiency_pct` from the same
variant's P=1 result; official `speedup` remains null without a matched `seq` result.
No claim that sklearn or a parallel 1-thread result is the official baseline.
Full Round 1–6, warmup+>=5 valid reps, schedule/chunk/affinity sweeps, full convergence,
storage timing, perf counters, peak-RSS measurement and hybrid ablations are pending.
Large SIFT attempts require pilot-derived timeout and the memory/disk guards.
No new data/observations have been inserted into official LaTeX.

Latest extension (after pilot C): fixed_iterations can be supplied explicitly in a
sweep; it is part of configuration/baseline identity and passed to the CLI. SIFT
pilot preparation is `scripts/prepare_sift_screening.py`, to run only after checksum
completion. No forced-iteration performance results are claimed from older pilot C.

Publication safeguard: any `study_mode=pilot_*` run is explicitly rejected by
summarize/read_summary even if it happens to contain >=5 repetitions. Pilot and
formal results cannot be mixed by increasing the repetition count alone.

## Rocky 13/12/2026 · protocol K89 (A2 only)

Use `scripts/rocky_tournament.py` and `scripts/rocky_extra.py` from the HUST root.
The dataset and runner/build provenance live in `build-rocky/<run>/manifest.json`,
case inputs and fixed center hashes in `<index>-<round>/done.json`. Each job has
an ID, PID, cgroup, timestamps and exit status; child `<job>-<i>.json` accompanies
stdout and stderr. Preserve failed attempts. Only a complete `done.json` skips a
configuration on resume. A failed or interrupted configuration is rerun from warmup.
A single advisory lock serializes runner processes. No cost or API calls in the runner.

- One warmup excluded; 2 measured runs for pilot-only cells; 5 valid runs for
  official cells. No implicit substitution of pilots. Inclusive quartiles, IQR=Q3−Q1.
  Compare median compute (incl. initialization, trace and final assignment, excluding
  input load) and total (load included; neither includes process startup/output).
  Throughput = N / compute seconds per invocation, not points per individual update.
- K=8 unless a shape sweep overrides it. Same first K points serialized as f64le for
  every compared pair. The CLI `--init random` is a required placeholder, not the
  source of the initial centers. No TV2 initializer. SIFT uses a verified prefix of one
  10M file, not independent draws. Synthetic uses the transferred f64le manifest files.
- R1: all 14 methods P4 on 10K, 100K synthetic D32 and SIFT100K D128, two updates.
  Rank by geometric mean of each median divided by that workload's best median.
  R2: 1M synthetic; pilot all P8, scaling slices P1/2/4/8/16. R3: SIFT5M and 10M
  pilots; separate one-update + full final assignment trials for selected methods.
  R4: 5 dtypes × 3 layouts × 3 backends on SIFT10K, P4, P12. Conversion is excluded,
  validation and loading count toward total. No claim about cold-cache disk speed.
  R5: compiler/ISA and pragma ablation. `no-simd` disables explicit SIMD only,
  not auto-vectorization. R6: P12 versus P05 on SIFT100K with matched thread sweep.
  Shape controls vary D, K and distribution together; not isolated causal effects.
  Full convergence is distinct: synthetic 10K, tol=1e-4, cap=300, P4, all methods.
- OMP_DYNAMIC=FALSE; default static, schedule/chunk and spread probes separate.
  Compact masks start at CPU 0; spread uses 0,2,4,6 on this topology. P13 uses
  taskset but not OpenMP binding. Counts are team sizes, not utilization estimates.
  Internal speedup = own median T1 / TP; efficiency = speedup / P, never Tseq / TP.
  Record child peak RSS and before/after host RAM, swap, temperature and clock snapshots;
  these are not continuous sensors. No service stopped and no cache flush or frequency lock.
- The independent report checks CLI output against parsed records and recomputes
  medians, min/max and IQR. Cross-case SSE uses rel_tol=1e-8 and abs_tol=1e-9;
  agreement between methods does not replace the small-fixture oracle. Never infer
  a sequential baseline from a one-thread parallel run. No claim of statistical
  significance from five trials, nor of equal convergence from fixed iteration data.
