# Phân tích 5 Whys – TH-01 (#28): lưu ngành đồng thời vượt giới hạn 5 ngành

**Vì sao chọn lỗi này.** Trong 8 lỗi, TH-01 có mức ưu tiên cao nhất (issue #28: `severity:high`, `priority: P1`, Major theo template). Nó phá vỡ một quy tắc nghiệp vụ cứng của FR-03.01/03.02 và làm hỏng dữ liệu đã lưu, không chỉ hiển thị sai. Lỗi tái hiện được ổn định (15/20 phiên khi retest 20/12) và nguyên nhân kiểm chứng được trực tiếp trên mã, nên mỗi bước "tại sao" dưới đây đều có căn cứ. TH-03 (#31) cũng ở mức High nhưng nguyên nhân thuộc chất lượng truy xuất và mô hình, cần thêm lượt AI thật để kết luận.

**Hiện tượng.** Gửi đồng thời 12 yêu cầu `POST /api/sessions/{sid}/favorites` với 12 mã khác nhau vào cùng một phiên: phiên lưu được 6–12 ngành và giao diện hiện "Đã lưu (9/5)". Mong đợi: tối đa 5 ngành, các yêu cầu sau nhận 409 `FAVORITES_FULL`.

| # | Câu hỏi | Trả lời | Căn cứ |
|---|---|---|---|
| 1 | Tại sao một phiên lưu được hơn 5 ngành? | Nhiều yêu cầu cùng vượt qua bước kiểm tra "số mục < 5", và tất cả đều chèn bản ghi. | `retest/ket-qua/retest_results.json`: ở các phiên lỗi có từ 6 đến 12 yêu cầu nhận HTTP 200 |
| 2 | Tại sao nhiều yêu cầu cùng thấy số mục < 5? | `add_favorite` làm theo kiểu **kiểm tra rồi mới ghi** (check-then-act): `SELECT COUNT(*)` và `INSERT` là hai câu lệnh riêng, không khóa giữa chúng. Endpoint khai báo `def` đồng bộ nên FastAPI chạy các yêu cầu song song trong threadpool. Các luồng đọc cùng một giá trị đếm cũ trước khi luồng nào kịp ghi. | `app/main.py` dòng 234–249; `app/database.py` dòng 59–65 (`sqlite3.connect` mặc định, giao dịch hoãn, không `BEGIN IMMEDIATE`) |
| 3 | Tại sao cơ sở dữ liệu không chặn bản ghi thứ 6? | Giới hạn 5 chỉ được kiểm ở mã ứng dụng. Bảng `favorites` chỉ có `PRIMARY KEY (session_id, major_code)`, không có ràng buộc hay trigger về số lượng. Khóa chính chặn được lưu trùng, nên lưu trùng đồng thời không lọt, nhưng vượt giới hạn thì lọt. | `app/database.py` dòng 37–42 |
| 4 | Tại sao lỗi không bị phát hiện trước giai đoạn kiểm thử? | Mọi test có sẵn và test tự động API-10 đều gửi yêu cầu **tuần tự**. Chưa có ca nào gửi đồng thời cho đến ca khám phá TC-FR03-EX01 (14/12). CI vẫn xanh dù lỗi tồn tại. | `tests/test_api.py`, `test_API10_them_xoa_nganh_quan_tam`; 45/46 lần CI success |
| 5 | Tại sao không có yêu cầu hay ca kiểm thử nào về truy cập đồng thời? | Đặc tả nêu giới hạn 5 như một bất biến nhưng không nói bất biến phải đúng khi có yêu cầu đồng thời. SRS v1.2 ghi rõ "chưa cam kết… tải đồng thời", điểm làm rõ CL-08 chưa chốt. Kế hoạch kiểm thử thiết kế ca từ các FR (bảng quyết định FR-03) nên chỉ phủ hành vi tuần tự. | `docs/SRS_HCMUE_Chatbot_v1.2.md` dòng 135; báo cáo mục 2.5 (CL-08) |

**Nguyên nhân gốc.** Một bất biến nghiệp vụ trên dữ liệu dùng chung (tối đa 5 ngành mỗi phiên) được cài đặt bằng thao tác đọc rồi ghi không nguyên tử, không có ràng buộc ở tầng dữ liệu. Yêu cầu và kế hoạch kiểm thử cũng không xem truy cập đồng thời là phạm vi cần kiểm.

## Đề xuất cho người sửa (tester không sửa mã)

- **Khắc phục:** làm phép kiểm tra và ghi thành nguyên tử. Ví dụ mở giao dịch `BEGIN IMMEDIATE` trước khi đếm, hoặc dùng một câu `INSERT … SELECT … WHERE (SELECT COUNT(*) …) < 5` rồi kiểm tra `rowcount`, hoặc thêm trigger chặn bản ghi thứ 6. Commit cần ghi `fixes #28`.
- **Retest khi bên phát triển có bản sửa (chưa có):** chạy `retest/retest_local.py` (RT-28: 20 phiên × 12 yêu cầu song song, mong đợi 0/20 phiên vượt 5) và `pytest -k API12`. Sau đó bỏ `xfail` hoặc đặt `strict=True` cho API-12.
- **Hồi quy:** chạy lại bộ 173 ca ở [HOI_QUY.md](HOI_QUY.md); chú ý API-10, API-11 và TC-FR03-01…09 (luồng lưu tuần tự, ưu tiên báo trùng trước đầy theo FR-03.03).
- **Phòng ngừa:**
  - Bổ sung yêu cầu phi chức năng: mọi bất biến trên dữ liệu dùng chung phải đúng khi có yêu cầu đồng thời (chốt CL-08).
  - Đưa ca lưu đồng thời vào CI.
  - Thêm mục "kiểm tra rồi mới ghi trên dữ liệu dùng chung" vào checklist review mã.
