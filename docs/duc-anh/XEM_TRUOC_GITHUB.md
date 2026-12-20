# Nội dung chuẩn bị đăng sau khi Đức Anh duyệt

Chưa có thay đổi GitHub nào được thực hiện trong đợt này.

## Tệp

Đăng bộ Excel và minh chứng vào docs/duc-anh/. File Excel tại docs/duc-anh/HoSoKiemThu_DucAnh.xlsx. Thêm docs/SRS_HCMUE_Chatbot_v1.2.md để đáp ứng tham chiếu có sẵn từ bộ GQ.

Giữ nguyên docs/golden_questions.csv, mã app/, các file của Châu/Lâm và Excel gốc docs/HoSoKiemThu_Nhom01.xlsx. Bộ của Đức Anh được đặt trong thư mục riêng, có liên kết nguồn đến các nhánh đã review.

Danh sách chính xác từng tệp được ghi ở manifest_github.json, gồm đường dẫn đích và SHA-256. Kiểm tra lại remote trước khi đăng để xử lý thay đổi phát sinh.

## Bốn issue lỗi

| Mã | Nội dung | Tần suất quan sát |
|---|---|---|
| DA-AI-01 | Không trả lời mã SPS và tên trường có trong tài liệu | 6/6 |
| DA-AI-02 | Không xác định được tổng 48 mục TT | 3/3 |
| DA-AI-03 | Dẫn Đoạn 20 ngoài ngữ cảnh | 1/3 |
| DA-AI-04 | Không hỏi rõ ngành tiếng Anh | 1 lượt riêng |

Nội dung đầy đủ nằm trong DuThaoIssue/DA-AI-01.md đến DA-AI-04.md. Dùng các mã DA-AI để tránh trùng BUG-07 và BUG-08 hiện có. Đối chiếu lỗi hiện có lần nữa trước khi tạo để tránh báo trùng.

## Ghi kết quả vào bốn issue giao việc

Sau khi file được đăng, bổ sung đường dẫn bộ bàn giao và số liệu vào #1, #13, #19, #20. Nội dung dự kiến ở DuThaoIssue/Cap_nhat_4_issue.md. Trạng thái issue không tự xác nhận một người đã trực tiếp chạy các ca chưa có log.
