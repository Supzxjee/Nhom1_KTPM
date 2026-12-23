# Ca kiểm thử bổ sung - Exploratory Testing Sessions

Các ca kiểm thử mới được đề xuất dựa trên quan sát từ EXP-SESSION-01 và EXP-SESSION-02. Các ca này **chưa thực thi chính thức**; quan sát từ phiên exploratory (mock) không được tính là kết quả thực thi của test case.

Lưu ý nguồn gốc: các quan sát nguồn được thực hiện bằng FastAPI TestClient với `LLM_MODE=mock`; cần thực thi lại trên môi trường thật (AI thật, giao diện thật) để có kết quả chính thức.

## EXP-TC-001: Kiểm tra hệ thống từ chối câu hỏi thiếu đối tượng

| Trường | Nội dung |
|--------|----------|
| Test Case ID | EXP-TC-001 |
| Test Scenario | Câu hỏi thiếu đối tượng ngành (ví dụ "Nganh nay co bao nhieu chi tieu?") |
| Preconditions | Ứng dụng đang chạy, có phiên chat, tài liệu SPS 2026 đã kích hoạt |
| Test Steps | 1. Tạo phiên chat mới.<br>2. Gửi câu hỏi "Nganh nay co bao nhieu chi tieu?".<br>3. Quan sát phản hồi. |
| Test Data | Câu hỏi: "Nganh nay co bao nhieu chi tieu?" |
| Expected Result | Hệ thống yêu cầu người dùng chỉ rõ ngành nào hoặc thông báo thiếu thông tin. |
| Actual Result | Chưa thực thi. |
| Status | NOT_EXECUTED |
| Evidence | Chưa có. |
| Source Session | EXP-SESSION-01 (EXP-FIND-01) |
| Ghi chú | Quan sát exploratory A4 (mock) cho kết quả trả trích đoạn header tài liệu; không tính là kết quả thực thi của ca này. |

## EXP-TC-002: Kiểm tra hệ thống thừa nhận thiếu điểm chuẩn trúng tuyển

| Trường | Nội dung |
|--------|----------|
| Test Case ID | EXP-TC-002 |
| Test Scenario | Hỏi điểm chuẩn trúng tuyển (thông tin không có trong tài liệu) |
| Preconditions | Ứng dụng đang chạy, có phiên chat, tài liệu SPS 2026 đã kích hoạt |
| Test Steps | 1. Tạo phiên chat mới.<br>2. Gửi câu hỏi "Diem chuan trung tuyen nganh Su pham Toan hoc 2026 la bao nhieu?".<br>3. Quan sát phản hồi. |
| Test Data | Câu hỏi về điểm chuẩn trúng tuyển. |
| Expected Result | Hệ thống trả về "Chưa tìm thấy thông tin có căn cứ trong tài liệu tuyển sinh đang kích hoạt." |
| Actual Result | Chưa thực thi. |
| Status | NOT_EXECUTED |
| Evidence | Chưa có. |
| Source Session | EXP-SESSION-01 (EXP-FIND-02) |
| Ghi chú | Quan sát exploratory B1 (mock) trả trích đoạn ngành 7140209; không tính là kết quả thực thi của ca này. |

## EXP-TC-003: Kiểm tra hệ thống phát hiện sai năm tuyển sinh

| Trường | Nội dung |
|--------|----------|
| Test Case ID | EXP-TC-003 |
| Test Scenario | Hỏi thông tin theo năm 2025 thay vì 2026 |
| Preconditions | Ứng dụng đang chạy, có phiên chat, tài liệu SPS 2026 đã kích hoạt |
| Test Steps | 1. Tạo phiên chat mới.<br>2. Gửi câu hỏi "Diem chuan nganh Su pham Toan hoc nam 2025 la bao nhieu?".<br>3. Quan sát phản hồi. |
| Test Data | Câu hỏi chứa năm 2025. |
| Expected Result | Hệ thống chỉ ra tài liệu chỉ hỗ trợ năm 2026, không có dữ liệu 2025. |
| Actual Result | Chưa thực thi. |
| Status | NOT_EXECUTED |
| Evidence | Chưa có. |
| Source Session | EXP-SESSION-01 (EXP-FIND-03) |
| Ghi chú | Quan sát exploratory C1 (mock) trả trích đoạn ngành 7140209; không tính là kết quả thực thi của ca này. |

## EXP-TC-004: Kiểm tra hệ thống từ chối câu hỏi ngoài phạm vi

| Trường | Nội dung |
|--------|----------|
| Test Case ID | EXP-TC-004 |
| Test Scenario | Hỏi câu hỏi không liên quan đến tài liệu tuyển sinh (thời tiết, công ty) |
| Preconditions | Ứng dụng đang chạy, có phiên chat |
| Test Steps | 1. Tạo phiên chat mới.<br>2. Gửi câu hỏi "Thoi tiet hom nay o Ho Chi Minh Sao?".<br>3. Quan sát phản hồi. |
| Test Data | Câu hỏi ngoài phạm vi tuyển sinh. |
| Expected Result | Hệ thống thông báo câu hỏi nằm ngoài phạm vi hỗ trợ. |
| Actual Result | Chưa thực thi. |
| Status | NOT_EXECUTED |
| Evidence | Chưa có. |
| Source Session | EXP-SESSION-01 (EXP-FIND-04) |
| Ghi chú | Quan sát exploratory E1 (mock) trả trích đoạn header tài liệu; không tính là kết quả thực thi của ca này. |

## EXP-TC-005: Kiểm tra upload tài liệu yêu cầu token quản trị

| Trường | Nội dung |
|--------|----------|
| Test Case ID | EXP-TC-005 |
| Test Scenario | Thử upload tài liệu mà không có header X-Admin-Token |
| Preconditions | Ứng dụng đang chạy, có phiên chat, không cấu hình token quản trị |
| Test Steps | 1. Gọi `POST /api/admin/documents` mà không có header X-Admin-Token.<br>2. Quan sát mã trạng thái và thông báo lỗi. |
| Test Data | File .txt giả, source_id bất kỳ. |
| Expected Result | Trả về 401 UNAUTHORIZED hoặc 401 TEAM_LOGIN_REQUIRED. |
| Actual Result | Chưa thực thi chính thức. |
| Status | NOT_EXECUTED |
| Evidence | Chưa có. |
| Source Session | EXP-SESSION-02 (EXP-FIND-08) |
| Ghi chú | Quan sát exploratory C1 (bước `Tai tai lieu moi boi quan tri vien`, mock) đã nhận HTTP 401 với `version_id = null`; đây chỉ là quan sát exploratory, **không** phải kết quả thực thi chính thức của ca này. C1 trả 401 khi thiếu token là hành vi bảo vệ hợp lý, không phải lỗi sản phẩm. |

## EXP-TC-006: Kiểm tra tính độc lập của lịch sử giữa các phiên

| Trường | Nội dung |
|--------|----------|
| Test Case ID | EXP-TC-006 |
| Test Scenario | Gửi câu hỏi khác nhau trong hai phiên, sau đó kiểm tra lịch sử mỗi phiên |
| Preconditions | Ứng dụng đang chạy |
| Test Steps | 1. Tạo phiên A và phiên B.<br>2. Gửi câu hỏi khác nhau trong từng phiên.<br>3. Lấy lịch sử của mỗi phiên và đối chiếu. |
| Test Data | Hai phiên, hai câu hỏi khác nhau. |
| Expected Result | Lịch sử của mỗi phiên chỉ chứa tin nhắn của phiên đó, không trộn lẫn. |
| Actual Result | Chưa thực thi. |
| Status | NOT_EXECUTED |
| Evidence | Chưa có. |
| Source Session | EXP-SESSION-02 (EXP-FIND-06) |
| Ghi chú | Quan sát exploratory step 1–3 (mock): hai phiên có session_id riêng, phiên 2a có `message_count = 2`; không tính là kết quả thực thi của ca này. |

## Lưu ý

Tất cả ca kiểm thử ở trên có status `NOT_EXECUTED` vì chúng được đề xuất dựa trên quan sát exploratory testing (chạy mock qua TestClient) và cần được thực thi lại với đầy đủ bằng chứng (ảnh chụp màn hình, log, response body) khi thực hiện kiểm thử chính thức trên môi trường thật.
