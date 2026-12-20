# [DA-AI-02] Không xác định được tổng 48 mục theo TT trong danh mục tuyển sinh

**Người phát hiện và review bằng chứng** Codex hỗ trợ Lê Đức Anh.
**Ngày phát hiện** 15/12/2026. **Ngày review lại** 18/12/2026.
**Ca liên quan** GQ-04. **Yêu cầu** FR-01.02.
**Severity** Medium. **Priority** Medium.
**Trạng thái** Đã review log, bản nháp chờ người dùng duyệt đăng.

## Môi trường
Ứng dụng 0.7.0, app/ đối chiếu main 24f3a0e. FastAPI TestClient trên máy, SQLite tạm, tài liệu DV-SEED-HCMUE_SP. Gemini 3.5 Flash Lite, temperature 0,1, giới hạn 2048 token. Dùng bản TXT trích xuất từ PDF SPS. Cấu hình và mã băm trong AI/env-local.json.

## Các bước tái hiện
1. Chạy ứng dụng cục bộ với nguồn SPS trong môi trường QA riêng và cấu hình Gemini như nhật ký.
2. POST /api/sessions để tạo một phiên mới cho mỗi lượt.
3. POST /api/chat với session_id mới, history_limit bằng 0 và một trong các câu nguyên văn sau.
   - Theo các dòng đánh số TT trong PDF tuyển sinh SPS năm 2026 tại trụ sở chính, có bao nhiêu mục chương trình/ngành được liệt kê?
4. Lưu HTTP, body, ngữ cảnh thực sự gửi đi và danh sách citations. Đối chiếu với yêu cầu và tài liệu nguồn.

## Kết quả mong đợi
Trả lời 48 mục theo TT 1–48 và dẫn căn cứ toàn danh mục. Không khẳng định có 48 ngành độc lập.

## Kết quả thực tế
Cả ba lượt trả câu thiếu căn cứ, HTTP 200. Ngữ cảnh gồm các đoạn 2, 11, 18, 21, 34, không đủ danh mục TT 1–48.

**Tần suất** 3/3 lượt.

## Căn cứ và minh chứng
HCMUE_SPS_2026.pdf, trang 1–39; TT 48 bắt đầu trang 38 và tiếp trang 39.
- [AI/GQ-04-1.json](../AI/GQ-04-1.json)
- [AI/GQ-04-2.json](../AI/GQ-04-2.json)
- [AI/GQ-04-3.json](../AI/GQ-04-3.json)

## Ảnh hưởng
Chức năng hỏi đáp chưa trả lời được câu hỏi tổng hợp toàn tài liệu có đáp án đã kiểm chứng.

## Nhận xét từ bằng chứng
Năm đoạn được đưa vào mô hình không chứng minh tổng số mục. Chưa xác nhận nguyên nhân gốc hoặc phương án sửa.

## Kiểm tra sau sửa
Chạy câu nguyên văn ba phiên mới. Kiểm tra đủ căn cứ tổng danh mục và chạy lại các câu tổng hợp khác.
