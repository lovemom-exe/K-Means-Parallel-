# Nhóm 89 · Trình chiếu V2

**[HUST Final · PDF](K89_Slides_HUST_Final.pdf)** | **[Transcript · 27 slide](TRANSCRIPT_V2_27.md)**

Dựng bằng `make -C latex slides`. Theme đã đi kèm. Ghi chú V1 dưới đây chỉ lưu lịch sử, kể cả hướng dẫn theme và ngày cũ.

## Lưu trữ — K89-DOCS-FINAL-V1

Tài liệu V1 dành cho bảo vệ đồ án **Lập trình tính toán song song · Nhóm 89 · Chủ đề 06** tại Đại học Bách khoa Hà Nội (HUST), ngày bảo vệ chính thức **26/12/2026**.

## Cấu trúc

- `latex/slides/sections/` & `latex/slides/appendix/`: nội dung Beamer được quản lý bằng Git.
- `latex/slides/hust.tex`: wrapper dùng theme HUST xanh 16:9 cục bộ (nếu có tại `latex/HUST_THEME_BEAMER___LATEX_BY_FRC/`, đã được `.gitignore`).
- `latex/slides/public.tex`: bản fallback công khai dùng `Boadilla` không logo/asset hạn chế phân phối.
- `latex/report/`: báo cáo kỹ thuật A4 tiếng Việt (11 chương + phụ lục + danh mục tài liệu tham khảo).
- `latex/generated/`: biểu đồ vector PDF/PNG, bảng LaTeX và macro số liệu sinh tự động từ `results/kmeans/verified/`.
- `scripts/presentation/`: các script Python kiểm chứng dữ liệu, sinh hình/bảng/macro, kiểm tra tài liệu và script build tổng hợp.
- `docs/presentation/`: bộ tài liệu hỗ trợ bảo vệ (`PENDING_TV2.md`, `EVIDENCE_INDEX.md`, `SPEAKER_NOTES.md`, `DEFENSE_QA_FINAL.md`, `DEMO_RUNBOOK.md`, `FINAL_CHECKLIST.md`, `SHARED_UPDATES_PROPOSED.md`).

## Lệnh build lại toàn bộ

```bash
# Xem latex/README.md để cài XeLaTeX và đặt theme offline.
# Dùng trực tiếp biểu đồ, bảng và macro đã đóng gói.
bash scripts/presentation/build_documents.sh

# Hoặc build từng phần:
make -C latex slides
make -C latex public-slides
make -C latex report
make -C latex check
```

## Lưu ý bảo mật & phân phối

- KHÔNG đưa `latex/private/roster.local.tex` hoặc thông tin cá nhân/MSSV lên Git.
- KHÔNG đưa `latex/HUST_THEME_BEAMER___LATEX_BY_FRC/` lên Git khi chưa xác nhận quyền phân phối.
- Các phần thuộc TV2 / PR #2 chưa hoàn tất hoặc chưa tích hợp được đánh dấu `PENDING` rõ ràng, tuyệt đối không dùng số giả hoặc `0 ms`.
