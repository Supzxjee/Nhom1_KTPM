# Session Charter - EXP-SESSION-02

## Thông tin cơ bản

| Trường | Nội dung |
|--------|----------|
| Session ID | EXP-SESSION-02 |
| Tên phiên | Kiểm thử quản lý phiên, lịch sử, lưu ngành và phục hồi lỗi |
| Phụ trách nội dung phiên | Châu Kiến Lâm, Lê Việt Hoàng Thảo |
| Ngày ghi nhận | 17/12/2026 |
| Môi trường | Localhost `http://127.0.0.1:8000`, FastAPI TestClient, `LLM_MODE=mock`, `data/HCMUE_SPS_2026.txt` auto-seeded |
| Tài liệu nguồn | `data/HCMUE_SPS_2026.txt` (auto-seed `DV-SEED-HCMUE_SP`, `source_id = HCMUE-SPS-2026`) |
| Số bản ghi kết quả | 10 (theo `evidence/session_02/session_02_results.json`) |
| Trạng thái | `PARTIALLY_EXECUTED` |

**Lưu ý về người tham gia:** hai tên trên là **phân công phụ trách nội dung phiên 2** theo issue #23. Không có minh chứng độc lập (ảnh, video, biên bản) xác nhận từng người trực tiếp thao tác trong phiên; dữ liệu hiện có là kết quả chạy tự động bằng TestClient. Không có GitHub username của hai thành viên trong repo.

**Lưu ý về phạm vi thực thi:** nhóm C (thay tài liệu) chỉ thực hiện được bước C1 và nhận HTTP 401 do không có token quản trị; C2–C4 (xác minh, kích hoạt, hỏi về tài liệu mới) **không được thực hiện**.

## Mục tiêu

Khảo sát tính ổn định và nhất quán của chức năng quản lý phiên hội thoại, lưu ngành, thay đổi tài liệu và khả năng phục hồi khi gặp lỗi.

## Phạm vi khám phá (đối chiếu số bản ghi thực tế trong JSON)

Nhóm A – Quản lý phiên và lịch sử (4 bước: A1–A4):
- Tạo phiên hội thoại mới (A1).
- Gửi câu hỏi trong phiên 2a (A2).
- Chuyển sang phiên 2b và gửi câu hỏi khác (A3).
- Quay lại phiên 2a, kiểm tra nội dung lịch sử (A4).

Nhóm B – Lưu ngành (3 bước: B1–B3):
- Tra cứu thông tin ngành (B1).
- Lưu ngành vào danh sách quan tâm (B2).
- Kiểm tra danh sách ngành đã lưu (B3).

Nhóm C – Thay tài liệu (dự kiến 4 bước: C1–C4; **chỉ C1 được thực hiện**):
- Quản trị viên tải tài liệu mới (C1) – trả về HTTP 401 do thiếu token quản trị.
- Xác minh tài liệu mới (C2) – không thực hiện.
- Kích hoạt tài liệu mới (C3) – không thực hiện.
- Hỏi về tài liệu mới trong phiên cũ (C4) – không thực hiện.

Nhóm D – Phục hồi lỗi (3 bước: D1–D3):
- Truy cập phiên không tồn tại (D1).
- Gửi câu hỏi rỗng (D2).
- Gửi `history_limit` ngoài 0–10 (D3).

**Tổng: 4 + 3 + 1 (trong số 4 dự kiến) + 3 = 10 bản ghi** (khớp `evidence/session_02/session_02_results.json`).

## Tiêu chí quan sát

- Lịch sử phiên có được lưu đúng không?
- Nội dung giữa các phiên có bị trộn lẫn không?
- Phiên cũ có bị mất không?
- Ngành có được lưu chính xác không?
- Tài liệu mới có được áp dụng không? (chưa kiểm chứng được do C1 thất bại)
- Ứng dụng có trả mã lỗi rõ ràng không?
- Người dùng có thể thử lại không?
- Có bị mất dữ liệu không?

## Ghi chú về môi trường kiểm thử

- Ứng dụng chạy ở chế độ `LLM_MODE=mock` vì môi trường local không cấu hình `GEMINI_API_KEY`. Mọi phản hồi trong phiên 2 đều ở chế độ mock (02 answer có tiền tố `[MOCK – CHỈ KIỂM THỬ]`).
- Xác thực người dùng: môi trường yêu cầu HTTP Basic Auth, cấu hình qua biến môi trường (`TEAM_USERNAME`/`TEAM_PASSWORD`). Giá trị xác thực **không** ghi vào tài liệu.
- Thao tác quản trị (tải/xác minh/kích hoạt tài liệu) yêu cầu token quản trị qua biến môi trường (`ADMIN_TOKEN`). Không ghi giá trị token vào tài liệu. Trong phiên này không cấu hình token nên bước C1 trả về 401.
- Không có credentials hoặc secrets nào được ghi vào tài liệu này.
