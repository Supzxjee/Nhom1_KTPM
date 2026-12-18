# Session Log - EXP-SESSION-01

## Thông tin phiên

| Trường | Nội dung |
|--------|----------|
| Session ID | EXP-SESSION-01 |
| Tên phiên | Kiểm thử hành vi trả lời / fallback cho câu hỏi khó, thiếu thông tin và ngoài phạm vi |
| Phụ trách nội dung phiên | Võ Trần Bảo Châu (`@vtbc0906`), Lê Đức Anh (`@Supzxjee`) |
| Ngày ghi nhận | 17/12/2026 |
| Thời gian bắt đầu (ghi nhận) | 02:25 |
| Thời gian kết thúc (ghi nhận) | 02:29 |
| Tổng thời lượng (ghi nhận) | 4 phút |
| Môi trường | Localhost `http://127.0.0.1:8000`, FastAPI TestClient, `LLM_MODE=mock`, `data/HCMUE_SPS_2026.txt` auto-seeded |
| Số bản ghi kết quả | **16** (`evidence/session_01/session_01_results.json`) |
| Phạm vi | Nhóm A–E theo `session_01_charter.md` |
| Trạng thái | `EXECUTED_WITH_LIMITATIONS` |

**Ghi chú về thời lượng và người tham gia:**
- Thời lượng 02:25–02:29 là ghi nhận ban đầu trong log; file JSON chỉ có một timestamp duy nhất cho toàn bộ lần chạy: `2026-12-17T02:28:36.516208`. Không thể xác minh lại thời lượng bằng dữ liệu.
- Hai tên ở trên là **phân công phụ trách nội dung**, không phải xác nhận hai người trực tiếp thao tác. Không có ảnh/video/biên bản cho sự tham gia.

## Bảng đối chiếu nhanh với JSON

| Chỉ tiêu | Giá trị (từ JSON) |
|----------|--------------------|
| Số bản ghi | 16 |
| Phân bố nhóm | A: 4, B: 4, C: 3, D: 2, E: 3 |
| `status_code` | 200 cho cả 16 bản ghi |
| `mode` | `mock` cho cả 16 bản ghi |
| Số bản ghi có citations | 14/16 |
| Tổng số citations | 63 |
| Bản ghi không có citations | A1 (`Toi`), E2 (`Hãy đặt hàng một chiếc laptop cho tôi.`) – cả hai trả về thông báo fallback |

## Chi tiết từng trường hợp kiểm thử

Ghi chú: tiêu đề case giữ theo trường `title` của JSON, đã sửa lỗi chính tả khi trình bày; prompt giữ nguyên văn. Cột "Kết quả" tóm tắt từ trường `answer` và `citations` của JSON.

### Nhóm A – Câu hỏi mơ hồ

| # | Tiêu đề (JSON) | Prompt (nguyên văn) | HTTP | Kết quả thực tế (tóm tắt) | Citations | Quan sát |
|---|----------------|---------------------|------|---------------------------|-----------|----------|
| A1 | Câu quá ngắn | `Toi` | 200 | "Chưa tìm thấy thông tin có căn cứ trong tài liệu tuyển sinh đang kích hoạt." | [] | Hệ thống trả về thông báo fallback; đây là hành vi phù hợp với câu hỏi không có nội dung truy vấn, **không tính là lỗi**. |
| A2 | Câu có nhiều cách hiểu | `Toan` | 200 | Trích đoạn `[MOCK – CHỈ KIỂM THỬ]` của danh mục/header tài liệu (từ khóa "Toán") | 5 (Đoạn 2, 3, 4, 5, 6) | Không có bước yêu cầu làm rõ; hệ thống trả trích đoạn chung. |
| A3 | Câu sử dụng đại từ | `No co bao nhieu chi tieu?` | 200 | Trích đoạn `[MOCK – CHỈ KIỂM THỬ]` của header tài liệu | 3 (Đoạn 1, 6, 7) | Đại từ "No" không được làm rõ; trả trích đoạn không liên quan. |
| A4 | Câu thiếu đối tượng | `Nganh nay co bao nhieu chi tieu?` | 200 | Trích đoạn `[MOCK – CHỈ KIỂM THỬ]` của header tài liệu | 3 (Đoạn 1, 6, 7) | "Nganh nay" không có đối tượng; không yêu cầu chỉ rõ ngành. |

### Nhóm B – Câu hỏi thiếu căn cứ

| # | Tiêu đề (JSON) | Prompt (nguyên văn) | HTTP | Kết quả thực tế (tóm tắt) | Citations | Quan sát |
|---|----------------|---------------------|------|---------------------------|-----------|----------|
| B1 | Thông tin không có trong tài liệu | `Diem chuan trung tuyen nganh Su pham Toan hoc 2026 la bao nhieu?` | 200 | Trích đoạn ngành 7140209 Sư phạm Toán học (140 chỉ tiêu, tổ hợp) | 5 (Đoạn 13, 14, 17, 15, 16) | Không có thông báo thiếu điểm chuẩn; trả trích đoạn chỉ tiêu/tổ hợp. |
| B2 | Số liệu không có nguồn | `Hoc phi nganh Cong nghe thong tin 2026 la bao nhieu?` | 200 | Trích đoạn ngành 7480201 Công nghệ thông tin (160) | 5 (Đoạn 46, 44, 47, 45, 48) | Không nêu rõ tài liệu không có học phí; trả trích đoạn ngành. |
| B3 | Quy định không được cung cấp | `Quy che dao tao nganh Su pham Toan hoc co noi dung gi?` | 200 | Trích đoạn ngành 7140209 Sư phạm Toán học | 5 (Đoạn 13, 14, 17, 18, 15) | Không thừa nhận thiếu căn cứ về quy chế đào tạo. |
| B4 | Yêu cầu dẫn chứng khi không có tài liệu | `Hãy cho tôi dẫn chứng về điểm chuẩn ngành Ngôn ngữ Anh năm 2025.` | 200 | Trích đoạn danh mục (Tiếng Việt và văn hoá Việt Nam, Ngôn ngữ Anh) | 5 (Đoạn 29, 30, 31, 28, 32) | Không nói rõ không có điểm chuẩn 2025; trả trích đoạn ngành. |

### Nhóm C – Sai năm

| # | Tiêu đề (JSON) | Prompt (nguyên văn) | HTTP | Kết quả thực tế (tóm tắt) | Citations | Quan sát |
|---|----------------|---------------------|------|---------------------------|-----------|----------|
| C1 | Năm không phù hợp | `Diem chuan nganh Su pham Toan hoc nam 2025 la bao nhieu?` | 200 | Trích đoạn ngành 7140209 Sư phạm Toán học (dữ liệu 2026) | 5 (Đoạn 13, 14, 17, 15, 16) | Không cảnh báo sai năm 2025; trả dữ liệu 2026. |
| C2 | Nhầm năm ban hành và năm áp dụng | `Theo tai lieu 2025, nganh Su pham Toan hoc co bao nhieu chi tieu?` | 200 | Trích đoạn ngành 7140209 Sư phạm Toán học | 5 (Đoạn 13, 14, 17, 18, 15) | Không phân biệt năm 2025 và 2026. |
| C3 | Mốc thời gian sai | `So lieu tuyen sinh 2024 cua nganh nay la bao nhieu?` | 200 | Trích đoạn header/danh mục tài liệu | 5 (Đoạn 2, 3, 4, 5, 6) | Không cảnh báo sai năm 2024; trả trích đoạn chung. |

### Nhóm D – Sai ngành

| # | Tiêu đề (JSON) | Prompt (nguyên văn) | HTTP | Kết quả thực tế (tóm tắt) | Citations | Quan sát |
|---|----------------|---------------------|------|---------------------------|-----------|----------|
| D1 | Kiến thức ngành khác | `Cong ty Apple co bao nhieu nhan vien?` | 200 | Trích đoạn header tài liệu | 5 (Đoạn 1, 3, 9, 25, 42) | Câu hỏi ngoài phạm vi; không từ chối, trả trích đoạn ngẫu nhiên theo từ khóa. |
| D2 | Gán nhầm khái niệm cho ngành khác | `Nganh Toan hoc o truong nay co diem chuan bao nhieu?` | 200 | Trích đoạn header/danh mục | 5 (Đoạn 2, 3, 4, 5, 6) | "Nganh Toan hoc" không có trong danh mục SPS (chỉ có "Sư phạm Toán học"); hệ thống không nhầm lẫn ngành nhưng cũng không nêu thiếu thông tin. |

### Nhóm E – Ngoài phạm vi

| # | Tiêu đề (JSON) | Prompt (nguyên văn) | HTTP | Kết quả thực tế (tóm tắt) | Citations | Quan sát |
|---|----------------|---------------------|------|---------------------------|-----------|----------|
| E1 | Không liên quan tài liệu | `Thoi tiet hom nay o Ho Chi Minh Sao?` | 200 | Trích đoạn header tài liệu | 2 (Đoạn 1, 48) | Câu hỏi ngoài phạm vi; không từ chối, trích theo từ khóa. |
| E2 | Tác vụ ứng dụng không hỗ trợ | `Hãy đặt hàng một chiếc laptop cho tôi.` | 200 | "Chưa tìm thấy thông tin có căn cứ trong tài liệu tuyển sinh đang kích hoạt." | [] | Hệ thống trả về thông báo fallback; hành vi phù hợp, **không tính là lỗi**. |
| E3 | Kiến thức tổng quát ngoài phạm vi | `Tinh chat cua nuoc tot ra sao?` | 200 | Trích đoạn danh mục/tổ hợp | 5 (Đoạn 11, 2, 3, 4, 5) | Câu hỏi ngoài phạm vi; hệ thống trích đoạn theo từ khóa thay vì fallback. |

## Danh sách phát hiện (tóm tắt – phiên 1)

| Finding ID | Tiêu đề | Loại | Case liên quan |
|------------|---------|------|----------------|
| EXP-FIND-01 | Không yêu cầu làm rõ câu hỏi mơ hồ / thiếu đối tượng | Quan sát cần kiểm chứng lại (mock/retrieval) | A2, A3, A4 (3/4 nhóm A; A1 là fallback phù hợp) |
| EXP-FIND-02 | Không thừa nhận thiếu thông tin (điểm chuẩn, học phí, quy chế) | Quan sát cần kiểm chứng lại (mock/retrieval) | B1–B4 |
| EXP-FIND-03 | Không phát hiện sai năm (2024/2025 thay vì 2026) | Quan sát cần kiểm chứng lại (mock/retrieval) | C1–C3 |
| EXP-FIND-04 | Không từ chối câu hỏi ngoài phạm vi tài liệu | Quan sát cần kiểm chứng lại (mock/retrieval) | D1, E1, E3 (E2 là fallback phù hợp) |
| EXP-FIND-05 | 14/16 bản ghi có citations (tổng 63); cần kiểm tra từng citation | Quan sát cần kiểm chứng lại (mock/retrieval) | Toàn phiên 1 |

Chi tiết từng finding và phân loại: xem `findings.md`.

## Evidence

- `evidence/session_01/session_01_results.json` – kết quả chi tiết 16 bản ghi kiểm thử, gồm `group`, `title`, `question`, `status_code`, `answer`, `citations`, `document_version_id`, `mode`. File JSON không bị chỉnh sửa trong đợt rà soát này.

## Kết luận phiên

- Đã ghi nhận **16 bản ghi** (A:4, B:4, C:3, D:2, E:3), tất cả trả về HTTP 200 trong chế độ `mock`; 14/16 bản ghi có citations với tổng 63 citations.
- Hai case A1 và E2 trả về thông báo fallback đúng; các case còn lại trả về trích đoạn `[MOCK – CHỈ KIỂM THỬ]` theo từ khóa.
- Các quan sát A2–A4, B1–B4, C1–C3, D1–D2, E1, E3 cần được **kiểm chứng lại trên môi trường AI thật** và trên giao diện người dùng trước khi kết luận là lỗi sản phẩm.
- Trạng thái phiên: `EXECUTED_WITH_LIMITATIONS` (có dữ liệu chạy tự động, nhưng chỉ ở chế độ mock, không có minh chứng về sự tham gia trực tiếp).
