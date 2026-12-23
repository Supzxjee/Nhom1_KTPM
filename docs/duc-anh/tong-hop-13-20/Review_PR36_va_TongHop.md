# Review PR #36 và cập nhật hồ sơ #13/#20

## Kết quả bốn lượt chạy lại

GQ-12-R02-RETRY1, GQ-14-R02-RETRY1, GQ-21-R01-RETRY1 và GQ-21-R02-RETRY1 đều HTTP 200, bốn thuộc tính Pass. Bốn phiên mới trên website, history_limit=0. Giữ nguyên bốn log 503.

Phần Châu: 37 lần thử, 33 phản hồi Pass, 4 lỗi dịch vụ cũ. 11/11 câu đủ ba phản hồi. Toàn nhóm: 134 lần thử (129 chính + 5 retry), 116 Pass, 13 Fail nội dung, 5 lỗi dịch vụ giữ lại; 43/43 câu đủ ít nhất ba phản hồi.

[Bảng chấm retry](retry-pr36/BangCham.csv), [log nguyên văn](retry-pr36/AI). Excel/RTM đã bổ sung retry riêng. Mục chạy bù trong review ban đầu đã được đáp ứng. Quy tắc Pass, metadata và cách mô tả xác minh nguồn vẫn cần sửa. Không khẳng định đã sửa nguyên nhân 503.

## Nhận xét ban đầu, giữ làm lịch sử tại commit PR 65d2b1e


Người phụ trách/reviewer: Lê Đức Anh. Đức Anh đối chiếu hồ sơ. Phạm vi review là commit PR ghi bên dưới, PR chưa merge.

## Kết luận review

PR #36 tại commit `65d2b1e57865a96e55992a2365097cd00f652dc6` bổ sung hồ sơ GQ-12…22 và `docs/rubric_cham.md`, không sửa mã ứng dụng. Đã đọc 33 raw outputs, 4 JSON lỗi, CSV nhật ký/kết quả/thống kê, kế hoạch, báo cáo, script chạy và script kiểm tra. `verify_integrity.py` chạy lại thành công với bộ câu hỏi trên main.

- 33/33 input khớp nguyên văn bộ câu hỏi hiện tại. Có 33 session_id riêng biệt, history_limit=0.
- 29 lượt HTTP 200: cả bốn thuộc tính áp dụng đều Pass sau đối chiếu PDF và TXT. Không phát hiện lỗi nội dung trong 29 câu trả lời.
- 4 lượt HTTP 503 LLM_UNAVAILABLE: GQ-12-R02, GQ-14-R02, GQ-21-R01/R02. Không chấm bốn thuộc tính, ghi Fail dịch vụ riêng.
- Đạt nội dung trên phản hồi chấm được: 29/29 (100%). Đạt trên toàn bộ lần thử: 29/33 (87,9%). Hai mẫu số khác nhau.
- GQ-12 có 2, GQ-14 có 2, GQ-21 có 1 phản hồi. Chỉ 8/11 câu đủ 3 phản hồi để đánh giá. Cần 4 lượt chạy bù, giữ nguyên lỗi ban đầu và ghi mã retry mới.

## Các điểm cần sửa trong PR trước khi kết luận hoàn thành

1. **Thống nhất điều kiện Pass.** `test_plan.md` mục 5, `report.md` mục chấm và rubric mới cho phép điểm 3/4 vẫn Pass dù thiếu nguồn. Hồ sơ tổng dùng cả bốn thuộc tính áp dụng đều đạt, nguồn N/A chỉ khi không có dữ kiện cần dẫn. Đề nghị sửa quy tắc và kiểm tra lại bảng chấm. Với 29 phản hồi hiện có, kết quả vẫn 29 Pass. Không cộng điểm 0–4 giữa các đợt chấm khác nhau.
2. **Bổ sung 4 phản hồi còn thiếu.** Có đủ ba lần thử không đồng nghĩa đủ ba câu trả lời để so sánh tính ổn định. Script integrity hiện vẫn báo OK khi có lượt lỗi, nên không dùng kết quả này chứng minh đã đủ phản hồi.
3. **Sửa metadata và phần kết luận báo cáo.** Commit 7169a15 được script lấy từ máy chạy client, không chứng minh commit server. temperature/maxOutputTokens là chuỗi ghi cứng trong script, chưa phải cấu hình server quan sát được. Tiếp tục để tên/phiên bản model là chưa xác nhận. Sửa dòng nhánh, file chưa commit và câu “Không commit/push” đã lỗi thời. GQ-12…22 không có ca injection nên bỏ kết luận bao quát “không injection”.
4. **Làm rõ tình trạng nguồn.** `dataset_verified=false` là cờ health ghi cứng, không đủ kết luận nguồn server chưa xác minh hoặc đã xác minh. Dẫn mã băm PDF/TXT dùng đối chiếu và bảng vị trí nguồn. Chưa có bản chụp/hash tài liệu thực tế trên server ở thời điểm chạy, nên ghi rõ mức kiểm chứng hiện có.

Ghi chú nhỏ: GQ-16-R01 có nhãn `[Đ oạn 5]` thừa khoảng trắng. JSON citations vẫn chỉ đúng Đoạn 5. GQ-17 dẫn cả Đoạn 2 nhưng đoạn này chỉ có A00TO. Đoạn 3/4/8 đã dẫn kèm hỗ trợ A00 nên không hạ điểm nguồn. Cả hai điểm đã ghi trong review từng lượt.

HTTP 503 chỉ xác nhận lỗi dịch vụ theo response và log đã lưu. Chưa xác định quota, rate limit hay nguyên nhân gốc từ log máy chủ. Không mở bug mới trùng quan sát này trong lần review.

**Khuyến nghị:** nhận 29 phản hồi vào thống kê tổng, giữ #22 chưa hoàn thành cho tới khi sửa hồ sơ và có đủ bốn phản hồi bổ sung. Nhận xét này được dùng để đăng review vào PR #36, không phải chấp thuận merge.

## Excel và RTM đã cập nhật

- Giữ sáu sheet hiện có. TestCase giữ 68 ca cũ, thêm 13 TC-SESSION: tổng 81 mã, 80 Pass/1 Fail theo log từng đợt. Phần API mock, UI và người dùng chạy tay được phân biệt. Tám kiểm tra xác nhận xóa thuộc TC-SESSION-008, không cộng thành ca thứ 82.
- RTM giữ 38 yêu cầu, bổ sung liên kết 13 ca phiên/đăng nhập, GQ-12…33, hộp trắng #4, CI #12, bug #37 và kết quả UI xóa. Các liên kết là bằng chứng kiểm tra trong phạm vi ca, không đánh dấu toàn bộ yêu cầu đã đạt.
- Tổng AI: 129 lượt chính + 1 retry = 130 bản ghi. 125 phản hồi chấm được: 112 Pass, 13 Fail nội dung. 5 lần thử lỗi dịch vụ. Trong 129 lượt chính: 111 Pass, 13 Fail nội dung, 5 Fail dịch vụ. Retry thêm 1 Pass, không ghi đè lỗi.
- Đã nhận dữ liệu cho đủ 43 câu. 40/43 câu có ít nhất ba phản hồi chấm được. GQ-12/14/21 còn thiếu bốn phản hồi.
- BaoCaoLoi theo dõi 7 issue đang mở: #28, #29, #31, #32, #33, #34, #37. Chưa ghi nhận sửa/retest. GQ-13/14 của Châu đạt ở lần chạy khác không được dùng đóng lỗi #31 trên môi trường cũ.
- Hộp trắng #4: 103 test Pass, coverage hàm 100% statement/branch. CI #12: 73 test ứng dụng Pass, HTTP smoke 14 Pass. Suite CI có test trùng bộ hộp trắng, không cộng thành 176 ca độc lập.
- TC-DA-001 chạy tay ngày 15/12/2026. Lượt trình duyệt ngày 23/12/2026: 47/47 ca còn lại Pass trên máy chủ QA cục bộ, Claude điều khiển Chrome, phụ trách Đức Anh. 33 ca của Châu/Lâm giữ trạng thái chờ xác nhận. Ba mẫu khảo sát cá nhân #12 còn chưa điền.
- Giữ ba tiêu chí UI FR-01.09…11 là đề xuất cần chốt. Giữ việc retest/hồi quy #26 và biên tệp 10 MiB thuộc phần Kiến Lâm.

## Căn cứ

- Main dùng khi tổng hợp: `09160bd4173d347fc2f7405a0adc15a7bbc849d9`.
- PDF nguồn 39 trang, SHA256 `0569b6284548f5e82fd38d83e77033d507fd6a4d3414dc676151d26395efbabd`.
- TXT SHA256 `fdc467cd5036e87d0444e170bc7ec595d45beefa9eb8fc8e874f5f7946861f1c`. Blob TXT trên PR và main giống nhau.
- Excel nền git blob `2c08ea568c66b0866f75ecca7726520bee4f96fe`.
- Hồ sơ đã đăng: `docs/duc-anh/issue-4`, `issue-12`, `issue-17`, `issue-21`. Phần Châu tham chiếu commit PR, chưa coi đã merge main.
- Review từng lượt: `Review_PR36.csv/json`. Bản Excel lưu link raw output bất biến theo commit. Nhật ký gốc và điểm gốc không sửa.

