# Checklist kiểm tra cuối cùng — K89-DOCS-FINAL-V1

Cập nhật: **21/12/2026** | Deadline nội bộ: **24/12/2026** | Rehearsal: **25/12/2026** | Bảo vệ: **26/12/2026**

## A. Kiến trúc tài liệu
- [x] Theme HUST xanh 16:9 khôi phục an toàn vào thư mục `.gitignore` và hoạt động.
- [x] Public fallback (`slides/public.tex`) dùng chung nguồn nội dung với `slides/hust.tex`.
- [x] Nội dung slide/report nằm trong thư mục được version control (`latex/slides/sections/`, `latex/slides/appendix/`, `latex/report/`).
- [x] Pipeline build chạy lại được (`scripts/presentation/build_documents.sh`).
- [x] Không làm mất hoặc sửa ngược tài liệu cũ.

## B. Slide thuyết trình
- [x] Có 22 slide chính và 11+ slide appendix phục vụ phản biện.
- [x] Bao phủ cả A1 (Dot Product) và A2 (K-means), PCAM, Race condition, 14 phương pháp và P12 Hybrid.
- [x] Toàn bộ biểu đồ lấy từ số liệu thật đã kiểm chứng.
- [x] Có kết luận, giới hạn và các khối `PENDING` rõ vị trí.
- [x] PDF build thành công bằng XeLaTeX.
- [x] Kiểm tra trực quan từng trang đại diện sau lần chỉnh cuối (`s01`, `s06`, `s11`, `s12`, `s15-fixed`, `s20`, `s22`, `s23`, `s24`, `s28`).

## C. Báo cáo khoa học LaTeX
- [x] Trang bìa, tóm tắt, mục lục, danh mục hình, danh mục bảng, danh mục ký hiệu.
- [x] Đầy đủ lý thuyết, thiết kế PCAM, 14 phương pháp, môi trường, correctness, thiết kế thực nghiệm, kết quả & phân tích, kết luận, tài liệu tham khảo và phụ lục.
- [x] Không bịa số liệu hoặc trích dẫn/DOI.
- [x] PDF build thành công bằng XeLaTeX (0 undefined citation, 0 undefined reference).
- [x] Xử lý hết mọi cảnh báo Overfull lớn (còn 3 cảnh báo rất nhỏ 1–3pt trong report, 0 undefined ref/citation, 0 missing char) và kiểm tra trực quan (`r01`, `r26`).

## D. Bằng chứng & Thống kê
- [x] Audit `SHA256SUMS` (24/24 OK), `raw.jsonl` (1.769 bản ghi, 289 warmup, 1.480 measured), CSV (289 cấu hình, 0 sai lệch).
- [x] Mọi biểu đồ có nguồn ghi trong `docs/presentation/EVIDENCE_INDEX.md` và `figure_index.json`.
- [x] Không dùng P1 thay sequential baseline; không nhầm fixed với convergence; tách timing thường khỏi `perf`.
- [x] Ghi trung thực provenance dirty working tree trên `0a26571` và tâm cố định $K$ dòng đầu.

## E. Tài liệu hỗ trợ
- [x] `docs/presentation/PENDING_TV2.md`
- [x] `docs/presentation/EVIDENCE_INDEX.md`
- [x] `docs/presentation/DEMO_RUNBOOK.md`
- [x] `docs/presentation/SHARED_UPDATES_PROPOSED.md`
- [x] `docs/presentation/SPEAKER_NOTES.md`
- [x] `docs/presentation/DEFENSE_QA_FINAL.md`
- [x] `docs/ai_logs/antigravity-tv1-20261221-docs-v1.md`

## F. An toàn repository
- [x] Không sửa `src/`, `include/`, hoặc dữ liệu benchmark gốc.
- [x] Không sửa repository laptop cũ (`../K-Means-Parallel-`, 121 thay đổi).
- [x] Không stage private roster hoặc HUST theme.
- [x] Không commit, không push, không merge, không thay đổi branch `main`.
