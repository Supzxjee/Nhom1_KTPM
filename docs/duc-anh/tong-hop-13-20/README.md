# Excel và RTM tổng cho #13/#20

Bản ngày 18/12/2026 đã được Đức Anh duyệt đăng. Giữ nguyên byte Excel từ bản xem trước. Dữ liệu tổng hợp từ main `09160bd`, PR #36 tại `65d2b1e` và các hồ sơ #4/#12/#17/#21 đã đăng. PR #36 chưa merge.

## Tệp sử dụng

- [Excel tổng hợp sáu sheet](HoSoKiemThu_TongHop_13_20.xlsx): TestCase, RTM, BaoCaoLoi, RuiRo, UocLuong, TongKet.
- [RTM tổng CSV](RTM_TongHop.csv): 38 yêu cầu, đọc nhanh hoặc nhập bảng.
- [Nhận xét review PR #36](Review_PR36_va_TongHop.md).
- [Bảng chấm 33 lượt PR #36](Review_PR36.csv) và [chi tiết JSON](Review_PR36.json).
- [Kiểm tra Excel đã lưu](KiemTra_HoSo.json), [đoạn TXT đối chiếu](NguonTXT_DoiChieu.txt), [mã băm và blob](SHA256.json).
- [Log gốc của Bảo Châu tại commit đã review](https://github.com/Supzxjee/Nhom1_KTPM/tree/65d2b1e57865a96e55992a2365097cd00f652dc6/docs/BaoChau/AI_Testing_GQ12_GQ22).

## Kết quả tổng hợp

| Phạm vi | Kết quả |
|---|---|
| Ca chức năng có hồ sơ | 81 mã: 80 Pass, 1 Fail theo log từng đợt |
| RTM | 38 yêu cầu có liên kết, không đồng nghĩa toàn yêu cầu đã đạt |
| AI lượt chính | 129 lượt: 111 Pass, 13 Fail nội dung, 5 Fail dịch vụ |
| Retry | 1 lượt Pass, giữ riêng lỗi ban đầu |
| AI gồm retry | 130 bản ghi, 125 phản hồi chấm được: 112 Pass, 13 Fail nội dung; 5 lỗi dịch vụ |
| Số câu GQ | 43 câu có dữ liệu; 40 câu đủ ít nhất 3 phản hồi để chấm |
| Lỗi đã đăng | #28/#29/#31/#32/#33/#34/#37 đều đang mở tại lúc tổng hợp |

GQ-12-R02, GQ-14-R02, GQ-21-R01/R02 cần chạy bù độc lập. Giữ nguyên log 503. Nhận 29 phản hồi Pass của Châu vào thống kê, tiếp tục theo dõi phần cần sửa trong PR #36.

#4 có 103 test hộp trắng Pass. #12 có CI 73 test ứng dụng Pass và 14 HTTP smoke Pass. Các suite có phần trùng nhau, không cộng thành số ca độc lập. #17 có 13 ca API Pass và 8 kiểm tra UI thuộc cùng TC-SESSION-008, không thêm mã ca.

Chạy tay: 1 ca Đức Anh đã lưu, 47 ca Đức Anh chưa có lượt chạy tay (34 EP/BVA và 13 phiên); 33 ca của Châu/Lâm chờ xác nhận. Ba mẫu khảo sát cá nhân #12 còn trống. Ba tiêu chí UI FR-01.09…11 vẫn là đề xuất. Retest/hồi quy #26 thuộc Kiến Lâm.

## Cách đọc Excel

- TestCase: cột K giữ kết quả log gốc. Q–T dành cho minh chứng người dùng chạy tay. 68 ca cũ ở dòng 4–71, 13 TC-SESSION ở 72–84, bảng EP/BVA chuyển xuống 89–93.
- RTM: mã yêu cầu, ca liên kết và phạm vi còn thiếu. UI xác nhận xóa đã bổ sung ở FR-04.03.
- TongKet: dòng 139–144 tổng AI theo đợt, 162–194 review Châu, 201–234 hồ sơ #21, 239–283 đủ 43 câu, 287–289 tách lượt chính/retry, 292–296 bằng chứng kỹ thuật và việc còn lại.
- Các dòng 35–39 giữ kết quả suite cũ. Không cộng lặp với #4/#12.
- Một số câu “bản xem trước/chưa cập nhật GitHub” trong Excel là chú thích của bản đã duyệt được giữ nguyên. Trạng thái bàn giao hiện tại theo README này và bình luận #13/#20.

## Kiểm tra tệp

Đã mở lại Excel, đối chiếu tổng số, thử thay đổi dữ liệu trong bộ nhớ và bỏ thay đổi thử, quét lỗi công thức, kiểm tra OOXML và xem các vùng thay đổi. Giữ nguyên 68 ca A–M, 63 dòng review AI cũ, 121 liên kết gốc; RuiRo/UocLuong giữ nguyên XML. Excel ở `../HoSoKiemThu_DucAnh.xlsx` được cập nhật cùng blob để liên kết bàn giao cũ mở được bản tổng mới.
