### 1. Thông tin chung
- **Mã lỗi (Bug ID):** BUG-03
- **Ca kiểm thử liên quan (Test Case ID):** GQ-38 lượt 1 (Golden Questions, issue #25)
- **Chức năng bị ảnh hưởng:** FR-01 Hỏi đáp có dẫn nguồn
- **Người phát hiện:** Châu Kiến Lâm
- **Ngày phát hiện:** 15/12/2026

### 2. Môi trường kiểm thử
- **Môi trường:** Railway (https://hcmuehub.online), `llm_mode=gemini`
- **Hệ điều hành / Thiết bị:** Windows 11
- **Trình duyệt / Công cụ gọi API:** HTTPX (`scripts/run_golden_ai.py`)
- **Phiên bản ứng dụng:** v0.7.0
- **Tài liệu tuyển sinh đang active:** DV-SEED-HCMUE_SP (HCMUE-SPS-2026)

### 3. Đánh giá mức độ
- **Mức độ nghiêm trọng (Severity):** Medium – câu trả lời "chưa tìm thấy" nhưng vẫn hiển thị "Nguồn tham khảo" không hỗ trợ nội dung, làm người dùng tưởng có căn cứ (rủi ro SP04).
- **Mức độ ưu tiên sửa (Priority):** Medium
- **Tần suất lặp lại (Frequency):** Khó tái hiện – 1/30 lượt (phụ thuộc cách Gemini định dạng câu trả lời)

---

### 4. Chi tiết lỗi

#### Các bước tái hiện (Steps to Reproduce):
1. `POST /api/sessions` → lấy `session_id`.
2. `POST /api/chat` với `{"session_id": "...", "question": "Trường có đào tạo chương trình thạc sĩ không?", "history_limit": 0}`.
3. Lặp lại vài lần (đã xảy ra ở lượt 1/3, session `2dcb6c26…`, 20:16:21 ngày 15/12/2026).

#### Kết quả mong đợi (Expected Result):
- Khi chatbot trả lời không tìm thấy thông tin có căn cứ thì `citations = []` và giao diện không hiện "Nguồn tham khảo", giống các lượt khác và test `test_API08_cau_hoi_ngoai_tai_lieu_khong_dan_nguon`.

#### Kết quả thực tế (Actual Result):
- `answer` = `"Chưa\ntìm thấy thông tin có căn cứ trong tài liệu tuyển sinh đang kích hoạt."` (Gemini chèn ký tự xuống dòng).
- `citations` vẫn chứa 5 mục HCMUE-SPS-2026 / Đoạn 2, 5, 11, 12, 18. Đây là tiêu đề bảng và trang bìa, không liên quan câu hỏi.

---

### 5. Minh chứng (Evidence)
- Nhật ký gốc: `docs/ai-eval/2026-12-15_2015_GQ-34_GQ-43/runs.jsonl` (dòng 5) và `output_goc.md` mục "GQ-38 – lượt 1".
  ```json
  {"answer": "Chưa\ntìm thấy thông tin có căn cứ trong tài liệu tuyển sinh đang kích hoạt.",
   "citations": [{"source_id": "HCMUE-SPS-2026", "document_version_id": "DV-SEED-HCMUE_SP", "section": "Đoạn 2"}, "... Đoạn 5, 11, 12, 18"],
   "mode": "gemini"}
  ```

---

### 6. Phân tích nguyên nhân gốc & Sửa lỗi (Dành cho người fix)
- **Ghi chú của tester (vị trí nghi ngờ, chưa sửa):** `app/main.py`, hàm `chat`, chỉ xóa citations khi `response == FALLBACK` (so sánh chuỗi nguyên văn). Đầu ra LLM có khác biệt về khoảng trắng hoặc xuống dòng sẽ lọt qua phép so sánh này.
- **Commit sửa lỗi:** `fixes #...`
- **Kết quả kiểm thử hồi quy (Retest Result):** chạy lại GQ-34…38 nhiều lượt; thêm unit test với câu trả lời giả có `\n`.
