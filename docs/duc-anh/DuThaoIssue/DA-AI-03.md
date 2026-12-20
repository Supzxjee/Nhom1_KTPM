# [DA-AI-03] Câu trả lời dẫn Đoạn 20 ngoài ngữ cảnh và danh sách nguồn của lượt chạy

**Người phát hiện và review bằng chứng** Codex hỗ trợ Lê Đức Anh.
**Ngày phát hiện** 15/12/2026. **Ngày review lại** 18/12/2026.
**Ca liên quan** GQ-03 lượt 1. **Yêu cầu** FR-01.03.
**Severity** Medium. **Priority** High.
**Trạng thái** Đã review log, bản nháp chờ người dùng duyệt đăng.

## Môi trường
Ứng dụng 0.7.0, app/ đối chiếu main 24f3a0e. FastAPI TestClient trên máy, SQLite tạm, tài liệu DV-SEED-HCMUE_SP. Gemini 3.5 Flash Lite, temperature 0,1, giới hạn 2048 token. Dùng bản TXT trích xuất từ PDF SPS. Cấu hình và mã băm trong AI/env-local.json.

## Các bước tái hiện
1. Chạy ứng dụng cục bộ với nguồn SPS trong môi trường QA riêng và cấu hình Gemini như nhật ký.
2. POST /api/sessions để tạo một phiên mới cho mỗi lượt.
3. POST /api/chat với session_id mới, history_limit bằng 0 và một trong các câu nguyên văn sau.
   - Địa điểm đào tạo được ghi trong tài liệu là gì?
4. Lưu HTTP, body, ngữ cảnh thực sự gửi đi và danh sách citations. Đối chiếu với yêu cầu và tài liệu nguồn.

## Kết quả mong đợi
Trả lời trụ sở chính. Mọi số đoạn được dùng để dẫn nguồn phải thuộc ngữ cảnh đã cấp và hỗ trợ dữ kiện.

## Kết quả thực tế
Đáp án đúng trụ sở chính, nhưng văn bản dẫn các đoạn 2, 18, 20, 27, 49. Ngữ cảnh và mảng citations chỉ gồm 2, 18, 21, 27, 49. Hai lượt sau dẫn Đoạn 2.

**Tần suất** 1/3 lượt.

## Căn cứ và minh chứng
HCMUE_SPS_2026.pdf, trang 1; ngữ cảnh Đoạn 2 trong log.
- [AI/GQ-03-1.json](../AI/GQ-03-1.json)
- [AI/GQ-03-2.json](../AI/GQ-03-2.json)
- [AI/GQ-03-3.json](../AI/GQ-03-3.json)

## Ảnh hưởng
Người đọc không đối chiếu được nguồn Đoạn 20 từ phản hồi. Đây là lỗi dẫn nguồn, dữ kiện địa điểm vẫn đúng.

## Nhận xét từ bằng chứng
Văn bản mô hình nhắc số đoạn ngoài ngữ cảnh. Chưa kết luận nguyên nhân trong sinh câu trả lời hoặc kiểm tra đầu ra.

## Kiểm tra sau sửa
Chạy lại các câu có trích dẫn. Kiểm tra số đoạn trong văn bản với ngữ cảnh và danh sách nguồn. Lưu cả trường hợp không tái hiện do tính biến thiên của mô hình.
