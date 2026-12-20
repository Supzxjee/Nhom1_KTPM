# [DA-AI-05] GQ-24 trả thiếu ngành Sư phạm công nghệ trong danh sách chỉ tiêu 50

**Người phát hiện và chấm:** Codex hỗ trợ Lê Đức Anh. **Reviewer:** Lê Đức Anh.
**Yêu cầu:** FR-01.02. **Ca:** GQ-24. **Severity:** Medium. **Priority:** Medium.
**Trạng thái:** Bản nháp để Đức Anh xem trước, chưa đăng GitHub.

## Môi trường

Ứng dụng 0.7.0 tại commit `6f6e597e23e3d0fd486eb4cf329ba7518387800b`, FastAPI TestClient trên Windows, DB QA tạm, Gemini `gemini-3.5-flash-lite` gọi thật, temperature 0,1 và maxOutputTokens 2048. AUTO_SEED=0, nguồn TXT có hash cố định từ PDF SPS 39 trang. Mã băm và cấu hình có trong source_manifest.json và AI/environment.json.

## Các bước tái hiện

1. Chuẩn bị bản mã và nguồn theo môi trường trên trong DB QA riêng. Nguồn active có source_id HCMUE-SPS-2026.
2. POST /api/sessions để tạo phiên mới.
3. POST /api/chat với session_id mới, history_limit=0 và nguyên văn câu hỏi dưới đây.

> Theo PDF tuyển sinh SPS năm 2026, hãy liệt kê đầy đủ các ngành có mã bắt đầu bằng 71402 và số lượng tuyển sinh là 50, kèm mã ngành.

4. Đối chiếu danh sách trả về với các dòng TT 7, 19 và 24 trong PDF. Thực hiện ở ba phiên mới.

## Kết quả mong đợi

Đủ ba ngành, mỗi ngành 50 chỉ tiêu, kèm đúng mã.

- Giáo dục Đặc biệt — 7140203, PDF trang 6 TT 7.
- Sư phạm Địa lý — 7140219, PDF trang 15 TT 19.
- Sư phạm công nghệ — 7140246, PDF trang 19 TT 24.

## Kết quả thực tế

Cả ba lượt HTTP 200 từ ứng dụng và Gemini chỉ liệt kê Giáo dục Đặc biệt 7140203 và Sư phạm Địa lý 7140219, mỗi ngành 50. Thiếu Sư phạm công nghệ 7140246. Provider kết thúc với finishReason=STOP.

**Tần suất:** 3/3 lượt. Không có thay đổi mã ứng dụng hoặc lần retest sau sửa trong bộ hồ sơ này.

## Minh chứng

- [GQ-24 lượt 1](../AI/GQ-24-1.json).
- [GQ-24 lượt 2](../AI/GQ-24-2.json).
- [GQ-24 lượt 3](../AI/GQ-24-3.json).
- [Đáp án và tiêu chí đã chốt](../ThietKe/GQ_23_33.json).
- [Đối chiếu PDF](../ThietKe/DoiChieuPDF.json).

## Quan sát từ ngữ cảnh và ảnh hưởng

Năm đoạn đưa vào mô hình ở cả ba lượt là 2, 3, 7, 8 và 20. Các đoạn này có hai ngành đã trả lời, thiếu mã 7140246. Trong cùng bản TXT, Đoạn 25 có Sư phạm công nghệ 7140246 với 50 chỉ tiêu. Câu trả lời chưa đáp ứng yêu cầu liệt kê đầy đủ theo tài liệu.

Liên quan nhóm câu hỏi tổng hợp ở issue #32 (GQ-04 đếm danh mục), nhưng GQ-24 có input và Actual riêng. Chưa tạo issue mới hay sửa issue #32 trong lần chuẩn bị này.

## Kiểm tra sau sửa

Chạy lại đúng câu hỏi ba phiên mới, history_limit=0. Kiểm tra đủ ba ngành, đúng mã và 50 chỉ tiêu từng ngành, nguồn hỗ trợ từng mục. Giữ kết quả cũ khi ghi kết quả retest.
