### 1. Thông tin chung
- **Mã lỗi (Bug ID):** BUG-01
- **Ca kiểm thử liên quan (Test Case ID):** TC-FR03-EX01 (ca khám phá); liên quan TC-FR03-02, TC-FR03-03
- **Chức năng bị ảnh hưởng:** FR-03 Lưu ngành quan tâm
- **Người phát hiện:** Châu Kiến Lâm
- **Ngày phát hiện:** 14/12/2026

### 2. Môi trường kiểm thử
- **Môi trường:** Localhost (uvicorn, 1 worker), `LLM_MODE=mock`, `AUTO_SEED=0`
- **Hệ điều hành / Thiết bị:** Ubuntu (máy kiểm thử), Chrome headless
- **Trình duyệt / Công cụ gọi API:** HTTPX (asyncio), Chrome + giao diện web
- **Phiên bản ứng dụng:** v0.7.0, commit `24f3a0e` (main)
- **Tài liệu tuyển sinh đang active:** không liên quan

### 3. Đánh giá mức độ
- **Mức độ nghiêm trọng (Severity):** Major – phá vỡ quy tắc nghiệp vụ "tối đa 5 ngành" của FR-03.
- **Mức độ ưu tiên sửa (Priority):** High
- **Tần suất lặp lại (Frequency):** ~45% (9/20 phiên thử vượt giới hạn khi gửi đồng thời)

---

### 4. Chi tiết lỗi

#### Các bước tái hiện (Steps to Reproduce):
1. Khởi động server: `DB_PATH=qa_run.db LLM_MODE=mock AUTO_SEED=0 python -m uvicorn app.main:app --port 8765`.
2. `POST /api/sessions` → lấy `session_id` (danh sách 0/5).
3. Gửi **đồng thời** 12 yêu cầu `POST /api/sessions/{sid}/favorites` với 12 mã khác nhau, đều tồn tại: 7140201, 7140202, 7140203, 7140204, 7140205, 7140206, 7140208, 7140209, 7140210, 7140211, 7140212, 7140213 (script: `docs/LeoChau/scripts/race.py`; trên giao diện tương đương bấm Lưu liên tục / mở nhiều tab).
4. `GET /api/sessions/{sid}/favorites`.

#### Kết quả mong đợi (Expected Result):
- Tối đa 5 yêu cầu được lưu (HTTP 200); các yêu cầu còn lại trả HTTP 409 `FAVORITES_FULL`; GET trả đúng 5 ngành, tab giao diện hiển thị "Đã lưu (5/5)".

#### Kết quả thực tế (Actual Result):
- Nhiều hơn 5 yêu cầu trả 200, nhiều response cùng báo `"count": 5`; GET trả **8–11 ngành**. Giao diện hiển thị **"Đã lưu (9/5)"**.
- Thống kê 20 phiên: số ngành lưu được [5, 11, 6, 5, 7, 7, 8, 5, 5, 6, 5, 10, 5, 5, 5, 5, 5, 5, 8, 5].

---

### 5. Minh chứng (Evidence)
- **Ảnh chụp màn hình:**

![Giao diện Đã lưu 9/5](https://github.com/Supzxjee/Nhom1_KTPM/blob/LeoChau/docs/LeoChau/evidence/screenshots/BUG01_UI_da_luu_vuot_5.png?raw=true)
![GET favorites](https://github.com/Supzxjee/Nhom1_KTPM/blob/LeoChau/docs/LeoChau/evidence/screenshots/BUG01_GET_favorites.png?raw=true)

- **Log máy chủ / API Response:** [`TC-FR03-EX01.txt`](https://github.com/Supzxjee/Nhom1_KTPM/blob/LeoChau/docs/LeoChau/evidence/TC-FR03-EX01.txt)
  ```json
  // 12 POST đồng thời → 8 lần HTTP 200, ví dụ:
  {"added": "7140210", "count": 5}
  {"added": "7140211", "count": 5}
  {"added": "7140212", "count": 5}
  // GET /favorites → 8 items
  ```

---

### 6. Phân tích nguyên nhân gốc & Sửa lỗi (Dành cho người fix)
- **Ghi chú của tester (vị trí nghi ngờ, chưa sửa):** `add_favorite` trong `app/main.py` đếm `COUNT(*)` rồi mới `INSERT` trong cùng giao dịch SQLite mặc định (deferred) – các request chạy song song trong threadpool cùng đọc thấy count < 5 trước khi bản ghi của nhau được commit (check-then-act).
- **Commit sửa lỗi:** `fixes #...`
- **Kết quả kiểm thử hồi quy (Retest Result):** chạy lại `race.py 20` + TC-FR03-01…09.
