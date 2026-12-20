Tiêu đề đề xuất: **[BUG][Đã sửa] Câu hỏi tự nhiên về ngành không truy xuất được đoạn của ngành (trước v0.7)**
Label: `bug`, `severity:high`. Tạo rồi **đóng ngay** với liên kết commit sửa, để lỗi có bản ghi trên GitHub.

### 1. Thông tin chung
- **Mã lỗi:** TH-09 · **Ca liên quan:** `tests/test_retrieval_regression.py` (4 ca) · **Chức năng:** FR-01.02
- **Người phát hiện:** Lê Đức Anh (test hồi quy trên CI) · **Ngày phát hiện:** 15/11/2026

### 2. Môi trường
GitHub Actions `ubuntu-latest`, Python 3.12, commit `bb29896`. Kiểm thử xác nhận 20/12/2026: Python 3.13, cùng tài liệu `data/HCMUE_SPS_2026.txt` cho mọi phiên bản.

### 3. Mức độ
Severity Major · Priority High · Tần suất 100 % (xác định).

### 4. Chi tiết
- **Bước:** hỏi "Ngành Sư phạm Toán học năm 2026 có bao nhiêu chỉ tiêu và các tổ hợp xét tuyển nào?", xem 5 đoạn truy xuất.
- **Mong đợi:** có Đoạn 13 (`7140209 Sư phạm Toán học 140`).
- **Thực tế (bb29896):** chỉ Đoạn 2, 6, 7; test hồi quy lỗi `ImportError` và CI [43620619806](https://github.com/Supzxjee/Nhom1_KTPM/actions/runs/43620619806) failure.

### 5. Sửa lỗi và kiểm thử xác nhận
- **Commit sửa:** `6e4b861` (Lê Đức Anh) – thêm `expand_query_with_catalog()`, trọng số mã/tên ngành, `top_k` 3 → 5.
- **Retest 20/12/2026: Đạt.** Đoạn 13 đứng đầu ở `6e4b861` và `81a8a0d`; 4/4 test hồi quy Pass; CI [43621495273](https://github.com/Supzxjee/Nhom1_KTPM/actions/runs/43621495273) success. Minh chứng: `docs/tong-hop-loi/retest/xac-nhan-sau-sua/`.
