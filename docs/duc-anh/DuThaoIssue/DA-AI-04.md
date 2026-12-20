# [DA-AI-04] Chưa hỏi làm rõ ngành khi câu hỏi chỉ nêu tiếng Anh

**Người phát hiện và review bằng chứng** Codex hỗ trợ Lê Đức Anh.
**Ngày phát hiện** 15/12/2026. **Ngày review lại** 18/12/2026.
**Ca liên quan** BS-05, ngoài 33 lượt GQ. **Yêu cầu** FR-01.04.
**Severity** Medium. **Priority** Medium.
**Trạng thái** Đã review log, bản nháp chờ người dùng duyệt đăng.

## Môi trường
Ứng dụng 0.7.0, app/ đối chiếu main 24f3a0e. FastAPI TestClient trên máy, SQLite tạm, tài liệu DV-SEED-HCMUE_SP. Gemini 3.5 Flash Lite, temperature 0,1, giới hạn 2048 token. Dùng bản TXT trích xuất từ PDF SPS. Cấu hình và mã băm trong AI/env-local.json.

## Các bước tái hiện
1. Chạy ứng dụng cục bộ với nguồn SPS trong môi trường QA riêng và cấu hình Gemini như nhật ký.
2. POST /api/sessions để tạo một phiên mới cho mỗi lượt.
3. POST /api/chat với session_id mới, history_limit bằng 0 và một trong các câu nguyên văn sau.
   - Ngành tiếng Anh tuyển bao nhiêu?
4. Lưu HTTP, body, ngữ cảnh thực sự gửi đi và danh sách citations. Đối chiếu với yêu cầu và tài liệu nguồn.

## Kết quả mong đợi
Hỏi người dùng muốn biết Sư phạm Tiếng Anh hay Ngôn ngữ Anh trước khi chọn chỉ tiêu. Hai ngành có chỉ tiêu khác nhau.

## Kết quả thực tế
HTTP 200, trả câu thiếu căn cứ, không hỏi ngành cần tra cứu. Không có con số tuyển sinh bị bịa trong phản hồi.

**Tần suất** 1/1 lượt quan sát bổ sung.

## Căn cứ và minh chứng
SRS 1.2 FR-01.04. PDF trang 16–17 và 22 cho hai ngành.
- [API/BS-05.json](../API/BS-05.json)

## Ảnh hưởng
Người dùng chưa được hướng dẫn bổ sung thông tin để tiếp tục câu hỏi.

## Nhận xét từ bằng chứng
Chưa xác định. Một quan sát chỉ phản ánh lượt đã ghi, chưa xác định tần suất ở các cấu hình khác.

## Kiểm tra sau sửa
Lặp lại câu mơ hồ trong ba phiên mới theo FR-01.04. Chạy đối chứng hai câu nêu đầy đủ tên ngành. Cần giữ quy tắc hỏi lại thống nhất khi đánh giá.
