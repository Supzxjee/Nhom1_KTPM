# Bàn giao kiểm thử của Đức Anh

## Bản tổng hợp mới cho #13/#20 sau bốn retry PR #36

Đã được Đức Anh duyệt đăng. Mở [Excel tổng hợp](HoSoKiemThu_DucAnh.xlsx), [RTM tổng](tong-hop-13-20/RTM_TongHop.csv) và [kết quả/log chi tiết](tong-hop-13-20/README.md).

Giữ 81 mã ca chức năng. AI: **129 lượt chính + 5 retry = 134 lần thử**, **116 Pass, 13 Fail nội dung, 5 lỗi dịch vụ cũ**. Đủ **43/43 câu GQ** có ít nhất ba phản hồi để chấm. Bốn retry GQ-12/14/21 đều Pass, phiên mới trên website. Giữ nguyên log 503, chưa kết luận nguyên nhân đã được sửa. PR #36 chưa merge.

## Hồ sơ đợt trước, giữ làm lịch sử

Các số liệu 68 ca/63 lượt AI và nhận xét chưa nhận hồ sơ bên dưới thuộc đợt bàn giao cũ. Số liệu hiện tại xem bản tổng hợp mới ở trên.

Cập nhật ngày 18/12/2026. Đã được Đức Anh duyệt và đăng lên GitHub.

## Kết quả đã có minh chứng

| Phần | Kết quả và nơi đọc |
|---|---|
| 35 ca EP/BVA | Có thiết kế, Expected và kết quả API 35 Pass. API/ chứa lần chạy tự động, HTTP_doi_chieu/ chứa lượt Đức Anh gửi từng ca và đối chiếu. Cùng 35 mã ca, không cộng thành 70. |
| Lượt người dùng | ThuCong/ có TC-DA-001 của Lê Đức Anh, Pass ngày 15/12. Excel Q–T ghi đúng người, ngày và log. |
| Yêu cầu và RTM | 38/38 yêu cầu có ca thiết kế liên kết. 65/68 ca có mã SRS chi tiết, ba ca UI gắn mức FR-01 và có tiêu chí bổ sung để nhóm chốt. |
| AI của Đức Anh | 33 lượt GQ-01…11, 24 đúng dữ kiện chính, 23 đạt đủ thuộc tính, 10 Fail. |
| AI Kiến Lâm vòng 2 | 30 lượt GQ-34…43 tại 380e49c. Đã đọc output và review 30 Pass. Giữ bảng chấm gốc và review cạnh nhau. |
| Tổng AI đã nhận | 63 lượt tại hai môi trường, 53 Pass, 10 Fail (84,1%). Đây là tỷ lệ trên các lượt đã nhận. |
| 68 ca chức năng đã nhận | 35 Đức Anh, 12 Bảo Châu, 21 Kiến Lâm. Theo log gốc có 67 Pass và 1 Fail. Lượt AI, khám phá, unit và API khác được thống kê riêng. |

## Đọc Excel

Mở TongKet. Dòng 24–28 đối chiếu ca có xác nhận chạy tay. Dòng 45–56 và 59–91 là 33 lượt của Đức Anh. Dòng 100–135 là 30 lượt Lâm và ghi chú nguồn. Dòng 138–142 tổng hợp hai tập. Dòng 145–156 thống kê GQ-34…43.

TestCase cột K là kết quả theo log ban đầu. Cột Q–T dành cho lượt người dùng xác nhận, hiện có TC-DA-001. RTM ghi ca liên kết và mức minh chứng. BaoCaoLoi giữ hai issue GitHub #28/#29, bốn DA-AI trong Excel là bản chụp khi duyệt, đã được tạo thành issue #31–#34 theo liên kết bên dưới. RuiRo và UocLuong giữ nguyên mẫu.

Tất cả hyperlink cũ trong Excel được giữ. Một số minh chứng mới hiển thị dưới dạng đường dẫn tương đối. Giữ các thư mục cùng cấp với Excel để tra file.

## Hồ sơ bàn giao

- [Excel](HoSoKiemThu_DucAnh.xlsx).
- [Review 33 lượt](AI/REVIEW_33_LUOT.md).
- [Review 30 lượt Lâm](AI_Lam_vong2/REVIEW.md).
- [Rà yêu cầu và RTM](ThietKe/Review_SRS_RTM.md).
- [Bản nội dung bốn bug report đã duyệt](DuThaoIssue/).
- [Danh sách thay đổi GitHub](XEM_TRUOC_GITHUB.md).

## Phần nhóm cần bàn giao tiếp

Đã bổ sung hồ sơ 13 TC-SESSION tại [issue #17](issue-17/README.md). Còn thiếu 66 lượt GQ-12…33 của Châu/Thảo. Đã bổ sung [hồ sơ hộp trắng issue #4](issue-4/README.md). Chưa có đủ nhật ký hai phiên thăm dò, retest trước/sau sửa và 5 Whys. Hai lỗi #28/#29 vẫn mở theo lần kiểm tra GitHub.

Bộ này hoàn tất phần rà soát và tổng hợp hiện có của Đức Anh. Việc nhận bàn giao và tổng hợp toàn nhóm tiếp tục theo các mã còn thiếu. Không điền Actual thay người thực hiện.

## Cách chấm và nguồn

Tỷ lệ chung tính theo bốn thuộc tính áp dụng, không cộng điểm 0–4 giữa hai bảng chấm. Tập của Đức Anh dùng ứng dụng cục bộ và đã ghi modelVersion từ nhà cung cấp. Tập của Lâm dùng website, chỉ quan sát được mode=gemini. /health không công bố tên model.

Các tệp JSON response/context, request và thời điểm được giữ nguyên. HCMUE_SPS_2026.pdf là căn cứ nội dung. SRS 1.2 trong ThietKe là bản làm việc, các câu hỏi làm rõ vẫn được ghi trong review. Bản báo cáo Google Docs không được thay đổi trong lần chuẩn bị này.


## Các issue lỗi đã tạo

- [[DA-AI-01] Không trả lời được mã tuyển sinh và tên trường dù có trong tài liệu](https://github.com/Supzxjee/Nhom1_KTPM/issues/31)
- [[DA-AI-02] Không xác định được tổng 48 mục theo TT trong danh mục tuyển sinh](https://github.com/Supzxjee/Nhom1_KTPM/issues/32)
- [[DA-AI-03] Câu trả lời dẫn Đoạn 20 ngoài ngữ cảnh và danh sách nguồn của lượt chạy](https://github.com/Supzxjee/Nhom1_KTPM/issues/33)
- [[DA-AI-04] Chưa hỏi làm rõ ngành khi câu hỏi chỉ nêu tiếng Anh](https://github.com/Supzxjee/Nhom1_KTPM/issues/34)

Các tệp `XEM_TRUOC_GITHUB.md`, `DuThaoIssue/`, `manifest_github.json` và `SHA256.txt` lưu bản đã duyệt trước khi đăng. README này cập nhật trạng thái xuất bản. Nội dung và hash của các minh chứng được giữ nguyên.


## Bổ sung hồ sơ issue #17

Đức Anh đã nhận làm bổ sung phần phiên, lịch sử và đăng nhập. [Hồ sơ #17](issue-17/README.md) có 13 ca TC-SESSION-001…013 đạt ở đợt API cục bộ, kèm 8 kiểm tra UI xác nhận xóa đạt cho cùng ca 008. Có [Excel riêng](issue-17/HoSo_SESSION_17.xlsx), log request/response, ảnh UI và snapshot dữ liệu. Đức Anh thực thi hỗ trợ Đức Anh, dùng DB QA tạm và mô hình mock. Không cộng phần UI thành ca thứ 14 hay ghi thành 13 lượt sinh viên tự chạy tay.

Các số liệu 68 ca và Excel bàn giao phía trên giữ bản chụp trước bổ sung #17. Hồ sơ bổ sung được lưu riêng để đối chiếu.



## Bổ sung hồ sơ issue #4

[Hồ sơ hộp trắng và unit test](issue-4/README.md) được Đức Anh nhận làm bổ sung phần Thảo, Đức Anh thực hiện phân tích và thực thi. Có 103 test Pass gồm 40 test cũ và 63 test bổ sung. Hàm validate_query đạt 21/21 câu lệnh và 20/20 nhánh. CFG chính có V(G)=11 bằng hai cách, 11 đường thực thi độc lập. Bảng MC/DC có 10 điều kiện có cặp đạt và một điều kiện bất khả thi đã giải thích. Có CFG mở rộng short-circuit riêng và các báo cáo coverage gốc. Mã ứng dụng giữ nguyên.



## Bổ sung hồ sơ môi trường và CI — issue #12

Đức Anh tiếp nhận phần môi trường và CI. [Hồ sơ #12](issue-12/README.md) có kết quả cài môi trường sạch, 73 test ứng dụng đạt, 14 kiểm tra HTTP đạt, các script dùng chung với CI và [mẫu khảo sát của 3 thành viên](issue-12/MauKhaoSat/KhaoSat_3ThanhVien.md). Workflow mới tạo JUnit/coverage, quét tệp theo dõi và upload artifact. Kết quả chạy GitHub sau xuất bản được ghi trong issue #12. Các nhật ký khảo sát cá nhân chờ thành viên tự thực hiện và điền.



## Bổ sung kiểm thử AI GQ-23…33 — issue #21

Đức Anh tiếp nhận phần việc trước đây giao Thảo, Đức Anh thực hiện thực thi và chấm. [Hồ sơ #21](issue-21/README.md) có 33 lượt chính bằng Gemini thật: 29 Pass, 3 Fail nội dung ở GQ-24 và một lỗi dịch vụ GQ-29. Có thêm lượt GQ-29-R1 thành công, giữ nguyên log 503 gốc. Tổng 34 log, đủ ba phản hồi AI để chấm cho mỗi câu. [Bảng chấm](issue-21/BangCham.csv), input/output provider, prompt, nguồn và phiên bản đều được lưu. Lỗi GQ-24 thiếu Sư phạm công nghệ 7140246 được bàn giao theo DA-AI-05.

Các số liệu AI 63 lượt và Excel bàn giao phía trên giữ bản chụp trước bổ sung #21. Hồ sơ #21 được lưu riêng để đối chiếu, chưa cộng lại vào Excel tổng trong lần đăng này.

