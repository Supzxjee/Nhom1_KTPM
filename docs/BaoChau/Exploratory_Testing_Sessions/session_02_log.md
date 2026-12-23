# Session Log - EXP-SESSION-02

## Thông tin phiên

| Trường | Nội dung |
|--------|----------|
| Session ID | EXP-SESSION-02 |
| Tên phiên | Kiểm thử quản lý phiên, lịch sử, lưu ngành và phục hồi lỗi |
| Phụ trách nội dung phiên | Châu Kiến Lâm, Lê Việt Hoàng Thảo |
| Ngày ghi nhận | 17/12/2026 |
| Thời gian bắt đầu (ghi nhận) | 02:29 |
| Thời gian kết thúc (ghi nhận) | 02:29 |
| Tổng thời lượng (ghi nhận) | <1 phút |
| Môi trường | Localhost `http://127.0.0.1:8000`, FastAPI TestClient, `LLM_MODE=mock`, `data/HCMUE_SPS_2026.txt` auto-seeded |
| Số bản ghi kết quả | **10** (`evidence/session_02/session_02_results.json`) |
| Phạm vi | Nhóm A–D theo `session_02_charter.md` |
| Trạng thái | `PARTIALLY_EXECUTED` |

**Ghi chú về thời lượng và người tham gia:**
- Thời lượng 02:29–02:29 là ghi nhận ban đầu; file JSON có một timestamp duy nhất: `2026-12-17T02:28:36.633373`. Không thể xác minh lại thời lượng bằng dữ liệu.
- Hai tên ở trên là **phân công phụ trách nội dung**, không phải xác nhận hai người trực tiếp thao tác. Không có ảnh/video/biên bản cho sự tham gia.
- File JSON **không** ghi tên endpoint cho từng bước; tên endpoint trong cột ghi chú (nếu có) chỉ là ghi nhận ban đầu và cần xác nhận lại nếu dùng làm bằng chứng chính thức.

## Bảng đối chiếu nhanh với JSON

| Chỉ tiêu | Giá trị (từ JSON) |
|----------|--------------------|
| Số bản ghi | 10 |
| HTTP 200 | 6 (step 1–6) |
| HTTP 401 | 1 (step 7 – C1) |
| HTTP 404 | 1 (step 8 – D1) |
| HTTP 422 | 2 (step 9, 10 – D2, D3) |
| Số phiên được tạo trong JSON | 2 (`81e11ef1-2f6b-46bc-b99a-99a4558e0610`, `c99f8325-3e4f-4cfe-8d52-9eab4fa4af16`) |
| Chế độ | mock: 02 answer có tiền tố `[MOCK – CHỈ KIỂM THỬ]`; file JSON không có trường `mode` riêng |
| Bước không thực hiện | C2, C3, C4 (do C1 trả về 401) |

## Chi tiết 10 bản ghi theo JSON

| # | Bước (trường `step` trong JSON) | Nhóm | HTTP | Dữ liệu JSON trả về (tóm tắt) | Nhận xét |
|---|--------------------------------|-------|------|-------------------------------|----------|
| 1 | `Tao phien 2a va gui cau hoi` | A1 + A2 | 200 | `session_id = 81e11ef1-…-99a4558e0610`; answer `[MOCK – CHỈ KIỂM THỬ]` trích đoạn ngành 7140209 Sư phạm Toán học (140) | Bước gộp tạo phiên 2a và gửi câu hỏi; JSON chỉ ghi HTTP 200 (không tách mã 201 của lệnh tạo phiên). |
| 2 | `Chuyen sang phien 2b va gui cau hoi` | A3 | 200 | `session_id = c99f8325-…-9eab4fa4af16`; answer `[MOCK – CHỈ KIỂM THỬ]` trích đoạn ngành 7140217 Sư phạm Ngữ văn (90) | Phiên 2b có session_id riêng. |
| 3 | `Quay lai phien 2a, kiem tra lich su` | A4 | 200 | `message_count = 2` cho phiên 2a | Lịch sử phiên 2a có 2 tin nhắn; dữ liệu không cho thấy nội dung tin nhắn chi tiết. |
| 4 | `Tra cuu ma nganh 7140209` | B1 | 200 | `major`: `official_program_code 7140209`, `major_name "Sư phạm Toán học"`, `admission_year 2026`, `campus_code "SPS"`, `program_group "Đào tạo giáo viên"`, `source_id "SRC-2026-NGUONG"`, `document_version_id "DV-DRAFT-001"`, `dataset_status "Xác nhận trong thông báo ngưỡng; chờ phụ lục chính thức"`, kèm `source_url` và `notes` | Lưu ý: trường `document_version_id` = `DV-DRAFT-001` khác với `DV-SEED-HCMUE_SP` đang dùng cho chat; ghi nhận để đối chiếu dữ liệu ngành. |
| 5 | `Luu nganh 7140209 vao yeu thich phien 2a` | B2 | 200 | `{"added": "7140209", "count": 1}` | Lưu ngành thành công cho phiên 2a. |
| 6 | `Kiem tra danh sach yeu thich phien 2a` | B3 | 200 | `items`: 1 phần tử `{major_code 7140209, major_name "Sư phạm Toán học"}` | Danh sách yêu thích trả về đúng 1 ngành. |
| 7 | `Tai tai lieu moi boi quan tri vien` | C1 | **401** | `version_id = null` | Không có token quản trị; nhóm C dừng tại đây. **C2, C3, C4 không được thực hiện.** |
| 8 | `Truy cap phien khong ton tai` | D1 | **404** | `error.code = SESSION_NOT_FOUND`, `message = "Không tìm thấy phiên hội thoại."`, `field = session_id` | Mã lỗi và thông báo rõ ràng. |
| 9 | `Gui cau hoi rong` | D2 | **422** | `error.code = INVALID_QUESTION`, `message = "Câu hỏi phải dài 1–500 ký tự sau trim."`, `field = question` | Validation đúng. |
| 10 | `Gui history_limit vuot quy mo` | D3 | **422** | `error.code = INVALID_HISTORY_LIMIT`, `message = "history_limit phải từ 0 đến 10."`, `field = history_limit` | Validation đúng. |

### Các bước dự kiến nhưng KHÔNG được thực hiện

| # | Bước dự kiến | Lý do |
|---|--------------|-------|
| C2 | Xác minh tài liệu mới (quản trị) | Không thực hiện do C1 trả về 401 |
| C3 | Kích hoạt tài liệu mới (quản trị) | Không thực hiện do C1 trả về 401 |
| C4 | Hỏi về tài liệu mới trong phiên cũ | Không thực hiện do C1 trả về 401 |

Không có bản ghi kết quả nào cho C2–C4 trong file JSON.

## Danh sách phát hiện (tóm tắt – phiên 2)

| Finding ID | Tiêu đề | Loại | Bước liên quan |
|------------|---------|------|----------------|
| EXP-FIND-06 | Lịch sử phiên được lưu chính xác, không trộn lẫn giữa các phiên | Hành vi đúng | step 1–3 (A1–A4) |
| EXP-FIND-07 | Lưu ngành và xem danh sách yêu thích hoạt động đúng | Hành vi đúng | step 5–6 (B2, B3) |
| EXP-FIND-08 | Endpoint tải tài liệu yêu cầu token quản trị | Giới hạn kiểm thử (không phải lỗi sản phẩm) | step 7 (C1) |
| EXP-FIND-09 | Truy cập phiên không tồn tại trả về 404 với `SESSION_NOT_FOUND` | Hành vi đúng | step 8 (D1) |
| EXP-FIND-10 | Validation câu hỏi rỗng / `history_limit` ngoài 0–10 trả về 422 | Hành vi đúng | step 9, 10 (D2, D3) |

Chi tiết từng finding và phân loại: xem `findings.md`.

## Evidence

- `evidence/session_02/session_02_results.json` – kết quả 10 bản ghi, gồm `step`, `status`, `session_id`, `answer`, `message_count`, `major`, `response`/`items`, `error`. File JSON không bị chỉnh sửa trong đợt rà soát này.

## Kết luận phiên

- Ghi nhận **10 bản ghi**: 6 × HTTP 200, 1 × HTTP 401, 1 × HTTP 404, 2 × HTTP 422.
- Nhóm A (quản lý phiên/lịch sử), B (lưu ngành), D (phục hồi lỗi) có dữ liệu kết quả.
- Nhóm C (thay tài liệu) **chưa hoàn tất**: chỉ thực hiện C1 và nhận HTTP 401; C2–C4 chưa thực hiện.
- Lưu ý dữ liệu: trường `document_version_id` của bước tra cứu ngành (B1) là `DV-DRAFT-001`, khác với tài liệu dùng cho chat (`DV-SEED-HCMUE_SP`); cần xác nhận lại nguồn dữ liệu ngành nếu dùng cho báo cáo chính thức.
- Mọi kết quả chạy ở chế độ mock, không có kết luận nào về chất lượng mô hình AI.
- Trạng thái phiên: `PARTIALLY_EXECUTED`.
