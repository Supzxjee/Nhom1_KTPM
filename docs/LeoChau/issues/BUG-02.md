### 1. Thông tin chung
- **Mã lỗi (Bug ID):** BUG-02
- **Ca kiểm thử liên quan (Test Case ID):** TC-FR05-12
- **Chức năng bị ảnh hưởng:** FR-05 Vòng đời tài liệu (Nháp → Đã kiểm tra → Đang dùng → Đã thay thế)
- **Người phát hiện:** Châu Kiến Lâm
- **Ngày phát hiện:** 14/12/2026

### 2. Môi trường kiểm thử
- **Môi trường:** Localhost, cấu hình mặc định (không đặt `AUTO_SEED`), `LLM_MODE=mock`, DB rỗng
- **Hệ điều hành / Thiết bị:** Ubuntu (máy kiểm thử), Chrome headless
- **Trình duyệt / Công cụ gọi API:** HTTPX, Chrome + giao diện web, sqlite3
- **Phiên bản ứng dụng:** v0.7.0, commit `24f3a0e` (main)
- **Tài liệu tuyển sinh đang active:** DV-SEED-HCMUE_SP (tự tạo)

### 3. Đánh giá mức độ
- **Mức độ nghiêm trọng (Severity):** Major – có đường vào trạng thái *Đang dùng* không qua bước quản trị viên kiểm tra, trái mô hình trạng thái FR-05.
- **Mức độ ưu tiên sửa (Priority):** Medium (nhóm cần chốt: sửa code hay cập nhật SRS/README cho phù hợp)
- **Tần suất lặp lại (Frequency):** 100% với DB mới (lần đầu deploy, hoặc redeploy mất volume)

---

### 4. Chi tiết lỗi

#### Các bước tái hiện (Steps to Reproduce):
1. Xóa/đặt `DB_PATH` tới một file DB chưa tồn tại; **không** đặt `AUTO_SEED`.
2. Khởi động server (`python start_server.py` hoặc uvicorn).
3. Không gọi API quản trị nào. Truy vấn `SELECT version_id,status,verified_at FROM document_versions`.
4. `POST /api/sessions`, rồi `POST /api/chat` với câu "Hoc phi nganh Su pham Toan hoc 2026?".

#### Kết quả mong đợi (Expected Result):
- Theo FR-05: chỉ bản **Đã kiểm tra** (quản trị viên xác nhận `confirmed=true`) mới được kích hoạt → chưa có bản nào `active`; chat trả **HTTP 503 `NO_ACTIVE_DOCUMENT`** (đúng như README_DEPLOY mục 3 và 6 mô tả cho lần deploy mới).

#### Kết quả thực tế (Actual Result):
- Bảng `document_versions` có `DV-SEED-HCMUE_SP` với `status=active`; `verified_at` và `activated_at` được hệ thống tự gán cùng thời điểm tạo – không có bản ghi Nháp/Đã kiểm tra nào trước đó.
- Chat trả HTTP 200, `document_version_id = "DV-SEED-HCMUE_SP"`, trích dẫn `source_id = HCMUE-SPS-2026`.

---

### 5. Minh chứng (Evidence)
- **Ảnh chụp màn hình:**

![Chat dùng tài liệu seed](https://github.com/Supzxjee/Nhom1_KTPM/blob/Lam-Chau/docs/LeoChau/evidence/screenshots/BUG_UI_chat_dung_tai_lieu_seed.png?raw=true)
![Log TC-FR05-12](https://github.com/Supzxjee/Nhom1_KTPM/blob/Lam-Chau/docs/LeoChau/evidence/TC-FR05-12.png?raw=true)

- **Log máy chủ / API Response:** [`TC-FR05-12.txt`](https://github.com/Supzxjee/Nhom1_KTPM/blob/Lam-Chau/docs/LeoChau/evidence/TC-FR05-12.txt)
  ```json
  // SELECT ... FROM document_versions (chưa có thao tác quản trị)
  [{"version_id": "DV-SEED-HCMUE_SP", "status": "active",
    "created_at": "2026-12-14 12:56:52", "verified_at": "2026-12-14 12:56:52",
    "activated_at": "2026-12-14 12:56:52"}]
  // POST /api/chat → HTTP 200, "document_version_id": "DV-SEED-HCMUE_SP"
  ```

---

### 6. Phân tích nguyên nhân gốc & Sửa lỗi (Dành cho người fix)
- **Ghi chú của tester (vị trí nghi ngờ, chưa sửa):** hàm `auto_seed_document` trong `create_app()` (`app/main.py`) `INSERT` thẳng `status='active'` khi khởi động nếu chưa có bản active (thêm ở commit "track bundled admission document … auto-seed works on Railway"). Đây có thể là quyết định có chủ ý để demo trên Railway, nhưng mâu thuẫn với FR-05 và README_DEPLOY → nhóm cần chốt một trong hai.
- **Commit sửa lỗi:** `fixes #...`
- **Kết quả kiểm thử hồi quy (Retest Result):** chạy lại TC-FR05-01…12.
