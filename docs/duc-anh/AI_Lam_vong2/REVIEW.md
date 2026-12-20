# Review 30 lượt của Kiến Lâm

Nguồn là nhánh Lam-Chau tại commit 380e49c, thư mục docs/ai-eval/2026-12-16_vong2_GQ-34_GQ-43. Các tệp gốc của Lâm được giữ nguyên.

Đã kiểm tra đủ 10 mã GQ-34…43, mỗi mã có 3 lượt, 30 session_id khác nhau và history_limit bằng 0. Câu hỏi và đáp án của 10 mã khớp bộ main. Mỗi response có HTTP 200 và mode=gemini. Không có phản hồi mock trong bộ.

Đối chiếu theo bốn thuộc tính áp dụng, 30/30 lượt đạt. Với GQ-39,40,42, các đoạn 29/13/29 hỗ trợ 220/140/220. Với 21 lượt còn lại, câu trả lời không khẳng định dữ kiện tuyển sinh và citations rỗng, nên thuộc tính nguồn được ghi N/A trong bảng review. Bảng chấm gốc của Lâm vẫn giữ giá trị 1 cho thuộc tính này.

Các ô “Gemini được gọi” trong CSV gốc là thông tin của người nộp. /health và mode=gemini không chứng minh mọi lượt đã gọi nhà cung cấp. Tên model cụ thể của website chưa được response công bố. Những giới hạn quan sát này được giữ khi tổng hợp.

Chỉ nhập vòng 2. Vòng 1 ở b077824 đã bị hoàn tác, không cộng vào 63 lượt hiện tại. Kết quả 100% chỉ áp dụng cho 30 lượt của tập này.

Xem [review từng lượt](Review_30_luot.json) và [nhật ký gốc](runs.jsonl).
