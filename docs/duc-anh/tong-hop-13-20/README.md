# Excel và RTM tổng cho #13/#20

Đức Anh đã duyệt đăng bản bổ sung bốn retry PR #36 ngày 18/12/2026. PR chưa merge. Giữ nguyên log 503 và bảng chấm đợt chính, retry lưu riêng.

## Tệp sử dụng

- [Excel sáu sheet](HoSoKiemThu_TongHop_13_20.xlsx), [RTM tổng CSV](RTM_TongHop.csv).
- [Bảng chấm bốn retry](retry-pr36/BangCham.csv), [chi tiết JSON](retry-pr36/BangCham.json), [log retry](retry-pr36/AI).
- [Kết quả chạy bù](retry-pr36/KetQua_ChayBu_XemTruoc.md), [bản sao log 503 cũ](retry-pr36/LogCu_4Luot503).
- [Review PR #36 và kết quả bổ sung](Review_PR36_va_TongHop.md).
- [Bảng chấm 33 lượt chính của Châu](Review_PR36.csv) giữ nguyên 29 Pass và 4 Fail dịch vụ.
- [Kiểm tra Excel](KiemTra_HoSo.json), [mã băm](SHA256.json).

## Kết quả hiện tại

| Phạm vi | Kết quả |
|---|---|
| Ca chức năng | 81 mã: 80 Pass, 1 Fail theo log từng đợt |
| RTM | 38 yêu cầu có liên kết, không đồng nghĩa toàn yêu cầu đã đạt |
| AI lượt chính | 129 lượt: 111 Pass, 13 Fail nội dung, 5 Fail dịch vụ |
| Retry riêng | 5 Pass: GQ-29-R1 và bốn retry PR #36 |
| AI gồm retry | 134 lần thử, 129 phản hồi chấm được: 116 Pass, 13 Fail nội dung; 5 lỗi dịch vụ cũ |
| Bộ GQ | 43/43 câu đủ ít nhất ba phản hồi để chấm |
| GQ-12…22 | 37 lần thử, 33 phản hồi Pass, 4 lỗi dịch vụ cũ; 11/11 câu đủ ba phản hồi |
| Lỗi đã đăng | #28/#29/#31/#32/#33/#34/#37 vẫn mở tại lúc cập nhật |

Bốn retry GQ-12-R02-RETRY1, GQ-14-R02-RETRY1, GQ-21-R01-RETRY1, GQ-21-R02-RETRY1 đều HTTP 200, bốn thuộc tính Pass sau đối chiếu PDF. Đức Anh thực hiện Đức Anh chạy trực tiếp website bằng bốn phiên mới, history_limit=0. Model chính xác/cấu hình/commit server chưa được API công bố.

#4 unit103 Pass; #12 CI73/smoke14 Pass có test trùng nhau, không cộng thành ca độc lập. #17 API13 Pass và UI8 kiểm tra cùng TC-SESSION-008. Chạy tay: 1 ca Đức Anh đã lưu, 47 ca Đức Anh chưa có lượt chạy tay; 33 ca Châu/Lâm chờ xác nhận. Ba khảo sát #12 chưa điền. FR-01.09…11 vẫn là đề xuất, retest/hồi quy #26 thuộc Kiến Lâm.

## Cách đọc Excel

- TestCase: K giữ log từng đợt; Q–T dành cho người dùng chạy tay. Không thêm retry vào 81 ca chức năng.
- TongKet: 139–144 tổng theo đợt; 162–194 giữ 33 lượt chính Châu; 201–234 hồ sơ #21; 239–283 theo 43 câu; 287–289 tách chính/retry; **299–303 là bốn retry mới**.
- RTM: cột H cập nhật sau retry, dòng 60–65 bổ sung bốn mã retry và link. Danh mục 38 yêu cầu không đổi.
- Dòng 35–39 giữ kết quả suite cũ, không cộng lặp #4/#12.
- Excel tại `../HoSoKiemThu_DucAnh.xlsx` được cập nhật cùng blob.

## Lịch sử và xác minh

Đã kiểm tra SHA256 của 46 tệp hồ sơ Châu trước/sau chạy bù, tất cả giữ nguyên. Bốn log 503 và bốn JSON lỗi có bản sao nguyên byte tại retry-pr36/LogCu_4Luot503. Chú thích “chưa cập nhật GitHub/Excel” trong tệp thu thập phản ánh thời điểm trước khi được Đức Anh duyệt; lần bàn giao này đã cập nhật cả hai.

Đã mở lại Excel, kiểm tra tổng, thử đổi thuộc tính retry trong bộ nhớ rồi bỏ thay đổi, quét lỗi công thức, kiểm tra OOXML và xem vùng thay đổi. Giữ dữ liệu, style, đích liên kết TestCase/BaoCaoLoi/RuiRo/UocLuong. Không khẳng định nguyên nhân 503 đã được sửa. Những điểm review về quy tắc chấm và metadata PR #36 còn cần cập nhật.
