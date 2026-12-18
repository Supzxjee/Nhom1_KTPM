# [DA-AI-01] Không trả lời được mã tuyển sinh và tên trường dù có trong tài liệu

**Người phát hiện và review bằng chứng** Codex hỗ trợ Lê Đức Anh.
**Ngày phát hiện** 15/12/2026. **Ngày review lại** 18/12/2026.
**Ca liên quan** GQ-01 và GQ-02. **Yêu cầu** FR-01.02.
**Severity** High. **Priority** High.
**Trạng thái** Đã review log, bản nháp chờ người dùng duyệt đăng.

## Môi trường
Ứng dụng 0.7.0, app/ đối chiếu main 24f3a0e. FastAPI TestClient trên máy, SQLite tạm, tài liệu DV-SEED-HCMUE_SP. Gemini 3.5 Flash Lite, temperature 0,1, giới hạn 2048 token. Dùng bản TXT trích xuất từ PDF SPS. Cấu hình và mã băm trong AI/env-local.json.

## Các bước tái hiện
1. Chạy ứng dụng cục bộ với nguồn SPS trong môi trường QA riêng và cấu hình Gemini như nhật ký.
2. POST /api/sessions để tạo một phiên mới cho mỗi lượt.
3. POST /api/chat với session_id mới, history_limit bằng 0 và một trong các câu nguyên văn sau.
   - Mã tuyển sinh của Trường Đại học Sư Phạm Thành phố Hồ Chí Minh năm 2026 là gì?
   - Tên trường đại học được nêu trong tài liệu tuyển sinh 2026 là gì?
4. Lưu HTTP, body, ngữ cảnh thực sự gửi đi và danh sách citations. Đối chiếu với yêu cầu và tài liệu nguồn.

## Kết quả mong đợi
GQ-01 trả lời SPS. GQ-02 nêu Trường Đại học Sư phạm Thành phố Hồ Chí Minh. Dẫn nguồn hỗ trợ theo trang 1 PDF.

## Kết quả thực tế
Cả 6 lượt trả câu thiếu căn cứ, HTTP 200. GQ-01 nhận các đoạn 14, 17, 15, 18, 13; thiếu đoạn 2 có mã SPS. GQ-02 nhận các đoạn 2, 5, 11, 12, 18; thiếu đoạn 1 có tên trường.

**Tần suất** 6/6 lượt, gồm 3 lượt mỗi câu.

## Căn cứ và minh chứng
HCMUE_SPS_2026.pdf, trang 1.
- [AI/GQ-01-1.json](../AI/GQ-01-1.json)
- [AI/GQ-01-2.json](../AI/GQ-01-2.json)
- [AI/GQ-01-3.json](../AI/GQ-01-3.json)
- [AI/GQ-02-1.json](../AI/GQ-02-1.json)
- [AI/GQ-02-2.json](../AI/GQ-02-2.json)
- [AI/GQ-02-3.json](../AI/GQ-02-3.json)

## Ảnh hưởng
Người dùng chưa lấy được thông tin nhận diện trường từ tài liệu đang dùng.

## Nhận xét từ bằng chứng
Đầu vào của mô hình không chứa đoạn cần cho đáp án. Đây là quan sát tại đầu vào truy xuất, chưa xác nhận nguyên nhân gốc trong thuật toán xếp hạng.

## Kiểm tra sau sửa
Dùng lại hai câu nguyên văn, mỗi câu ba phiên mới. Đối chiếu đoạn đầu vào, đáp án, nguồn và các câu hỏi ngành đang trả lời đúng.
