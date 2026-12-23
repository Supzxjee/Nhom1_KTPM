# Kết quả kiểm thử issue #17

**Kết quả API cục bộ: 13/13 Pass. **

| Mã ca | Nội dung | API |
|---|---|---|
| TC-SESSION-001 | Tạo phiên mới rỗng | Pass |
| TC-SESSION-002 | Tạo nhiều phiên không trùng mã | Pass |
| TC-SESSION-003 | Lưu đúng cặp hội thoại, thứ tự và nguồn | Pass |
| TC-SESSION-004 | Tách lịch sử và ngành quan tâm giữa hai phiên | Pass |
| TC-SESSION-005 | history_limit=0 không gửi tin cũ và không xóa lịch sử | Pass |
| TC-SESSION-006 | history_limit=1 và 3 tính theo tin nhắn | Pass |
| TC-SESSION-007 | Mặc định 5, giới hạn 10 và ít tin hơn giới hạn | Pass |
| TC-SESSION-008 | Xóa lịch sử giữ phiên, ngành và phiên khác | Pass |
| TC-SESSION-009 | Phiên không tồn tại | Pass |
| TC-SESSION-010 | Thiếu thông tin đăng nhập | Pass |
| TC-SESSION-011 | Đăng nhập sai hoặc header không hợp lệ | Pass |
| TC-SESSION-012 | Đăng nhập đúng bằng tài khoản nhóm | Pass |
| TC-SESSION-013 | Health công khai và không lộ bí mật | Pass |

13 ca do Đức Anh chạy API cục bộ với mô hình mock. Lượt trình duyệt ngày 23/12/2026: 13/13 Pass trên máy chủ QA cục bộ, Claude điều khiển Chrome, phụ trách Đức Anh. UI xác nhận xóa đã bổ sung 8/8 kiểm tra đạt trong TC-SESSION-008.

## TC-SESSION-001 — Tạo phiên mới rỗng

**Yêu cầu:** FR-04.01

**Tiền điều kiện:** Không có phiên chuẩn bị trước. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** POST không body. GET theo UUID trả về.

**Thực hiện:** POST /api/sessions, sau đó GET messages và favorites của mã vừa nhận.

**Mong đợi:** 201, session_id là UUID hợp lệ. Hai GET trả 200, messages=[] và items=[].

**Thực tế:** Tạo được UUID mới, HTTP 201. Lịch sử và ngành quan tâm đều rỗng, hai GET 200.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-001.json).

## TC-SESSION-002 — Tạo nhiều phiên không trùng mã

**Yêu cầu:** FR-04.01

**Tiền điều kiện:** DB riêng cho ca. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** 20 POST liên tiếp trên DB riêng.

**Thực hiện:** Tạo liên tiếp 20 phiên, kiểm tra UUID, mã duy nhất và dữ liệu rỗng của từng phiên.

**Mong đợi:** 20 lần trả 201, 20 UUID phân biệt, mọi lịch sử và danh sách quan tâm đều rỗng.

**Thực tế:** 20/20 lần tạo trả 201, 20 UUID hợp lệ và khác nhau. Cả 20 phiên có lịch sử và ngành rỗng.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-002.json).

## TC-SESSION-003 — Lưu đúng cặp hội thoại, thứ tự và nguồn

**Yêu cầu:** FR-04.02; FR-01.08

**Tiền điều kiện:** Có tài liệu QA active và mô hình mock. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** Q1=Sư phạm Toán học lượt A1. Q2=Sư phạm Toán học lượt A2. history_limit=0.

**Thực hiện:** Tạo phiên, gửi hai câu hỏi phân biệt, đọc lịch sử hai lần.

**Mong đợi:** Mỗi chat trả 200. Lịch sử gồm đúng 4 tin theo user→assistant→user→assistant, đúng nội dung, nguồn và document_version_id đã trả. Đọc lại giữ nguyên.

**Thực tế:** Hai chat 200. Bốn tin đúng vai trò và thứ tự, 4 message_id riêng. Nội dung, citations và phiên bản khớp response. Đọc lại không đổi.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-003.json).

## TC-SESSION-004 — Tách lịch sử và ngành quan tâm giữa hai phiên

**Yêu cầu:** FR-04.02; FR-03.01; FR-03.04

**Tiền điều kiện:** Hai phiên A và B độc lập. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** A1, B1, A2. A lưu 7140209, B lưu 7140202.

**Thực hiện:** Chat A1, B1, A2, lưu 7140209 tại A và 7140202 tại B, đọc từng phiên.

**Mong đợi:** A chỉ có 4 tin của A và ngành 7140209. B chỉ có 2 tin của B và ngành 7140202. Không trộn dữ liệu.

**Thực tế:** A có đúng A1/A2 và hai câu đáp, B có đúng B1 và câu đáp. Ngành A=7140209, B=7140202. Không trộn dữ liệu.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-004.json).

## TC-SESSION-005 — history_limit=0 không gửi tin cũ và không xóa lịch sử

**Yêu cầu:** VAL-04; FR-04.04; FR-01.08

**Tiền điều kiện:** Phiên có 4 tin đã được tạo qua chat. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** 2 lượt chat trước, 4 tin cũ. Câu mới với history_limit=0.

**Thực hiện:** Chụp 4 tin cũ, gửi câu mới với history_limit=0, quan sát đối số history tại ranh giới gọi mô hình, đọc lịch sử.

**Mong đợi:** history truyền cho hàm answer là []. Chat 200, 4 tin cũ giữ nguyên và thêm đúng 2 tin mới, tổng 6.

**Thực tế:** history gửi vào answer=[] khi limit=0. Chat 200. Bốn tin cũ giữ nguyên và thêm hai tin, tổng 6.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-005.json).

## TC-SESSION-006 — history_limit=1 và 3 tính theo tin nhắn

**Yêu cầu:** FR-04.04; VAL-04

**Tiền điều kiện:** Mỗi lượt con dùng phiên riêng có 6 tin cũ. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** Hai phiên riêng, mỗi phiên 6 tin cũ. history_limit=1 và 3.

**Thực hiện:** Lần lượt gửi history_limit=1 và 3, so history gửi cho answer với 1 hoặc 3 tin cuối trước lượt mới.

**Mong đợi:** Mỗi chat 200. history đúng 1 hoặc 3 tin gần nhất theo thứ tự cũ→mới, có thể bắt đầu bằng assistant. Không lấy 1 hoặc 3 cặp.

**Thực tế:** limit=1 gửi đúng 1 tin cuối. limit=3 gửi đúng 3 tin cuối. Đều theo thứ tự cũ→mới, chat 200, lịch sử mỗi phiên tăng từ 6 lên 8 tin.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-006.json).

## TC-SESSION-007 — Mặc định 5, giới hạn 10 và ít tin hơn giới hạn

**Yêu cầu:** FR-04.04; VAL-04

**Tiền điều kiện:** Mỗi lượt con dùng phiên riêng. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** 8 tin, bỏ history_limit. 12 tin, limit=10. 2 tin, limit=10.

**Thực hiện:** Chuẩn bị 8 tin rồi bỏ history_limit, chuẩn bị 12 tin rồi đặt 10, chuẩn bị 2 tin rồi đặt 10.

**Mong đợi:** Ba chat 200. history lần lượt đúng 5, 10 và 2 tin cuối theo thứ tự cũ→mới. Không thêm tin giả khi số tin cũ ít hơn giới hạn.

**Thực tế:** Bỏ history_limit gửi đúng 5/8 tin gần nhất. limit=10 gửi đúng 10/12 tin và toàn bộ 2/2 tin khi ít hơn giới hạn. Các chat 200.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-007.json).

## TC-SESSION-008 — Xóa lịch sử giữ phiên, ngành và phiên khác

**Yêu cầu:** FR-04.03; FR-04.01; FR-03.04

**Tiền điều kiện:** A và B đều có hội thoại và một ngành quan tâm. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** A có 4 tin, B có 2 tin. Mỗi phiên lưu 1 ngành. Xóa A hai lần rồi chat A với limit=10.

**Thực hiện:** Chụp dữ liệu hai phiên, DELETE lịch sử A, kiểm tra A/B, xóa lại A rồi chat tiếp vào A.

**Mong đợi:** DELETE 204 không body. A rỗng nhưng giữ ngành, B giữ nguyên lịch sử/ngành. Xóa lại 204. Chat tiếp A 200 với cùng mã, lịch sử mới chỉ có 2 tin mới.

**Thực tế:** Hai lần DELETE đều 204, body rỗng. A hết tin và giữ ngành, B giữ nguyên. Chat tiếp cùng mã A trả 200, history=[], chỉ lưu hai tin mới.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-008.json).

## TC-SESSION-009 — Phiên không tồn tại

**Yêu cầu:** FR-04.02; FR-04.03; FR-01.08

**Tiền điều kiện:** UUID hợp lệ nhưng chưa tạo, có một phiên đối chứng đã chat. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** UUID ngẫu nhiên chưa tồn tại và một phiên đối chứng có 2 tin.

**Thực hiện:** GET và DELETE messages của UUID không tồn tại, POST chat dùng UUID đó, đối chiếu phiên thật trước/sau.

**Mong đợi:** Cả 3 trả 404 SESSION_NOT_FOUND, field=session_id, không gọi answer, không đổi dữ liệu phiên đối chứng.

**Thực tế:** GET/DELETE lịch sử và POST chat với UUID chưa tạo đều 404 SESSION_NOT_FOUND, field=session_id. DB phiên thật giữ nguyên, không gọi answer cho yêu cầu lỗi.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-009.json).

## TC-SESSION-010 — Thiếu thông tin đăng nhập

**Yêu cầu:** NFR-02

**Tiền điều kiện:** Bật tài khoản nhóm QA, có phiên đối chứng. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** Không Authorization, 8 route/phương thức gồm cả đọc, tạo, xóa và chat.

**Thực hiện:** Không gửi Authorization khi GET /, /docs, /openapi.json, /api/majors, GET/DELETE messages, POST sessions và POST chat.

**Mong đợi:** Tất cả trả 401 TEAM_LOGIN_REQUIRED, có WWW-Authenticate Basic và Cache-Control no-store. Không đổi DB và không gọi answer.

**Thực tế:** 8 yêu cầu không Authorization đều 401 TEAM_LOGIN_REQUIRED, có Basic challenge và no-store. DB giữ nguyên, không phát sinh lời gọi answer.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-010.json).

## TC-SESSION-011 — Đăng nhập sai hoặc header không hợp lệ

**Yêu cầu:** NFR-02

**Tiền điều kiện:** Bật tài khoản nhóm QA. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** Sai mật khẩu, sai tên, base64 lỗi, Basic thiếu dấu hai chấm, Bearer giả.

**Thực hiện:** POST sessions bằng sai mật khẩu, sai tên, Basic base64 lỗi, Basic thiếu dấu hai chấm và Bearer giả.

**Mong đợi:** Mọi biến thể trả 401 TEAM_LOGIN_REQUIRED, có yêu cầu Basic, không tạo phiên và không gọi answer.

**Thực tế:** 5 biến thể sai đều 401 TEAM_LOGIN_REQUIRED, có Basic challenge và no-store. Không tạo thêm phiên, không gọi answer.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-011.json).

## TC-SESSION-012 — Đăng nhập đúng bằng tài khoản nhóm

**Yêu cầu:** NFR-02; FR-04.01; FR-04.02

**Tiền điều kiện:** Bật tài khoản chung QA. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** Basic tài khoản nhóm QA đúng. Dữ liệu xác thực tổng hợp nằm trong script chạy lại.

**Thực hiện:** Dùng Basic đúng, mở /, /docs, /openapi.json và danh mục, tạo phiên, chat rồi đọc lịch sử.

**Mong đợi:** Trang/docs/schema/danh mục 200, tạo phiên 201, chat và lịch sử 200 với đúng cặp tin. Kiểm tra tài khoản chung, không suy ra phân quyền cá nhân.

**Thực tế:** Đăng nhập đúng mở được trang, docs, OpenAPI và danh mục với 200. Tạo phiên 201, chat/lịch sử 200 và lưu đúng hai tin.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-012.json).

## TC-SESSION-013 — Health công khai và không lộ bí mật

**Yêu cầu:** NFR-02; NFR-01; NFR-03

**Tiền điều kiện:** Bật tài khoản nhóm QA và token quản trị giả. Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.

**Dữ liệu:** Không Authorization và Basic lỗi. Cấu hình QA dùng mock và token quản trị giả.

**Thực hiện:** GET /health không đăng nhập và bằng header sai. Đối chiếu JSON với cấu hình thử.

**Mong đợi:** Cả hai trả 200, ok=true, llm_mode=mock, llm_configured=true. Không chứa giá trị mật khẩu/token hoặc trường khóa bí mật. Không đổi DB và không gọi answer.

**Thực tế:** Health không đăng nhập và với header sai đều 200. ok=true, llm_mode=mock, llm_configured=true. Không có giá trị hay trường bí mật được kiểm tra, DB giữ nguyên.

**Kết quả:** Pass. [Minh chứng](evidence/TC-SESSION-013.json).

## Kết quả bổ sung UI xác nhận xóa

- Hộp confirm xuất hiện trước xóa — Pass. Quan sát confirm với thông báo “Xóa tất cả tin nhắn của cuộc trò chuyện hiện tại? Phiên sẽ được giữ lại.”, có Cancel và OK.
- Hủy xóa giữ nguyên dữ liệu — Pass. DB trước/sau Cancel giống nhau. Còn 2 phiên, 4 tin và 1 ngành.
- Hủy không gửi DELETE — Pass. Số DELETE trước và sau Cancel là 0 và 0.
- Xác nhận gửi DELETE đúng phiên — Pass. [{"time": "2026-12-18T11:06:21.161551+07:00", "method": "DELETE", "path": "/api/sessions/9a5292fc-5915-4e03-ad23-57ab65484a05/messages", "status": 204}]
- Xác nhận xóa hết tin và giữ phiên — Pass. A còn 0 tin. Bảng sessions giống trước xóa. Giao diện hiển thị màn hình chào.
- Giữ ngành quan tâm — Pass. Bảng favorites trước/sau xóa giống nhau. Giao diện Đã lưu (1/5) còn Sư phạm Toán học, mã 7140209.
- Không ảnh hưởng phiên B — Pass. Hai tin B giữ nguyên nội dung, ID, nguồn, phiên bản và thời điểm trong DB. UI tải lại vẫn hiện hội thoại B.
- Chat tiếp và tải lại trên cùng phiên A — Pass. Cùng mã A có đúng user “Sư phạm Toán học — QA UI17 phiên A sau xóa” và một tin assistant mới. Sau tải lại UI chỉ hiện hai tin mới.

[Minh chứng UI](UI/result.json). Không cộng trùng mã ca 008.
