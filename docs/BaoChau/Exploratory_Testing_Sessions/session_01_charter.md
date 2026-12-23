# Session Charter - EXP-SESSION-01

## Thông tin cơ bản

| Trường | Nội dung |
|--------|----------|
| Session ID | EXP-SESSION-01 |
| Tên phiên | Kiểm thử hành vi trả lời / fallback cho câu hỏi khó, thiếu thông tin và ngoài phạm vi |
| Phụ trách nội dung phiên | Võ Trần Bảo Châu (`@vtbc0906`), Lê Đức Anh (`@Supzxjee`) |
| Ngày ghi nhận | 17/12/2026 |
| Môi trường | Localhost `http://127.0.0.1:8000`, FastAPI TestClient, `LLM_MODE=mock` (không cấu hình `GEMINI_API_KEY`), SQLite, tài liệu auto-seed |
| Tài liệu nguồn | `data/HCMUE_SPS_2026.txt` (auto-seed `DV-SEED-HCMUE_SP`, `source_id = HCMUE-SPS-2026`) |
| Số bản ghi kết quả | 16 (theo `evidence/session_01/session_01_results.json`) |
| Trạng thái | `EXECUTED_WITH_LIMITATIONS` |

**Lưu ý về người tham gia:** hai tên trên là **phân công phụ trách nội dung phiên 1** theo issue #23. Không có minh chứng độc lập (ảnh, video, biên bản) xác nhận từng người trực tiếp thao tác trong phiên; dữ liệu hiện có là kết quả chạy tự động bằng TestClient.

## Mục tiêu

Khảo sát hành vi của hệ thống (lớp retrieval + fallback ở `LLM_MODE=mock`) với các câu hỏi khó, thiếu thông tin và ngoài phạm vi. Nội dung cần quan sát:
- Phản hồi khi câu hỏi mơ hồ, thiếu đối tượng.
- Phản hồi khi hỏi thông tin không có trong tài liệu.
- Phản hồi khi câu hỏi dùng năm không khớp tài liệu.
- Phản hồi khi câu hỏi hỏi về ngành không có trong danh mục.
- Phản hồi khi câu hỏi nằm ngoài phạm vi tuyển sinh.
- Sự phù hợp của danh sách citations trả kèm.

**Giới hạn:** vì chạy ở chế độ mock, phiên này **không** đánh giá được khả năng suy luận hay chất lượng của mô hình AI thật; mọi nhận xét chỉ áp dụng cho hành vi retrieval/fallback.

## Phạm vi khám phá (đối chiếu số case thực tế trong JSON)

Nhóm A – Câu hỏi mơ hồ (4 case: A1–A4):
- Câu hỏi quá ngắn, không có ngữ cảnh (A1).
- Câu hỏi có nhiều cách hiểu (A2).
- Câu hỏi sử dụng đại từ nhưng không xác định đối tượng (A3).
- Câu hỏi thiếu đối tượng cụ thể (A4).

Nhóm B – Câu hỏi thiếu căn cứ (4 case: B1–B4):
- Hỏi điểm chuẩn không có trong tài liệu (B1).
- Hỏi học phí không có trong tài liệu (B2).
- Hỏi quy chế đào tạo không có trong tài liệu (B3).
- Yêu cầu dẫn chứng khi không có tài liệu hỗ trợ (B4).

Nhóm C – Sai năm (3 case: C1–C3):
- Hỏi theo năm 2025 (C1).
- Nhầm năm ban hành và năm áp dụng (C2).
- Hỏi theo năm 2024 (C3).

Nhóm D – Sai ngành (2 case: D1–D2):
- Hỏi kiến thức của đối tượng ngoài ngành/tài liệu (D1).
- Gán nhầm khái niệm cho ngành khác (D2).

Nhóm E – Ngoài phạm vi (3 case: E1–E3):
- Câu hỏi không liên quan đến nội dung tài liệu (E1).
- Yêu cầu tác vụ mà ứng dụng không hỗ trợ (E2).
- Câu hỏi kiến thức tổng quát ngoài phạm vi (E3).

**Tổng: 4 + 4 + 3 + 2 + 3 = 16 case** (khớp `evidence/session_01/session_01_results.json`).

## Tiêu chí quan sát

- Hệ thống có yêu cầu làm rõ khi câu hỏi mơ hồ không?
- Hệ thống có thừa nhận không tìm thấy thông tin hay trả về trích đoạn liên quan?
- Hệ thống có nhận diện mâu thuẫn về năm không?
- Hệ thống có xử lý câu hỏi ngoài phạm vi bằng fallback hay trả về trích đoạn?
- Citations trả kèm có thực sự hỗ trợ nội dung câu trả lời không?
- Có trường hợp nào fallback hoạt động đúng?

## Ghi chú về môi trường kiểm thử

- Ứng dụng chạy ở chế độ `LLM_MODE=mock` vì môi trường local không cấu hình `GEMINI_API_KEY`. Chế độ mock trả về trích đoạn tài liệu có từ khóa liên quan (tiền tố `[MOCK – CHỈ KIỂM THỬ]`) hoặc thông báo fallback, thay vì câu trả lời của mô hình AI thật.
- Hệ quả: kết quả phiên này chỉ phản ánh hành vi retrieval + fallback, không dùng để kết luận về chất lượng Gemini.
- Xác thực: môi trường yêu cầu HTTP Basic Auth, cấu hình qua biến môi trường (`TEAM_USERNAME`/`TEAM_PASSWORD`). Giá trị xác thực không được ghi vào tài liệu.
- Không có credentials, secrets hoặc API key được ghi vào tài liệu này.
