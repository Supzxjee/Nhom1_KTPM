# Lượt GQ-29-2 gặp lỗi dịch vụ và lượt phục hồi

- GQ-29-2: nhà cung cấp trả HTTP 503, ứng dụng trả HTTP 503 với code LLM_UNAVAILABLE.
- Lịch sử sau lỗi rỗng, không có nửa cặp hội thoại được lưu.
- Giữ nguyên [log lỗi gốc](AI/GQ-29-2.json). Lượt này được tính là Fail dịch vụ trong 33 lượt chính.
- Chạy bổ sung [GQ-29-R1](AI/GQ-29-R1.json), phiên mới và history_limit=0, cùng commit, prompt, cấu hình và hash nguồn. Kết quả ứng dụng/provider đều 200, nêu thiếu căn cứ đúng yêu cầu.
- Retry dùng DB QA mới nên document_version_id khác. [Cấu hình retry](AI/environment-R1.json) ghi phiên bản active của riêng lượt đó, cùng hash nội dung nguồn với đợt chính.
- Phản hồi lỗi của ứng dụng khớp FR-01.07 và việc không lưu hội thoại lỗi khớp FR-01.08. Không lập bug ứng dụng cho lỗi nhà cung cấp này.
