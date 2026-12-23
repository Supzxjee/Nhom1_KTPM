# Tổng hợp lỗi chatbot – issue #26

Người thực hiện: Châu Kiến Lâm · Ngày tổng hợp: 20/12/2026 · Nhánh: `Tong-hop-loi` (gộp `Lam-Chau` @ `380e49c` và `main` @ `81a8a0d`; mã ứng dụng giống hệt `main`).

Nguồn đã rà: GitHub Issues #1–#37, nhánh `main`, `Lam-Chau`, `feat/chat-ui-testing-baochau`, `feat/ai-exploratory-testing-baochau`, `feat/ai-testing-gq12-gq22-baochau`, `feat/golden-questions-baochau`, lịch sử CI GitHub Actions (46 lần chạy). Bảng chi tiết đầy đủ cột nằm ở sheet **BaoCaoLoi** của `docs/HoSoKiemThu_Nhom01.xlsx`.

> Cập nhật 23/12/2026: TH-01 (#28) và TH-08 (#38) đã sửa ở commit 08947e6, đạt kiểm thử xác nhận và hồi quy ([docs/duc-anh/hoi-quy-28-38](../duc-anh/hoi-quy-28-38/)). #38 chưa chạy lại với Gemini thật. Nội dung bên dưới giữ nguyên tại thời điểm tổng hợp.

## 1. Kết luận

- **8 lỗi thật của chatbot**, cả 8 đang mở.
- **Đạt mốc 7 lỗi** của nhóm 4 người: cả 8 lỗi đã có issue GitHub (#28, #29, #31, #32, #33, #34, #37, #38). TH-08 (BUG-03) được đăng thành #38 ngày 22/12/2026.
- Mức độ (thang của issue template): 0 Critical, 3 Major, 5 Medium, 0 Minor.
- Việc sửa lỗi thuộc bên phát triển. Đến 21/12/2026 chưa lỗi nào có commit sửa, nên hồ sơ **không ghi kết quả sau sửa** và chưa đóng issue nào. Retest ngày 20/12 xác nhận các lỗi chạy lại được không cần AI thật đều **vẫn tái hiện** – xem [RETEST.md](RETEST.md).

## 2. Danh sách lỗi sau khi loại trùng

| Mã | Issue | Tóm tắt | Yêu cầu | Severity / Priority | Tần suất | Trạng thái | Người phát hiện | Mã gốc / trùng |
|---|---|---|---|---|---|---|---|---|
| TH-01 | [#28](https://github.com/Supzxjee/Nhom1_KTPM/issues/28) | Lưu ngành đồng thời vượt giới hạn 5 ngành | FR-03.01, FR-03.02 | Major / High (P1) | 9/20 phiên (14/12); 15/20 và 16/20 phiên (retest 20/12) | Open | Châu Kiến Lâm | BUG-01 (Kiến Lâm); BUG-07 trong Excel tổng hợp #20 |
| TH-02 | [#29](https://github.com/Supzxjee/Nhom1_KTPM/issues/29) | Khởi động server tự kích hoạt tài liệu seed, bỏ qua Nháp → Đã kiểm tra | FR-05.07, FR-01.07 | Major / Medium (P2) | 100 % (xác định) | Open | Châu Kiến Lâm | BUG-02 (Kiến Lâm); BUG-08 trong Excel tổng hợp #20 |
| TH-03 | [#31](https://github.com/Supzxjee/Nhom1_KTPM/issues/31) | Không trả lời được mã tuyển sinh SPS và tên trường dù có trong tài liệu | FR-01.02 | Major / High | 6/6 lượt | Open | Lê Đức Anh | DA-AI-01 (Đức Anh) |
| TH-04 | [#32](https://github.com/Supzxjee/Nhom1_KTPM/issues/32) | Không xác định được tổng 48 mục TT trong danh mục tuyển sinh | FR-01.02 | Medium / Medium | 3/3 lượt | Open | Lê Đức Anh | DA-AI-02 (Đức Anh) |
| TH-05 | [#33](https://github.com/Supzxjee/Nhom1_KTPM/issues/33) | Câu trả lời dẫn Đoạn 20 nằm ngoài ngữ cảnh và danh sách nguồn | FR-01.03 | Medium / High | 1/3 lượt | Open | Lê Đức Anh | DA-AI-03 (Đức Anh) |
| TH-06 | [#34](https://github.com/Supzxjee/Nhom1_KTPM/issues/34) | Không hỏi làm rõ ngành khi câu hỏi mơ hồ ("Ngành tiếng Anh tuyển bao nhiêu?") | FR-01.04 | Medium / Medium | 1/1 lượt quan sát | Open | Lê Đức Anh | DA-AI-04 (Đức Anh); gộp EXP-ISSUE-01 (Bảo Châu, mock) |
| TH-07 | [#37](https://github.com/Supzxjee/Nhom1_KTPM/issues/37) | GQ-24 thiếu ngành Sư phạm công nghệ 7140246 trong danh sách chỉ tiêu 50 | FR-01.02 | Medium / Medium | 3/3 lượt | Open | Lê Đức Anh | DA-AI-05 (Đức Anh) |
| TH-08 | [#38](https://github.com/Supzxjee/Nhom1_KTPM/issues/38) | Câu "chưa tìm thấy" có ký tự xuống dòng vẫn gắn 5 nguồn không hỗ trợ | FR-01.03, FR-01.05 | Medium / Medium (P2) | 1/60 lượt Gemini thật; 1/1 khi mô hình trả xuống dòng (retest có thay mô hình) | Open | Châu Kiến Lâm | BUG-03 (Kiến Lâm); gộp một phần EXP-ISSUE-05 (Bảo Châu, mock) |

Bước tái hiện, môi trường, Expected/Actual, minh chứng và kết quả retest của từng lỗi: sheet BaoCaoLoi (cột P–U).

Nhóm theo nguyên nhân (để người sửa xử lý một lần, retest nhiều issue):

- **Truy xuất chỉ lấy 5 đoạn theo trùng từ khóa** (`app/retrieval.py`, `top_k=5`): TH-03 (#31), TH-04 (#32), TH-07 (#37). Ba issue có hiện tượng và yêu cầu khác nhau nên giữ riêng, nhưng sau khi sửa phải retest cả ba.
- **Kiểm tra dẫn nguồn**: TH-05 (#33, mô hình nhắc đoạn ngoài ngữ cảnh) và TH-08 (BUG-03, server gắn nguồn cho câu fallback). Khác cơ chế nên không gộp.
- **Ràng buộc nghiệp vụ / vòng đời dữ liệu**: TH-01 (#28), TH-02 (#29).

## 3. Mục đã loại hoặc gộp (không tính vào số lỗi)

| Mục | Nguồn | Quyết định | Lý do |
|---|---|---|---|
| BUG-07, BUG-08 | Excel tổng hợp #20 (Đức Anh) | Trùng TH-01, TH-02 | Đổi mã của BUG-01, BUG-02; cùng issue #28, #29 |
| EXP-ISSUE-01 | Bảo Châu, phiên thăm dò 1 (mock) | Gộp vào TH-06 (#34) | Cùng yêu cầu FR-01.04 (hỏi làm rõ khi câu hỏi mơ hồ). Câu A3, A4 thêm vào bước retest của #34 |
| EXP-ISSUE-05 | Bảo Châu (mock) | Gộp vào TH-08 và TH-05 | Cùng nhóm "nguồn không hỗ trợ câu trả lời"; bản mock luôn gắn nguồn theo thiết kế |
| EXP-ISSUE-02 (điểm chuẩn, học phí) | Bảo Châu (mock) | Không phải lỗi | Với AI thật, GQ-29 (điểm chuẩn) đạt 3/3 phản hồi, GQ-34…38 đạt 15/15 lượt vòng 2: chatbot trả "chưa tìm thấy". Hiện tượng chỉ có ở `LLM_MODE=mock`, chế độ này trả trích đoạn theo thiết kế |
| EXP-ISSUE-03 (hỏi sai năm) | Bảo Châu (mock) | Không phải lỗi | GQ-33 (điểm chuẩn năm 2025) đạt 3/3 phản hồi với AI thật |
| EXP-ISSUE-04 (ngoài phạm vi) | Bảo Châu (mock) | Không phải lỗi | GQ-34…38 đạt 15/15 lượt AI thật; đề xuất chạy thêm đúng câu D1, E1, E3 khi có điều kiện |
| EXP-ISSUE-06 / EXP-FIND-08 | Bảo Châu | Không phải lỗi | 401 khi thiếu token quản trị là hành vi đúng (FR-05.01) |
| 6 lượt HTTP 503 `LLM_UNAVAILABLE` | GQ-42 vòng 1 (Lâm); GQ-12-R02, GQ-14-R02, GQ-21-R01, GQ-21-R02 (Bảo Châu); GQ-29-2 (Đức Anh) | Không lập bug, ghi rủi ro DA02 | Lỗi tạm thời phía Gemini; ứng dụng trả 503 đúng FR-01.07, không lưu nửa cặp hội thoại. Cả 6 câu chạy lại đều thành công |
| Lỗi dọn DB tạm trong script #17 | Đức Anh | Không phải lỗi ứng dụng | Lỗi công cụ chạy test, đã sửa trong script |
| Issue #6 | GitHub | Loại | Template bug rỗng (`BUG-XXX`), không có nội dung |
| Issue #7, #8, #9 | GitHub | Loại | Lỗi Swag Labs (bài B05), không phải chatbot |
| Issue #1–#5, #11–#26 | GitHub | Loại | Issue giao việc |
| TC-UI-001…012 | Bảo Châu | 0 lỗi | 12/12 Pass |
| TC-SESSION-001…013 | Đức Anh (#17) | 0 lỗi | 13/13 Pass |
| Lỗi truy xuất câu hỏi tự nhiên ở `bb29896` | Lịch sử CI (15/11) | Không tính | Lỗi của giai đoạn phát triển, trước đợt kiểm thử; bên phát triển đã sửa ở commit kế tiếp `6e4b861`. Không do nhóm kiểm thử phát hiện nên không đưa vào danh sách và không ghi kết quả sau sửa |

## 4. Đối chiếu mốc 7 lỗi của nhóm 4 người

| Thành viên | Lỗi thật được ghi nhận | Ghi chú |
|---|---|---|
| Châu Kiến Lâm | TH-01 (#28), TH-02 (#29), TH-08 (#38, BUG-03) | |
| Lê Đức Anh | TH-03 (#31), TH-04 (#32), TH-05 (#33), TH-06 (#34), TH-07 (#37) | Nhận thêm phần GQ-23…33 của Hoàng Thảo |
| Võ Trần Bảo Châu | 0 lỗi xác nhận | 5 đề xuất từ phiên thăm dò chỉ chạy mock: 2 gộp vào lỗi khác, 3 không tái hiện với AI thật. UI 12/12 Pass |
| Lê Việt Hoàng Thảo | 0 | Phần việc AI GQ-23…33 đã chuyển cho Đức Anh (README issue-21) |
| **Tổng** | **8 lỗi thật (≥ 7)** | Cả 8 đã có issue |

Mốc đạt nhưng phân bố lệch: cả 8 lỗi do hai thành viên phát hiện. Phạm vi đã kiểm thử mà không phát hiện lỗi: giao diện chat (12 ca), phiên/lịch sử/đăng nhập (13 ca), hộp trắng `validate_query` (103 unit test, 100 % nhánh), 19 kịch bản tự động API/UI (1 XFAIL đã biết là TH-01).

## 5. Theo dõi vòng đời

Quy trình: **New → Open → Fixed** (commit `fixes #n`) **→ Retest → Closed**, hoặc **Reopened** nếu retest không đạt.

| Mã | Issue | Trạng thái 20/12 | Sự kiện |
|---|---|---|---|
| TH-01 | #28 | Open | 14/12 tạo; 20/12 retest xác nhận vẫn lỗi (15/20 phiên) |
| TH-02 | #29 | Open | 14/12 tạo; 20/12 retest vẫn lỗi |
| TH-03 | #31 | Open | 18/12 tạo; 20/12 retest tầng truy xuất vẫn lỗi |
| TH-04 | #32 | Open | 18/12 tạo; 20/12 retest tầng truy xuất vẫn lỗi |
| TH-05 | #33 | Open | 18/12 tạo; chưa retest (cần AI thật) |
| TH-06 | #34 | Open | 18/12 tạo; chưa retest (cần AI thật) |
| TH-07 | #37 | Open | 18/12 tạo; 20/12 retest tầng truy xuất vẫn lỗi |
| TH-08 | #38 | Open | 15/12 phát hiện; 20/12 tái hiện xác định; 22/12 tạo issue #38 (Medium / Medium P2) |

Chưa có lỗi nào chuyển sang Fixed, Closed hay Reopened. Khi bên phát triển đẩy commit `fixes #n`, người kiểm thử chạy lại ca tương ứng trong `retest/retest_local.py` và bộ hồi quy rồi mới ghi kết quả sau sửa.
