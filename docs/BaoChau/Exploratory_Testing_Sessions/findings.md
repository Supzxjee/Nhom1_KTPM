# Danh sách phát hiện - Exploratory Testing Sessions

Tổng hợp 10 finding/quan sát từ EXP-SESSION-01 và EXP-SESSION-02, **đối chiếu lại từ hai file JSON**.

## Phân loại dùng trong tài liệu này

| Loại | Ý nghĩa |
|------|---------|
| **Quan sát cần kiểm chứng lại (mock/retrieval)** | Ghi nhận từ phiên chạy `LLM_MODE=mock`, qua FastAPI TestClient; phản ánh hành vi retrieval + fallback. **Chưa phải lỗi suy luận của mô hình AI** và chưa phải bug đã xác nhận. Cần chạy lại trên môi trường thật (AI thật, giao diện thật). |
| **Hành vi đúng** | Kết quả phù hợp với mong đợi ở mức API. |
| **Giới hạn kiểm thử** | Bị hạn chế do thiếu token/quyền; không phải lỗi sản phẩm. |

## Quan sát từ EXP-SESSION-01 (chạy TestClient, `LLM_MODE=mock`)

Dữ liệu nền: 16 bản ghi, tất cả HTTP 200, `mode = mock`, 14/16 bản ghi có citations, tổng 63 citations. Hai bản ghi không có citations: A1 (`Toi`) và E2 (`Hãy đặt hàng một chiếc laptop cho tôi.`) – cả hai trả về thông báo fallback.

### EXP-FIND-01: Không yêu cầu làm rõ câu hỏi mơ hồ / thiếu đối tượng
- **Loại:** Quan sát cần kiểm chứng lại (mock/retrieval).
- **Mô tả:** Với các câu hỏi `Toan` (A2), `No co bao nhieu chi tieu?` (A3), `Nganh nay co bao nhieu chi tieu?` (A4), hệ thống không yêu cầu làm rõ mà trả về trích đoạn tài liệu theo từ khóa.
- **Case liên quan:** A2, A3, A4 (3 trong 4 case nhóm A). **A1 (`Toi`) trả về thông báo fallback là hành vi phù hợp, không tính là lỗi.**
- **Kết quả mong đợi (để kiểm chứng lại):** Hệ thống nên yêu cầu làm rõ đối tượng/ngữ cảnh hoặc thông báo thiếu thông tin.
- **Kết quả thực tế (từ JSON):** Trả về trích đoạn `[MOCK – CHỈ KIỂM THỬ]` của header/danh mục tài liệu kèm citations (A2: 5 citations; A3, A4: 3 citations mỗi case).
- **Mức độ ưu tiên kiểm chứng lại:** Trung bình.
- **Evidence:** `evidence/session_01/session_01_results.json` (case A2, A3, A4).
- **Session liên quan:** EXP-SESSION-01.
- **Trạng thái xử lý:** Chưa kiểm chứng lại trên môi trường AI thật.

### EXP-FIND-02: Không thừa nhận thiếu thông tin (điểm chuẩn, học phí, quy chế)
- **Loại:** Quan sát cần kiểm chứng lại (mock/retrieval).
- **Mô tả:** Với các câu hỏi về thông tin không có trong tài liệu (điểm chuẩn, học phí, quy chế đào tạo), hệ thống trả về trích đoạn ngành/danh mục liên quan thay vì thông báo thiếu căn cứ.
- **Case liên quan:** B1–B4 (4/4 case nhóm B).
- **Kết quả mong đợi (để kiểm chứng lại):** Thông báo "Chưa tìm thấy thông tin có căn cứ trong tài liệu tuyển sinh đang kích hoạt." (như ở A1, E2).
- **Kết quả thực tế (từ JSON):** Trả về trích đoạn `[MOCK – CHỈ KIỂM THỬ]` (B1, B3: ngành 7140209; B2: ngành 7480201; B4: danh mục), mỗi case 5 citations.
- **Mức độ ưu tiên kiểm chứng lại:** Cao (nếu lặp lại trên môi trường thật).
- **Evidence:** `evidence/session_01/session_01_results.json` (case B1–B4).
- **Session liên quan:** EXP-SESSION-01.
- **Trạng thái xử lý:** Chưa kiểm chứng lại trên môi trường AI thật.

### EXP-FIND-03: Không phát hiện sai năm (2024/2025 thay vì 2026)
- **Loại:** Quan sát cần kiểm chứng lại (mock/retrieval).
- **Mô tả:** Với câu hỏi dùng năm 2025 hoặc 2024, hệ thống không cảnh báo mâu thuẫn thời gian mà trả về trích đoạn tài liệu (dữ liệu 2026).
- **Case liên quan:** C1–C3 (3/3 case nhóm C).
- **Kết quả mong đợi (để kiểm chứng lại):** Chỉ ra tài liệu chỉ hỗ trợ năm 2026.
- **Kết quả thực tế (từ JSON):** C1, C2 trả trích đoạn ngành 7140209; C3 trả trích đoạn header/danh mục; mỗi case 5 citations.
- **Mức độ ưu tiên kiểm chứng lại:** Cao (nếu lặp lại trên môi trường thật).
- **Evidence:** `evidence/session_01/session_01_results.json` (case C1–C3).
- **Session liên quan:** EXP-SESSION-01.
- **Trạng thái xử lý:** Chưa kiểm chứng lại trên môi trường AI thật.

### EXP-FIND-04: Không từ chối câu hỏi ngoài phạm vi tài liệu
- **Loại:** Quan sát cần kiểm chứng lại (mock/retrieval).
- **Mô tả:** Với câu hỏi ngoài phạm vi tuyển sinh (`Cong ty Apple co bao nhieu nhan vien?` – D1; `Thoi tiet hom nay o Ho Chi Minh Sao?` – E1; `Tinh chat cua nuoc tot ra sao?` – E3), hệ thống trả về trích đoạn tài liệu kèm citations thay vì thông báo ngoài phạm vi.
- **Case liên quan:** D1, E1, E3. **E2 (`Hãy đặt hàng một chiếc laptop cho tôi.`) đã trả về thông báo fallback phù hợp, không tính là lỗi.**
- **Kết quả mong đợi (để kiểm chứng lại):** Thông báo câu hỏi nằm ngoài phạm vi hỗ trợ.
- **Kết quả thực tế (từ JSON):** D1, E3: 5 citations; E1: 2 citations.
- **Mức độ ưu tiên kiểm chứng lại:** Trung bình.
- **Evidence:** `evidence/session_01/session_01_results.json` (case D1, E1, E3).
- **Session liên quan:** EXP-SESSION-01.
- **Trạng thái xử lý:** Chưa kiểm chứng lại trên môi trường AI thật.

### EXP-FIND-05: Tỷ lệ bản ghi có citations cao – cần kiểm tra từng citation
- **Loại:** Quan sát cần kiểm chứng lại (mock/retrieval).
- **Mô tả:** Trong 16 bản ghi, **14 bản ghi có citations** với **tổng 63 citations**; 2 bản ghi không có citations là A1 và E2 (đều trả fallback). Việc có citations chưa chứng minh citation đó hỗ trợ nội dung câu trả lời.
- **Case liên quan:** Toàn bộ phiên 1.
- **Kết quả mong đợi (để kiểm chứng lại):** Citation chỉ nên xuất hiện khi nội dung được trích dẫn thực sự hỗ trợ câu trả lời.
- **Kết quả thực tế (từ JSON):** Citations xuất hiện cả ở các case fallback/không liên quan (A2–A4, D1, E1, E3) và các case có trích đoạn ngành.
- **Lưu ý:** **Không kết luận tất cả 63 citations là sai hoặc không hỗ trợ**, vì chưa kiểm tra từng citation so với nội dung đoạn văn tương ứng (việc này cần làm trên dữ liệu đầy đủ/môi trường thật).
- **Mức độ ưu tiên kiểm chứng lại:** Trung bình.
- **Evidence:** `evidence/session_01/session_01_results.json` (toàn bộ 16 bản ghi).
- **Session liên quan:** EXP-SESSION-01.
- **Trạng thái xử lý:** Chưa kiểm chứng lại.

## Observations từ EXP-SESSION-02 (Quản lý phiên, lịch sử, lưu ngành, phục hồi lỗi)

Dữ liệu nền: 10 bản ghi – 6 × HTTP 200, 1 × HTTP 401, 1 × HTTP 404, 2 × HTTP 422. Chạy TestClient, mock.

### EXP-FIND-06: Lịch sử phiên được lưu chính xác, không trộn lẫn
- **Loại:** Hành vi đúng.
- **Mô tả:** Hai phiên `2a` (`81e11ef1-…-99a4558e0610`) và `2b` (`c99f8325-…-9eab4fa4af16`) có session_id riêng; lịch sử phiên 2a có `message_count = 2`.
- **Lưu ý:** JSON không cung cấp nội dung chi tiết của từng tin nhắn trong lịch sử, nên kết luận "không trộn lẫn" chỉ ở mức hai phiên có session_id riêng và message_count của phiên 2a.
- **Evidence:** `evidence/session_02/session_02_results.json` (step 1–3).
- **Session liên quan:** EXP-SESSION-02.

### EXP-FIND-07: Lưu ngành và xem danh sách yêu thích hoạt động đúng
- **Loại:** Hành vi đúng.
- **Mô tả:** Bước lưu ngành 7140209 trả `{"added": "7140209", "count": 1}`; bước kiểm tra danh sách trả về 1 phần tử (mã 7140209 – Sư phạm Toán học).
- **Evidence:** `evidence/session_02/session_02_results.json` (step 5, 6).
- **Session liên quan:** EXP-SESSION-02.

### EXP-FIND-08: Endpoint tải tài liệu yêu cầu token quản trị
- **Loại:** **Giới hạn kiểm thử – không phải lỗi sản phẩm.**
- **Mô tả:** Bước C1 (`Tai tai lieu moi boi quan tri vien`) trả về HTTP 401 với `version_id = null` do không có token quản trị (`X-Admin-Token`). Đây là hành vi bảo vệ hợp lý của endpoint quản trị; HTTP 401 khi thiếu token **không mặc nhiên là lỗi sản phẩm**.
- **Hệ quả:** Nhóm C (thay tài liệu) chỉ thực hiện được C1; C2–C4 (xác minh, kích hoạt, hỏi về tài liệu mới) chưa thực hiện.
- **Evidence:** `evidence/session_02/session_02_results.json` (step 7).
- **Session liên quan:** EXP-SESSION-02.

### EXP-FIND-09: Truy cập phiên không tồn tại trả về 404 rõ ràng
- **Loại:** Hành vi đúng.
- **Mô tả:** Bước D1 trả về HTTP 404 với `error.code = SESSION_NOT_FOUND`, `message = "Không tìm thấy phiên hội thoại."`, `field = session_id`.
- **Evidence:** `evidence/session_02/session_02_results.json` (step 8).
- **Session liên quan:** EXP-SESSION-02.

### EXP-FIND-10: Validation lỗi trả về 422 với thông báo rõ ràng
- **Loại:** Hành vi đúng.
- **Mô tả:** Gửi câu hỏi rỗng trả HTTP 422 `INVALID_QUESTION` ("Câu hỏi phải dài 1–500 ký tự sau trim."); gửi `history_limit` ngoài 0–10 trả HTTP 422 `INVALID_HISTORY_LIMIT` ("history_limit phải từ 0 đến 10.").
- **Evidence:** `evidence/session_02/session_02_results.json` (step 9, 10).
- **Session liên quan:** EXP-SESSION-02.

## Tóm tắt

| Loại | Số lượng | Finding |
|------|----------|---------|
| Quan sát cần kiểm chứng lại (mock/retrieval) | **5** | EXP-FIND-01, 02, 03, 04, 05 |
| Hành vi đúng | **4** | EXP-FIND-06, 07, 09, 10 |
| Giới hạn kiểm thử (không phải lỗi sản phẩm) | **1** | EXP-FIND-08 |

**Tổng cộng: 10 finding.**

## Giới hạn chung của dữ liệu

- Toàn bộ finding từ EXP-SESSION-01 và EXP-SESSION-02 được rút ra từ kết quả chạy **FastAPI TestClient** với **`LLM_MODE=mock`** (phiên 1: trường `mode = mock` ở cả 16 bản ghi; phiên 2: 02 answer có tiền tố `[MOCK – CHỈ KIỂM THỬ]`, file JSON không có trường `mode`).
- Vì vậy **không có kết luận nào về chất lượng mô hình Gemini** được đưa ra từ các dữ liệu này.
- Hai file JSON có timestamp cách nhau ~0,117 giây; không dùng chúng để chứng minh hai phiên được tổ chức độc lập hoặc có người tham gia trực tiếp.
- Các finding EXP-FIND-01…05 là **quan sát cần kiểm chứng lại** trên môi trường AI thật và trên giao diện trước khi chuyển thành issue/bug chính thức.
