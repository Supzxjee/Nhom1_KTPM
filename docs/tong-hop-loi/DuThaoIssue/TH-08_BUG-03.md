> Đã đăng thành [issue #38](https://github.com/Supzxjee/Nhom1_KTPM/issues/38) ngày 22/12/2026. Tệp này giữ bản nội dung đã đăng.

**Tiêu đề:** [BUG] Câu trả lời "chưa tìm thấy" có ký tự xuống dòng vẫn gắn 5 nguồn không hỗ trợ (FR-01.03)

**Label:** `bug`, `severity:medium`, `priority:P2`

### 1. Thông tin chung
- **Mã lỗi (Bug ID):** BUG-03 (mã tổng hợp TH-08)
- **Ca kiểm thử liên quan (Test Case ID):** GQ-38 lượt 1, vòng 1 (issue #25). Retest: RT-B03 (issue #26)
- **Chức năng bị ảnh hưởng:** FR-01 Hỏi đáp có dẫn nguồn (FR-01.03, FR-01.05)
- **Người phát hiện:** Châu Kiến Lâm
- **Ngày phát hiện:** 15/12/2026

### 2. Môi trường kiểm thử
- **Môi trường:** Railway (https://hcmuehub.online), `llm_mode=gemini`. Retest 20/12/2026: localhost, FastAPI TestClient
- **Hệ điều hành / Thiết bị:** Windows 11 (lượt gốc), Linux (retest)
- **Trình duyệt / Công cụ gọi API:** HTTPX (`run_golden_ai.py`), FastAPI TestClient (`retest_local.py`)
- **Phiên bản ứng dụng:** v0.7.0. Retest trên `main` @ `81a8a0d`
- **Tài liệu tuyển sinh đang active:** DV-SEED-HCMUE_SP (HCMUE-SPS-2026)

### 3. Đánh giá mức độ
- **Mức độ nghiêm trọng (Severity):** Medium. Câu trả lời nói chưa tìm thấy thông tin nhưng giao diện vẫn hiện "Nguồn tham khảo" với các đoạn không liên quan, làm người dùng tưởng câu trả lời có căn cứ. Không có số liệu bị bịa.
- **Mức độ ưu tiên sửa (Priority):** Medium (P2)
- **Tần suất lặp lại (Frequency):** 1/60 lượt chạy với Gemini thật, vì phụ thuộc cách mô hình định dạng câu trả lời. Luôn xảy ra (100%) mỗi khi mô hình trả câu fallback có ký tự xuống dòng.

---

### 4. Chi tiết lỗi

#### Các bước tái hiện (Steps to Reproduce):
1. `POST /api/sessions` để lấy `session_id`.
2. `POST /api/chat` với body `{"session_id": "<session_id>", "question": "Trường có đào tạo chương trình thạc sĩ không?", "history_limit": 0}`.
3. Lỗi xuất hiện khi mô hình trả `"Chưa\ntìm thấy thông tin có căn cứ trong tài liệu tuyển sinh đang kích hoạt."` (có ký tự xuống dòng sau chữ "Chưa").

Cách tái hiện xác định, không cần Gemini: chạy `python docs/tong-hop-loi/retest/retest_local.py --out <thư mục>` trên nhánh `Tong-hop-loi` rồi xem ca RT-B03. Ca này thay mô hình bằng hàm trả đúng chuỗi trên và chạy thêm một biến thể đối chứng không có xuống dòng.

#### Kết quả mong đợi (Expected Result):
- Khi chatbot trả lời không tìm thấy thông tin có căn cứ thì `citations = []` và giao diện không hiện "Nguồn tham khảo", giống trường hợp câu fallback nguyên văn (ca tự động API-08).

#### Kết quả thực tế (Actual Result):
- HTTP 200, `citations` vẫn chứa 5 mục: HCMUE-SPS-2026, Đoạn 2, 5, 11, 12, 18. Đây là các đoạn trang bìa và tiêu đề bảng, không liên quan đến câu hỏi.
- Đối chứng trong cùng lần retest: với câu fallback nguyên văn (không xuống dòng), `citations = []`.

---

### 5. Minh chứng (Evidence)
- **Lượt gốc (Gemini thật):** [runs.jsonl dòng 5](https://github.com/Supzxjee/Nhom1_KTPM/blob/b077824/docs/ai-eval/2026-12-15_2015_GQ-34_GQ-43/runs.jsonl), session `2dcb6c26-10a4-430c-b2fd-51598711ab9d`, 20:16:21 ngày 15/12/2026, HTTP 200, 5,89 s.
- **Retest 20/12/2026:** [retest_results.json](https://github.com/Supzxjee/Nhom1_KTPM/blob/Tong-hop-loi/docs/tong-hop-loi/retest/ket-qua/retest_results.json) (ca RT-B03), script [retest_local.py](https://github.com/Supzxjee/Nhom1_KTPM/blob/Tong-hop-loi/docs/tong-hop-loi/retest/retest_local.py).
- **Log API Response:**
  ```json
  {"variant": "fallback có xuống dòng", "http": 200, "answer": "Chưa\ntìm thấy thông tin có căn cứ trong tài liệu tuyển sinh đang kích hoạt.", "citations": ["Đoạn 2", "Đoạn 5", "Đoạn 11", "Đoạn 12", "Đoạn 18"]}
  {"variant": "fallback nguyên văn (đối chứng)", "http": 200, "answer": "Chưa tìm thấy thông tin có căn cứ trong tài liệu tuyển sinh đang kích hoạt.", "citations": []}
  ```

---

### 6. Phân tích nguyên nhân gốc & Sửa lỗi (Dành cho người fix)
- **Ghi chú của tester (vị trí nghi ngờ, chưa sửa):** [`app/main.py` dòng 353](https://github.com/Supzxjee/Nhom1_KTPM/blob/81a8a0d/app/main.py#L353) chỉ xóa citations khi `response == FALLBACK`, tức so sánh nguyên văn từng ký tự. Câu trả lời của mô hình khác biệt dù chỉ một ký tự xuống dòng hoặc khoảng trắng sẽ lọt qua phép so sánh này.
- **Commit sửa lỗi:** `fixes #...`
- **Kết quả kiểm thử hồi quy (Retest Result):** Chưa có bản sửa. Sau khi sửa cần chạy RT-B03 (mong đợi citations rỗng ở cả hai biến thể), API-08 và GQ-34...38 với Gemini thật.
