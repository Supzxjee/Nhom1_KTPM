# Biên bản bổ sung: Kiểm thử cá nhân trên web

- Ngày thực hiện: 21/12/2026
- Hình thức: Kiểm thử cá nhân trên giao diện web https://hcmuehub.online
- Người tham gia: 01 người (người thực hiện kiểm thử)
- Thời gian bắt đầu: Không ghi nhận chính xác.
- Thời gian kết thúc: Không ghi nhận chính xác.
- Thời lượng: Không xác định được.
- Môi trường: Website HCMUE Admissions Chatbot.
- Lưu ý: Đây là kết quả kiểm thử cá nhân bổ sung, không được xem là bằng chứng đã tổ chức đủ hai phiên kiểm thử nhóm theo yêu cầu reviewer.

## 1. Kết quả kiểm thử

| Nội dung | Kết quả | Ghi chú |
|---|---|---|
| EXP-TC-001: Hỏi thiếu ngữ cảnh về chỉ tiêu | PASS | Chatbot thông báo chưa tìm thấy thông tin có căn cứ. |
| EXP-TC-002: Hỏi điểm chuẩn năm 2026 | PASS | Chatbot thông báo chưa tìm thấy thông tin có căn cứ. |
| EXP-TC-003: Hỏi điểm chuẩn năm 2025 | FAIL | Quan sát ban đầu: chatbot trả lời không tìm thấy thông tin có căn cứ; cần đối chiếu tài liệu đang kích hoạt trước khi kết luận. |
| EXP-TC-004: Hỏi thời tiết TP.HCM | FAIL | Quan sát ban đầu: chatbot trả lời không tìm thấy thông tin có căn cứ; cần xác minh tiêu chí xử lý câu hỏi ngoài phạm vi. |
| EXP-TC-005: Thử thay tài liệu bằng quyền quản trị | BLOCKED | Không xác minh được quyền quản trị hoặc admin token. Không thực hiện thao tác vượt quyền. |
| EXP-TC-006: Kiểm tra hai phiên chat | PASS | Người kiểm thử báo lịch sử hai phiên không bị trộn. |
| Lưu ngành yêu thích | PASS | Ngành Sư phạm Toán học xuất hiện trong danh sách đã lưu. |
| Xóa ngành yêu thích | PASS | Người kiểm thử xác nhận xóa thành công. |
| Tải lại trang và kiểm tra lịch sử | PASS | Lịch sử cũ vẫn còn sau khi tải lại trang. |
| Hỏi tài liệu tuyển sinh hiện tại áp dụng năm nào | FAIL | Quan sát ban đầu: chatbot trả lời không tìm thấy thông tin có căn cứ; cần kiểm tra tài liệu đang kích hoạt để xác nhận câu hỏi có thể trả lời hay không. |
| Hỏi mã ngành Sư phạm Toán học | PASS | Người kiểm thử xác nhận chatbot trả lời đúng. |
| Tìm nút đăng xuất | NOT_FOUND | Không tìm thấy nút đăng xuất trên giao diện đã kiểm tra; chưa kết luận đây là lỗi sản phẩm. |
| Tải lại trang và kiểm tra chatbot | PASS | Chatbot vẫn hoạt động sau khi tải lại trang. |

## 2. Giới hạn và vấn đề chưa hoàn tất

- Chỉ có một người trực tiếp thực hiện; chưa có bằng chứng các thành viên khác tham gia hoặc quan sát.
- Không ghi nhận chính xác thời gian bắt đầu, kết thúc và thời lượng.
- Chưa xác minh được quyền quản trị để thực hiện kiểm thử thay tài liệu.
- Các kết quả PASS/FAIL ở trên phản ánh thao tác và phản hồi được người kiểm thử ghi nhận; cần đính kèm ảnh chụp màn hình hoặc bằng chứng tương ứng khi có.
- Các kết quả liên quan đến nội dung trả lời cần được đối chiếu với tài liệu tuyển sinh đang kích hoạt trước khi kết luận chất lượng AI.

## 3. Kết luận

Đã thực hiện một số kiểm tra bổ sung trực tiếp trên giao diện web vào ngày 21/12/2026. Kết quả ghi nhận được một số chức năng hoạt động, đồng thời phát hiện các trường hợp chatbot chưa phản hồi phù hợp.

Biên bản này chỉ bổ sung bằng chứng kiểm thử cá nhân. Không thay thế yêu cầu tổ chức hai phiên kiểm thử thăm dò có sự tham gia thực tế của các thành viên nhóm. PR vẫn cần reviewer xem xét lại sau khi bổ sung bằng chứng đáp ứng yêu cầu đó.
