Tiêu đề đề xuất: **[BUG] Câu "chưa tìm thấy" có ký tự xuống dòng vẫn gắn 5 nguồn không hỗ trợ (FR-01.03)**
Label: `bug`, `severity:medium`, `priority:P2`

### 1. Thông tin chung
- **Mã lỗi (Bug ID):** TH-08 (mã gốc BUG-03)
- **Ca kiểm thử liên quan (Test Case ID):** GQ-38 lượt 1, vòng 1 (issue #25); RT-B03 (retest #26)
- **Chức năng bị ảnh hưởng:** FR-01 – Hỏi đáp có dẫn nguồn (FR-01.03, FR-01.05)
- **Người phát hiện:** Châu Kiến Lâm
- **Ngày phát hiện:** 15/12/2026

### 2. Môi trường kiểm thử
- **Môi trường:** Railway (https://hcmuehub.online), `llm_mode=gemini`. Retest 20/12: localhost, TestClient.
- **Hệ điều hành / Thiết bị:** Windows 11 (lượt gốc); Linux (retest)
- **Trình duyệt / Công cụ gọi API:** HTTPX (`run_golden_ai.py`); FastAPI TestClient (`retest_local.py`)
- **Phiên bản ứng dụng:** v0.7.0; retest trên `main` @ `81a8a0d`
- **Tài liệu tuyển sinh đang active:** DV-SEED-HCMUE_SP (HCMUE-SPS-2026)

### 3. Đánh giá mức độ
- **Mức độ nghiêm trọng (Severity):** Medium – câu trả lời "chưa tìm thấy" nhưng vẫn hiển thị "Nguồn tham khảo" không hỗ trợ nội dung, làm người dùng tưởng có căn cứ. Không bịa số liệu.
- **Mức độ ưu tiên sửa (Priority):** Medium
- **Tần suất lặp lại (Frequency):** 1/60 lượt Gemini thật (phụ thuộc cách mô hình định dạng). Luôn xảy ra (100 %) khi mô hình trả câu fallback có xuống dòng.

---

### 4. Chi tiết lỗi

#### Các bước tái hiện (Steps to Reproduce):
1. `POST /api/sessions` → lấy `session_id`.
2. `POST /api/chat` với `{"session_id": "...", "question": "Trường có đào tạo chương trình thạc sĩ không?", "history_limit": 0}`.
3. Lỗi xuất hiện khi mô hình trả `"Chưa\ntìm thấy thông tin có căn cứ trong tài liệu tuyển sinh đang kích hoạt."`.
   Tái hiện xác định: chạy `python docs/tong-hop-loi/retest/retest_local.py --out <thư mục>` và xem ca RT-B03. Ca này thay mô hình bằng hàm trả đúng chuỗi trên.

#### Kết quả mong đợi (Expected Result):
- Khi chatbot trả lời không tìm thấy thông tin có căn cứ thì `citations = []` và giao diện không hiện "Nguồn tham khảo", giống trường hợp câu fallback nguyên văn và test `test_API08_cau_hoi_ngoai_tai_lieu_khong_dan_nguon`.

#### Kết quả thực tế (Actual Result):
- `citations` vẫn chứa 5 mục: HCMUE-SPS-2026 / Đoạn 2, 5, 11, 12, 18 (tiêu đề bảng và trang bìa, không liên quan câu hỏi).
- Đối chứng cùng lần chạy: với câu fallback nguyên văn, `citations = []`.

---

### 5. Minh chứng (Evidence)
- Lượt gốc: `git show b077824:docs/ai-eval/2026-12-15_2015_GQ-34_GQ-43/runs.jsonl` (dòng 5, session `2dcb6c26…`, 20:16:21 ngày 15/12/2026).
- Retest 20/12: `docs/tong-hop-loi/retest/ket-qua/retest_results.json` (RT-B03).
  ```json
  {"variant": "fallback có xuống dòng", "http": 200, "citations": ["Đoạn 2", "Đoạn 5", "Đoạn 11", "Đoạn 12", "Đoạn 18"]}
  {"variant": "fallback nguyên văn (đối chứng)", "http": 200, "citations": []}
  ```

---

### 6. Phân tích nguyên nhân gốc & Sửa lỗi (Dành cho người fix)
- **Ghi chú của tester (vị trí nghi ngờ, chưa sửa):** `app/main.py`, hàm `chat`, chỉ xóa citations khi `response == FALLBACK` (so sánh chuỗi nguyên văn). Đầu ra mô hình khác biệt về khoảng trắng hoặc xuống dòng sẽ lọt qua phép so sánh này.
- **Commit sửa lỗi:** `fixes #...`
- **Kết quả kiểm thử hồi quy (Retest Result):** chạy RT-B03 (mong đợi citations rỗng ở cả hai biến thể), API-08, và GQ-34…38 với Gemini thật.
