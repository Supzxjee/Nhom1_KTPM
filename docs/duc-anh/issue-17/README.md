# Kiểm thử phiên, lịch sử và đăng nhập — issue #17

Lê Đức Anh nhận làm bổ sung phần Hoàng Thảo. Codex thiết kế và chạy kiểm thử API tự động. Reviewer là Lê Đức Anh. Đức Anh đã duyệt đăng bộ hồ sơ này lên GitHub.

## Kết quả

- 13 mã ca TC-SESSION-001…013, 13 Pass, 0 Fail.
- 319 kiểm tra, 209 request ASGI gồm chuẩn bị và thực thi.
- 37 lần gọi hàm answer ở chế độ mock, 0 lượt gọi nhà cung cấp AI.
- 0 ca được ghi nhận là người dùng chạy tay. Đã bổ sung kiểm tra UI xác nhận trước khi xóa cho TC-SESSION-008, 8/8 kiểm tra đạt.

## Môi trường

- Mã nguồn main tại `24139cd6a7cbaa47751ee00077fa74c6db61250d`, API 0.7.0.
- SRS 1.2 bản làm việc tại cùng commit, bản sao `SRS_ThamChieu.md`.
- Python 3.15.2, FastAPI 0.162.7, HTTPX 0.28.1, Starlette 1.10.0.
- TestClient ASGI trên Windows, DB SQLite tạm riêng cho mỗi ca, AUTO_SEED=0, LLM_MODE=mock.
- Nguồn tuyển sinh tổng hợp `qa_source.txt`, chỉ phục vụ kiểm thử luồng phiên. Bật tài khoản nhóm thử với dữ liệu xác thực giả. Không dùng tài khoản website, không gửi request tới website.
- Thời gian 2026-12-18T10:58:11.706346+07:00 đến 2026-12-18T10:58:14.787830+07:00.

## Đọc hồ sơ

- `HoSo_SESSION_17.xlsx` có TongKet, TestCase, RTM và XacNhanXoa. `TestCase.csv` là cùng 13 dòng để nhập vào hồ sơ nhóm.
- `design_before_run.json` lưu thiết kế và Expected trước khi chạy.
- `evidence/TC-SESSION-xxx.json` lưu request/response, trạng thái, các phép kiểm tra và lịch sử quan sát tại hàm answer.
- `source_manifest.json` cố định hash mã nguồn. `source/` là bản mã lấy từ commit trên, có đủ ứng dụng và danh mục cho chạy lại.
- Thông tin Authorization và token quản trị không được ghi vào log request. Script chỉ chứa thông tin xác thực QA tổng hợp.

## Chạy lại

Từ thư mục bộ hồ sơ, dùng môi trường Python đã cài `source/requirements.txt`.

```text
python run_session17.py --source source --out ket_qua_chay_lai
```

Giữ thư mục đầu ra mới cho mỗi lần chạy. Không ghi đè nhật ký đã bàn giao. Các ca thử tạo và xóa dữ liệu trong DB tạm, không dùng DB ứng dụng đang triển khai.

## Phạm vi hoàn tất

13 ca có thiết kế và kết quả API. Các mức history_limit kiểm tra 0, 1, 3, mặc định 5, 10 và trường hợp ít tin hơn giới hạn. Lịch sử được quan sát ngay tại ranh giới gọi answer, không suy ra từ nội dung chatbot. Không có bug ứng dụng được phát hiện trong đợt này.

FR-04.03 có thêm yêu cầu UI hỏi xác nhận trước xóa. Đợt này xác nhận API xóa đúng dữ liệu. UI xác nhận đã được Codex thao tác trên trình duyệt và đối chiếu DB. 13 lượt người dùng chạy tay chưa có kết quả. Không dùng kết quả này để ghi đã hoàn tất số ca thủ công của học phần.

## Nhật ký công cụ chạy

Lần thử đầu gặp lỗi dọn DB tạm do kết nối SQLite kiểm tra của script chưa được đóng. Đã đóng kết nối đúng cách trong script và chạy lại cả 13 ca thành công. Lỗi này thuộc công cụ chạy, không lập bug cho ứng dụng. Nhật ký lần thử đầu được giữ trong thư mục làm việc `harness_attempt1` của tác vụ.

## Bổ sung kiểm tra giao diện xóa lịch sử

TC-SESSION-008 được kiểm tra thêm trên giao diện bản mã cố định. Tạo hai phiên QA, gửi hội thoại bằng UI và lưu một ngành vào A. Thử Cancel rồi OK, xem ngành đã lưu, chat tiếp và chuyển phiên/tải lại. Tất cả 8 kiểm tra đạt. Đây là bổ sung cho cùng mã ca 008, không cộng thành 14 ca.

Minh chứng `UI/result.json`, các ảnh JPG, snapshot DB trước/sau và nhật ký request. Cancel không phát sinh DELETE. OK phát sinh đúng một DELETE trả 204. Dữ liệu B và ngành của A giữ nguyên. Mã A tiếp tục dùng được sau xóa. `UI/environment.json` ghi cấu hình fixture loopback, mô hình mock, đăng nhập tắt. Không kiểm tra website đang triển khai trong lượt này.

Phần thiết kế, thực thi API và kiểm tra UI xác nhận xóa của issue #17 đã có minh chứng để reviewer xem. Các lượt do Codex hỗ trợ được ghi đúng người thực thi. Bộ hồ sơ đã được duyệt đăng GitHub. Trạng thái issue được theo dõi riêng. Nếu yêu cầu nộp đủ 13 lượt do sinh viên tự chạy tay, cần bổ sung nhật ký đó riêng.


## Xuất bản

Các tệp kết quả, Excel và bản xem trước giữ nguyên bản đã duyệt. Trạng thái “chưa đăng/chờ review” trong các bản chụp đó là trạng thái tại thời điểm lập hồ sơ. README này ghi trạng thái xuất bản. SHA256.txt đối chiếu các tệp trong thư mục đăng GitHub.
