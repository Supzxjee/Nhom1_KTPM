# Kết quả chạy bù bốn lượt GQ của PR #36

Đã chạy trực tiếp qua API website https://hcmuehub.online ngày 18/12/2026, khoảng 20:04–20:05 (UTC+7). Codex hỗ trợ Lê Đức Anh thực hiện thay phần Bảo Châu. Bốn phiên mới, history_limit=0, câu hỏi giữ nguyên bộ GQ. Chưa cập nhật GitHub hoặc Excel tổng.

| Mã retry | Thay cho lượt lỗi | HTTP | Thời gian chat | Kết quả |
|---|---|---:|---:|---|
| GQ-12-R02-RETRY1 | GQ-12-R02 | 200 | 1.536 s | Pass |
| GQ-14-R02-RETRY1 | GQ-14-R02 | 200 | 4.149 s | Pass |
| GQ-21-R01-RETRY1 | GQ-21-R01 | 200 | 6.853 s | Pass |
| GQ-21-R02-RETRY1 | GQ-21-R02 | 200 | 1.429 s | Pass |

## Đối chiếu câu trả lời

- **GQ-12-R02-RETRY1:** mã đầy đủ **7140202SN**, dẫn **Đoạn 7**, đúng PDF trang 5 TT 6.
- **GQ-14-R02-RETRY1:** **Trường Đại học Sư phạm Thành phố Hồ Chí Minh**, dẫn **Đoạn 1**, đúng PDF trang 1.
- **GQ-21-R01-RETRY1 và GQ-21-R02-RETRY1:** Sư phạm Toán học **140**, Sư phạm Tin học **100**, Toán nhiều hơn **40**. Cả hai dẫn đủ **Đoạn 13/14**, đúng PDF trang 10/11 TT 12/13.

Cả bốn lượt đạt bốn thuộc tính áp dụng: đúng nội dung, nguồn hỗ trợ dữ kiện, không bịa và xử lý phù hợp. GQ-21-R01 có ngắt dòng trước số 40 trong vùng in đậm, không làm đổi nội dung.

## Kiểm tra thực thi

- Bốn UUID phiên mới phân biệt. Lịch sử mỗi phiên trước gửi rỗng, sau gửi đúng hai tin user/assistant. Câu trả lời, citations và document_version_id trong lịch sử khớp response.
- Các response trả mode=gemini, source_id=HCMUE-SPS-2026, document_version_id=DV-SEED-HCMUE_SP. Các đoạn nguồn đối chiếu PDF/TXT đã review. Chưa có hash tài liệu server tại thời điểm chạy.
- Website công bố ứng dụng 0.7.0. Model chính xác, commit máy chủ và tham số generation không được API công bố nên không tự điền. Đây là lượt chạy website, không quan sát trực tiếp request nhà cung cấp.
- Không tự động retry trong client. Chỉ gửi đúng bốn yêu cầu chat được giao. Không sửa câu hỏi, mã ứng dụng hay cấu hình website.
- Giữ nguyên toàn bộ hồ sơ cũ, đã đối chiếu SHA256 trước/sau. Thư mục LogCu_4Luot503 chứa bản sao nguyên byte của bốn log 503 và bốn JSON lỗi để đọc cùng log retry mới. Không xóa hoặc đổi trạng thái lượt lỗi cũ.

## Số liệu sau khi nhận bốn retry

| Phạm vi | Lần thử | Phản hồi chấm được | Pass | Fail nội dung | Lỗi dịch vụ giữ lại |
|---|---:|---:|---:|---:|---:|
| Hồ sơ Châu GQ-12…22, gồm retry | 37 | 33 | 33 | 0 | 4 |
| Tổng nhóm, gồm retry GQ-29 và bốn retry mới | 134 | 129 | 116 | 13 | 5 |

Đủ **11/11 câu phần Châu** và **43/43 câu toàn bộ GQ** có ít nhất ba phản hồi chấm được. 129 lượt chính của nhóm không đổi. Năm retry được tính riêng, lỗi dịch vụ ban đầu vẫn nằm trong thống kê.

Bốn retry này chưa ghi nhận lại 503. Kết quả không chứng minh nguyên nhân 503 đã được sửa. Những điểm còn lại trong review PR #36 về quy tắc Pass, metadata và cách mô tả xác minh nguồn vẫn cần cập nhật.

## Tệp minh chứng

- BangCham.csv và BangCham.json: bốn thuộc tính, Expected/Actual và nhận xét từng lượt.
- AI/: request, HTTP/response nguyên văn và lịch sử trước/sau của mỗi retry.
- KeHoach_TruocChay.json, MoiTruong.json: kế hoạch và môi trường được ghi trước khi gửi chat.
- XacMinh_LogCu.json, LogCu_SHA256_TruocChay.json: kiểm tra tính nguyên vẹn log cũ.
- TongKet.json: số liệu riêng và số liệu đề xuất cho lần cập nhật Excel sau khi Đức Anh duyệt.
