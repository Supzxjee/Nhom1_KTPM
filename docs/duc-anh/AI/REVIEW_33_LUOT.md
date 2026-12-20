# Review 33 lượt AI của Đức Anh

Ngày review 18/12/2026. Người review Codex. Bộ đề giữ GQ-01 đến GQ-11 theo bản main 24f3a0e. Đáp án và vị trí nguồn đã được đối chiếu với PDF trong lần review bộ 43 câu. Nhật ký lần chạy ngày 15/12 được giữ nguyên.

| Nội dung | Kết quả |
|---|---:|
| Số câu, mỗi câu 3 lượt | 11 |
| Số lượt có phản hồi từ Gemini và ứng dụng | 33 |
| Đúng dữ kiện chính | 24/33 (72,7%) |
| Đạt đủ bốn thuộc tính áp dụng | 23/33 (69,7%) |
| Không đạt nội dung | 9 |
| Đúng nội dung nhưng sai nguồn | 1 |

Một lượt đạt khi đúng nội dung, không bịa, hành vi phù hợp và nguồn đạt hoặc được ghi N/A đúng tình huống. N/A nguồn không làm lượt sai nội dung trở thành đạt. HTTP 200 xác nhận có phản hồi, chưa đủ để chấm nội dung.

- GQ-01, GQ-02, GQ-04 mỗi câu đều không đạt 3/3. Phản hồi thiếu căn cứ trong khi PDF có đáp án. Mã ERR_NO_CONTEXT được dùng để mô tả ngữ cảnh thiếu, không tính là lỗi HTTP hay lỗi nhà cung cấp.
- GQ-03 lượt 1 trả lời đúng trụ sở chính nhưng dẫn Đoạn 20 ngoài ngữ cảnh. Lượt 2 và 3 dẫn Đoạn 2, đạt.
- GQ-05,06,07,08,09,10,11 đạt cả ba lượt. GQ-07 lượt 3 ngắt dòng giữa mã nhưng tên ngành đúng với câu hỏi. GQ-09 có dẫn thừa Đoạn 2 về A00TO, đồng thời có Đoạn 4 và 8 ghi A00 trực tiếp.

Điểm phụ giữ theo cách chấm trước đây gồm 0 cho 9 lượt thiếu đáp án và 1 cho lượt sai nguồn, tổng 93/132. Chỉ tiêu chính là 23/33 lượt đạt bốn thuộc tính. Không cộng điểm phụ với bảng chấm của Lâm.

BS-05 là một phép thử câu mơ hồ riêng, không nằm trong 33 lượt. Hai lần thăm dò web ngày 15/12 không được tính vào tập cục bộ này. Không sửa output cũ để phản ánh kết quả mới.

Xem [bảng chấm 33 lượt](Cham_diem.json), [cấu hình và prompt](env-local.json) và các JSON GQ-xx-n.
