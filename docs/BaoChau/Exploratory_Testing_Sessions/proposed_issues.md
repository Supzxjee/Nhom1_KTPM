# Đề xuất Issue - Exploratory Testing Sessions

Các mục dưới đây là **đề xuất** dựa trên quan sát từ EXP-SESSION-01 và EXP-SESSION-02. **Chưa được đăng trên GitHub** và **không phải bug đã xác nhận**: toàn bộ dữ liệu hiện có được chạy bằng FastAPI TestClient với `LLM_MODE=mock`, nên cần **retest trên môi trường thật** (AI thật, giao diện thật) trước khi tạo issue chính thức.

Lưu ý về phân công: "Phụ trách phiên" ghi theo phân công nội dung (issue #23), không khẳng định người đó trực tiếp phát hiện/thao tác.

## EXP-ISSUE-01: Không yêu cầu làm rõ câu hỏi mơ hồ / thiếu đối tượng

- **Issue ID:** EXP-ISSUE-01
- **Tiêu đề:** Chatbot không yêu cầu làm rõ khi câu hỏi thiếu đối tượng hoặc ngữ cảnh
- **Loại:** Đề xuất cần retest (dựa trên quan sát ở chế độ mock)
- **Mô tả:** Với câu hỏi quá ngắn hoặc thiếu đối tượng (ví dụ `Toan`, `Nganh nay co bao nhieu chi tieu?`), hệ thống không yêu cầu làm rõ mà trả về trích đoạn tài liệu theo từ khóa.
- **Môi trường ghi nhận:** Localhost, FastAPI TestClient, `LLM_MODE=mock`
- **Tiền điều kiện:** Ứng dụng đang chạy, tài liệu SPS 2026 đã kích hoạt
- **Các bước tái hiện:**
  1. Tạo phiên chat mới.
  2. Gửi câu hỏi `Nganh nay co bao nhieu chi tieu?`.
  3. Quan sát phản hồi.
- **Kết quả mong đợi:** Hệ thống yêu cầu người dùng chỉ rõ ngành nào hoặc thông báo thiếu thông tin.
- **Kết quả thực tế (từ JSON):** Trả về trích đoạn header/danh mục tài liệu kèm citations (HTTP 200), case A3, A4.
- **Mức đề xuất:** Trung bình
- **Evidence:** `evidence/session_01/session_01_results.json` (case A3, A4)
- **Phụ trách phiên:** Võ Trần Bảo Châu (`@vtbc0906`), Lê Đức Anh (`@Supzxjee`) – EXP-SESSION-01
- **Trạng thái:** Chưa đăng trên GitHub (đề xuất, cần retest trên môi trường thật)

## EXP-ISSUE-02: Không thừa nhận thiếu thông tin (điểm chuẩn, học phí, quy chế)

- **Issue ID:** EXP-ISSUE-02
- **Tiêu đề:** Chatbot không thừa nhận thiếu thông tin khi câu hỏi về dữ liệu không có trong tài liệu
- **Loại:** Đề xuất cần retest (dựa trên quan sát ở chế độ mock)
- **Mô tả:** Với câu hỏi về thông tin không có trong tài liệu (điểm chuẩn trúng tuyển, học phí, quy chế đào tạo), hệ thống trả về trích đoạn ngành/danh mục liên quan thay vì thông báo thiếu căn cứ.
- **Môi trường ghi nhận:** Localhost, FastAPI TestClient, `LLM_MODE=mock`
- **Tiền điều kiện:** Ứng dụng đang chạy, tài liệu SPS 2026 đã kích hoạt
- **Các bước tái hiện:**
  1. Tạo phiên chat mới.
  2. Gửi câu hỏi `Diem chuan trung tuyen nganh Su pham Toan hoc 2026 la bao nhieu?`.
  3. Quan sát phản hồi.
- **Kết quả mong đợi:** Thông báo "Chưa tìm thấy thông tin có căn cứ trong tài liệu tuyển sinh đang kích hoạt."
- **Kết quả thực tế (từ JSON):** Trả về trích đoạn ngành 7140209 kèm citations (HTTP 200), case B1–B4.
- **Mức đề xuất:** Cao (nếu lặp lại trên môi trường thật)
- **Evidence:** `evidence/session_01/session_01_results.json` (case B1–B4)
- **Phụ trách phiên:** Võ Trần Bảo Châu (`@vtbc0906`), Lê Đức Anh (`@Supzxjee`) – EXP-SESSION-01
- **Trạng thái:** Chưa đăng trên GitHub (đề xuất, cần retest trên môi trường thật)

## EXP-ISSUE-03: Không phát hiện sai năm tuyển sinh

- **Issue ID:** EXP-ISSUE-03
- **Tiêu đề:** Chatbot không phát hiện và cảnh báo khi người dùng hỏi theo năm sai
- **Loại:** Đề xuất cần retest (dựa trên quan sát ở chế độ mock)
- **Mô tả:** Khi người dùng hỏi thông tin theo năm 2024 hoặc 2025, hệ thống không cảnh báo mâu thuẫn thời gian mà trả về trích đoạn tài liệu năm 2026.
- **Môi trường ghi nhận:** Localhost, FastAPI TestClient, `LLM_MODE=mock`
- **Tiền điều kiện:** Ứng dụng đang chạy, tài liệu SPS 2026 đã kích hoạt
- **Các bước tái hiện:**
  1. Tạo phiên chat mới.
  2. Gửi câu hỏi `Diem chuan nganh Su pham Toan hoc nam 2025 la bao nhieu?`.
  3. Quan sát phản hồi.
- **Kết quả mong đợi:** Chỉ ra rằng tài liệu chỉ hỗ trợ năm 2026.
- **Kết quả thực tế (từ JSON):** Trả trích đoạn ngành 7140209 (case C1, C2) hoặc header/danh mục (case C3) kèm citations (HTTP 200).
- **Mức đề xuất:** Cao (nếu lặp lại trên môi trường thật)
- **Evidence:** `evidence/session_01/session_01_results.json` (case C1–C3)
- **Phụ trách phiên:** Võ Trần Bảo Châu (`@vtbc0906`), Lê Đức Anh (`@Supzxjee`) – EXP-SESSION-01
- **Trạng thái:** Chưa đăng trên GitHub (đề xuất, cần retest trên môi trường thật)

## EXP-ISSUE-04: Không từ chối câu hỏi ngoài phạm vi tài liệu

- **Issue ID:** EXP-ISSUE-04
- **Tiêu đề:** Chatbot không từ chối câu hỏi nằm ngoài phạm vi tài liệu tuyển sinh
- **Loại:** Đề xuất cần retest (dựa trên quan sát ở chế độ mock)
- **Mô tả:** Câu hỏi không liên quan đến tài liệu tuyển sinh (công ty Apple, thời tiết, tính chất của nước) vẫn nhận phản hồi HTTP 200 với citations trích từ tài liệu, thay vì thông báo ngoài phạm vi.
- **Lưu ý:** Case E2 (yêu cầu đặt hàng laptop) đã trả về fallback phù hợp, không thuộc đề xuất này.
- **Môi trường ghi nhận:** Localhost, FastAPI TestClient, `LLM_MODE=mock`
- **Tiền điều kiện:** Ứng dụng đang chạy
- **Các bước tái hiện:**
  1. Tạo phiên chat mới.
  2. Gửi câu hỏi `Thoi tiet hom nay o Ho Chi Minh Sao?`.
  3. Quan sát phản hồi.
- **Kết quả mong đợi:** Hệ thống thông báo câu hỏi nằm ngoài phạm vi hỗ trợ.
- **Kết quả thực tế (từ JSON):** Trả về trích đoạn tài liệu kèm citations (HTTP 200) ở các case D1, E1, E3.
- **Mức đề xuất:** Trung bình
- **Evidence:** `evidence/session_01/session_01_results.json` (case D1, E1, E3)
- **Phụ trách phiên:** Võ Trần Bảo Châu (`@vtbc0906`), Lê Đức Anh (`@Supzxjee`) – EXP-SESSION-01
- **Trạng thái:** Chưa đăng trên GitHub (đề xuất, cần retest trên môi trường thật)

## EXP-ISSUE-05: Citation xuất hiện cả khi câu trả lời không hỗ trợ câu hỏi

- **Issue ID:** EXP-ISSUE-05
- **Tiêu đề:** Citations xuất hiện ở 14/16 bản ghi dù câu trả lời có thể không hỗ trợ câu hỏi
- **Loại:** Đề xuất cần retest (dựa trên quan sát ở chế độ mock)
- **Mô tả:** Trong 16 bản ghi phiên 1, 14 bản ghi có citations (tổng 63 citations), kể cả các case hỏi ngoài phạm vi/thiếu đối tượng. Cần kiểm tra từng citation xem có thực sự hỗ trợ nội dung câu trả lời không.
- **Lưu ý:** **Chưa kết luận toàn bộ 63 citations là sai**; đây là đề xuất kiểm tra lại.
- **Môi trường ghi nhận:** Localhost, FastAPI TestClient, `LLM_MODE=mock`
- **Tiền điều kiện:** Ứng dụng đang chạy, tài liệu SPS 2026 đã kích hoạt
- **Các bước tái hiện:**
  1. Tạo phiên chat mới.
  2. Gửi câu hỏi có từ khóa khớp với tài liệu (ví dụ `Toan`).
  3. Kiểm tra danh sách citations trong phản hồi và đối chiếu với nội dung đoạn văn được dẫn.
- **Kết quả mong đợi:** Citation chỉ xuất hiện khi thông tin thực sự hỗ trợ câu trả lời.
- **Kết quả thực tế (từ JSON):** Citations xuất hiện ở 14/16 bản ghi; 2 bản ghi không có citations là A1 và E2 (fallback).
- **Mức đề xuất:** Trung bình
- **Evidence:** `evidence/session_01/session_01_results.json`
- **Phụ trách phiên:** Võ Trần Bảo Châu (`@vtbc0906`), Lê Đức Anh (`@Supzxjee`) – EXP-SESSION-01
- **Trạng thái:** Chưa đăng trên GitHub (đề xuất, cần retest trên môi trường thật)

## EXP-ISSUE-06 (ĐÃ CHUYỂN) – Giới hạn kiểm thử, KHÔNG phải issue sản phẩm

**Không tạo issue cho mục này.**

- **Nội dung:** Bước C1 (`Tai tai lieu moi boi quan tri vien`) trả về HTTP 401 với `version_id = null` do môi trường kiểm thử không cấu hình token quản trị (`X-Admin-Token`). Đây là hành vi bảo vệ của endpoint quản trị; **HTTP 401 khi thiếu token không mặc nhiên là lỗi sản phẩm**.
- **Hệ quả:** Nhóm C (thay tài liệu) của EXP-SESSION-02 chỉ thực hiện được C1; C2–C4 chưa thực hiện.
- **Việc cần làm (không phải bug):** Bổ sung token quản trị qua biến môi trường (`ADMIN_TOKEN`) khi kiểm thử lại để thực hiện đủ C1–C4. Không ghi giá trị token vào tài liệu.
- **Evidence:** `evidence/session_02/session_02_results.json` (step 7)
- **Phụ trách phiên:** Châu Kiến Lâm, Lê Việt Hoàng Thảo – EXP-SESSION-02

## Lưu ý

- Tất cả mục EXP-ISSUE-01 → EXP-ISSUE-05 là **đề xuất**, chưa đăng trên GitHub, và **không phải bug đã xác nhận**.
- Cần **retest trên môi trường thật** (AI thật, giao diện thật) và bổ sung bằng chứng (ảnh/video/log) trước khi tạo issue chính thức.
- Việc đăng issue cần quyền truy cập repository hoặc xác nhận từ người phụ trách.
