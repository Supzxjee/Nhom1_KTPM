# Rà soát SRS và RTM của Đức Anh

Ngày 15/12/2026 • [Issue #13](https://github.com/Supzxjee/Nhom1_KTPM/issues/13) • Chờ nhóm xác nhận

**38/38 yêu cầu có ít nhất một ca thiết kế. 65/68 ca đã nhận liên kết được với yêu cầu chi tiết.** Ba ca còn lại có chức năng cha FR-01. Tất cả 68 ca có dữ liệu, bước, Expected, Actual và trạng thái. Không trùng mã hoặc trùng nguyên bộ điều kiện, dữ liệu, bước và Expected. Kết quả này chưa loại trừ các ca diễn đạt khác nhau nhưng trùng mục đích.

Đối chiếu [SRS 1.2](duc_anh_15122026/ThietKe/SRS_HCMUE_Chatbot_v1.2.md), [dữ liệu truy vết](duc_anh_15122026/ThietKe/Doi_soat.json), [12 ca của Châu](https://github.com/Supzxjee/Nhom1_KTPM/pull/30) và [21 ca của Lâm](https://github.com/Supzxjee/Nhom1_KTPM/pull/10). Chưa thấy 13 ca của Thảo trong các nhánh và PR đã kiểm tra. Độ phủ thiết kế không xác nhận số ca chạy tay. Cùng mã TC-DA chỉ tính một lần dù đã chạy qua nhiều công cụ.

## Ba tiêu chí giao diện đề xuất

| Mã tạm | Ca | Tiêu chí cần nhóm xác nhận |
|---|---|---|
| FR-01.09 | TC-UI-001 | Phiên trống hiển thị lời chào và 4 gợi ý theo bộ dữ liệu đã chốt. Xác nhận có bắt buộc đúng 4 và nguyên văn tiêu đề hay không. |
| FR-01.10 | TC-UI-002 | Chọn gợi ý điền đúng nội dung vào ô hỏi, đặt con trỏ trong ô, cập nhật bộ đếm và chưa gửi. Chỉ kỳ vọng 82/500 khi nội dung mẫu dài đúng 82 ký tự. |
| FR-01.11 | TC-UI-005 | Shift+Enter chèn một ký tự xuống dòng, không gửi yêu cầu chat. Hai dòng “Dòng một” và “Dòng hai” cho 17/500. Kiểm tra riêng Enter gửi tin ở TC-UI-004. |

Bảo Châu xác nhận nội dung UI với nhóm trước khi thêm mã vào SRS. Đức Anh cập nhật đồng thời SRS, TestCase và RTM sau khi chốt. Giữ bản 1.2 và kết quả gốc để tra cứu.

## Điểm cần bổ sung hoặc xác nhận

| Phụ trách | Ca hoặc yêu cầu | Việc cần làm |
|---|---|---|
| Đức Anh | TC-DA-020 | Mã 6 số kèm dấu cách vẫn sai sau trim. Bổ sung đối chứng 7140209 kèm dấu cách cuối. [API trả 422](duc_anh_doi_chieu_35/HTTP/TC-DA-EXT-20.json) trong khi mã đúng ở ca 015 trả 200. Giữ đối chứng ngoài 35 ca. |
| Đức Anh | FR-01.04 | BS-05 cho phép liệt kê hai ngành, còn SRS yêu cầu hỏi rõ khi cần phân biệt. Chốt tiêu chí trước lần chạy lại. Phản hồi thiếu căn cứ hiện tại không thỏa cách nào. |
| Hoàng Thảo | FR-04.01–04 và NFR-02 | Gửi TC-SESSION-001…013 theo [#17](https://github.com/Supzxjee/Nhom1_KTPM/issues/17). Đặc biệt thử xóa tin phiên A sau khi lưu ngành, kiểm tra A vẫn tồn tại, ngành còn nguyên và tin của B không đổi. |
| Kiến Lâm | FR-05.02 | Ca nạp tệp hợp lệ chưa bao quát giới hạn tệp. Bổ sung TXT UTF-8 ở 10.485.760 byte và 10.485.761 byte, mong đợi lần lượt 201 draft và 422 không tạo bản mới. |
| Kiến Lâm | FR-01.06 | GQ-39…43 đã thiết kế, chưa nhận log. Không đánh dấu đạt trước khi có phản hồi từng lượt. |
| Cả nhóm | FR-03 và FR-05 | Giữ hai lỗi [#28](https://github.com/Supzxjee/Nhom1_KTPM/issues/28) và [#29](https://github.com/Supzxjee/Nhom1_KTPM/issues/29). TC-FR03-08 và TC-DA-014/016 cùng thử độ dài mã nhưng kiểm tra thao tác lưu và tra cứu khác nhau. |

## Truy vết từ yêu cầu đến ca

Các mục GQ, API, UI và BS có thể là ca ngoài danh sách 68 ca. Bảng này bao gồm cả thiết kế chưa chạy.

| Yêu cầu | Ca liên kết |
|---|---|
| VAL-01 | TC-DA-001, TC-DA-002, TC-DA-003, TC-DA-004, TC-DA-005, TC-DA-006, TC-DA-007, TC-DA-008, TC-DA-009, TC-DA-010, TC-DA-011, TC-DA-012, TC-DA-013 |
| VAL-02 | TC-DA-014, TC-DA-015, TC-DA-016, TC-DA-017, TC-DA-018, TC-DA-019, TC-DA-020, TC-DA-021, TC-DA-023, TC-DA-024, TC-FR03-08 |
| VAL-03 | TC-DA-022 |
| VAL-04 | TC-DA-025, TC-DA-026, TC-DA-027, TC-DA-028, TC-DA-029, TC-DA-030, TC-DA-031, TC-DA-032, TC-DA-033, TC-DA-034, TC-DA-035 |
| VAL-05 | TC-DA-001, TC-DA-006, TC-DA-007, TC-DA-009, TC-DA-010, TC-DA-012, TC-DA-013, TC-DA-014, TC-DA-016, TC-DA-018, TC-DA-019, TC-DA-020, TC-DA-021, TC-DA-022, TC-DA-023, TC-DA-024, TC-DA-025, TC-DA-030, TC-DA-032, TC-DA-033, TC-DA-034, TC-DA-035 |
| FR-01.01 | TC-DA-002, TC-DA-003, TC-DA-004, TC-DA-005, TC-DA-008, TC-DA-011, API-07 |
| FR-01.02 | GQ-01, GQ-02, GQ-03, GQ-04, GQ-05, GQ-06, GQ-07, GQ-08, GQ-09, GQ-10, GQ-11 |
| FR-01.03 | TC-UI-009, GQ-01, GQ-02, GQ-03, GQ-04, GQ-05, GQ-06, GQ-07, GQ-08, GQ-09, GQ-10, GQ-11 |
| FR-01.04 | BS-05 |
| FR-01.05 | API-08, GQ-29, GQ-30, GQ-31, GQ-32, GQ-33, GQ-34, GQ-35, GQ-36, GQ-37, GQ-38 |
| FR-01.06 | GQ-39, GQ-40, GQ-41, GQ-42, GQ-43 |
| FR-01.07 | TC-UI-010, API-06 |
| FR-01.08 | TC-DA-001, TC-DA-002, TC-DA-003, TC-DA-004, TC-DA-005, TC-DA-006, TC-DA-007, TC-DA-008, TC-DA-009, TC-DA-010, TC-DA-011, TC-DA-012, TC-DA-013, TC-DA-025, TC-DA-026, TC-DA-027, TC-DA-028, TC-DA-029, TC-DA-030, TC-DA-031, TC-DA-032, TC-DA-033, TC-DA-034, TC-DA-035, TC-UI-003, TC-UI-004, TC-UI-008, TC-UI-011 |
| FR-02.01 | TC-DA-015 |
| FR-02.02 | TC-DA-014, TC-DA-016, TC-DA-017, TC-DA-018, TC-DA-019, TC-DA-020, TC-DA-021, TC-DA-022 |
| FR-02.03 | TC-DA-021, TC-FR03-09 |
| FR-02.04 | BS-01 |
| FR-03.01 | TC-FR03-01, TC-FR03-02, API-11, API-12 |
| FR-03.02 | TC-DA-023, TC-DA-024, TC-FR03-03, TC-FR03-04, TC-FR03-05, TC-FR03-06, TC-FR03-07, TC-FR03-08, TC-FR03-09 |
| FR-03.03 | TC-FR03-05, TC-FR03-07 |
| FR-03.04 | API-10 |
| FR-04.01 | TC-UI-003, API-03 |
| FR-04.02 | API-04, API-05 |
| FR-04.03 | API-05, UI-05 |
| FR-04.04 | TC-DA-026, TC-DA-027, TC-DA-028, TC-DA-029, TC-DA-031 |
| FR-05.01 | API-14 |
| FR-05.02 | TC-FR05-01 |
| FR-05.03 | TC-FR05-02, TC-FR05-04 |
| FR-05.04 | TC-FR05-06, TC-FR05-09, API-13 |
| FR-05.05 | TC-FR05-03, TC-FR05-05, TC-FR05-07, TC-FR05-08, TC-FR05-10, TC-FR05-11 |
| FR-05.06 | TC-FR05-09, API-13, BS-02 |
| FR-05.07 | TC-FR05-12 |
| NFR-01 | BS-04 |
| NFR-02 | test_team_login_gate |
| NFR-03 | TC-UI-010 |
| NFR-04 | TC-UI-006, TC-UI-007, TC-UI-010, TC-UI-011, TC-UI-012 |
| NFR-05 | BS-03 |
| NFR-06 | GQ-01, GQ-02, GQ-03, GQ-04, GQ-05, GQ-06, GQ-07, GQ-08, GQ-09, GQ-10, GQ-11 |

## Truy vết ngược 68 ca đã nhận

| Mã ca | Nội dung | Mã trong SRS 1.2 |
|---|---|---|
| TC-DA-001 | Câu hỏi – Rỗng | VAL-01, VAL-05, FR-01.08 |
| TC-DA-002 | Câu hỏi – Biên dưới | VAL-01, FR-01.01, FR-01.08 |
| TC-DA-003 | Câu hỏi – Trên biên dưới | VAL-01, FR-01.01, FR-01.08 |
| TC-DA-004 | Câu hỏi – Dưới biên trên | VAL-01, FR-01.01, FR-01.08 |
| TC-DA-005 | Câu hỏi – Biên trên | VAL-01, FR-01.01, FR-01.08 |
| TC-DA-006 | Câu hỏi – Vượt biên trên | VAL-01, VAL-05, FR-01.08 |
| TC-DA-007 | Câu hỏi – Chỉ có khoảng trắng | VAL-01, VAL-05, FR-01.08 |
| TC-DA-008 | Câu hỏi – Trim hai đầu, giữ khoảng trắng giữa | VAL-01, FR-01.01, FR-01.08 |
| TC-DA-009 | Câu hỏi – Thiếu giá trị | VAL-01, VAL-05, FR-01.08 |
| TC-DA-010 | Câu hỏi – Kiểu số | VAL-01, VAL-05, FR-01.08 |
| TC-DA-011 | Câu hỏi – Emoji ở vị trí 500 | VAL-01, FR-01.01, FR-01.08 |
| TC-DA-012 | Câu hỏi – Dấu tổ hợp làm độ dài thành 501 | VAL-01, VAL-05, FR-01.08 |
| TC-DA-013 | Câu hỏi – Thừa trường JSON | VAL-01, VAL-05, FR-01.08 |
| TC-DA-014 | Mã ngành – 6 chữ số | VAL-02, VAL-05, FR-02.02 |
| TC-DA-015 | Mã ngành – 7 chữ số | VAL-02, FR-02.01 |
| TC-DA-016 | Mã ngành – 8 chữ số | VAL-02, VAL-05, FR-02.02 |
| TC-DA-017 | Mã ngành – Đúng mẫu, chưa có | VAL-02, FR-02.02 |
| TC-DA-018 | Mã ngành – Chứa chữ cái | VAL-02, VAL-05, FR-02.02 |
| TC-DA-019 | Mã ngành – Chữ số toàn chiều rộng | VAL-02, VAL-05, FR-02.02 |
| TC-DA-020 | Mã ngành – Khoảng trắng cuối | VAL-02, VAL-05, FR-02.02 |
| TC-DA-021 | Mã ngành – Mã có hậu tố | VAL-02, VAL-05, FR-02.02, FR-02.03 |
| TC-DA-022 | Mã ngành – Sai năm | VAL-03, VAL-05, FR-02.02 |
| TC-DA-023 | Mã ngành – JSON kiểu số | VAL-02, VAL-05, FR-03.02 |
| TC-DA-024 | Mã ngành – JSON rỗng | VAL-02, VAL-05, FR-03.02 |
| TC-DA-025 | Giới hạn lịch sử – -1 | VAL-04, VAL-05, FR-01.08 |
| TC-DA-026 | Giới hạn lịch sử – 0 | VAL-04, FR-01.08, FR-04.04 |
| TC-DA-027 | Giới hạn lịch sử – 1 | VAL-04, FR-01.08, FR-04.04 |
| TC-DA-028 | Giới hạn lịch sử – 9 | VAL-04, FR-01.08, FR-04.04 |
| TC-DA-029 | Giới hạn lịch sử – 10 | VAL-04, FR-01.08, FR-04.04 |
| TC-DA-030 | Giới hạn lịch sử – 11 | VAL-04, VAL-05, FR-01.08 |
| TC-DA-031 | Giới hạn lịch sử – Mặc định | VAL-04, FR-01.08, FR-04.04 |
| TC-DA-032 | Giới hạn lịch sử – true | VAL-04, VAL-05, FR-01.08 |
| TC-DA-033 | Giới hạn lịch sử – "5" | VAL-04, VAL-05, FR-01.08 |
| TC-DA-034 | Giới hạn lịch sử – 2.5 | VAL-04, VAL-05, FR-01.08 |
| TC-DA-035 | Giới hạn lịch sử – null | VAL-04, VAL-05, FR-01.08 |
| TC-UI-001 | Hiển thị gợi ý câu hỏi | Chờ chốt tiêu chí FR-01 |
| TC-UI-002 | Chọn gợi ý câu hỏi | Chờ chốt tiêu chí FR-01 |
| TC-UI-003 | Gửi tin bằng nút Gửi | FR-01.08, FR-04.01 |
| TC-UI-004 | Gửi tin bằng Enter | FR-01.08 |
| TC-UI-005 | Shift+Enter xuống dòng | Chờ chốt tiêu chí FR-01 |
| TC-UI-006 | Hiển thị trạng thái chờ | NFR-04 |
| TC-UI-007 | Ngăn gửi tin lặp | NFR-04 |
| TC-UI-008 | Hiển thị nội dung chat | FR-01.08 |
| TC-UI-009 | Hiển thị nguồn tham khảo | FR-01.03 |
| TC-UI-010 | Xử lý lỗi dịch vụ | FR-01.07, NFR-03, NFR-04 |
| TC-UI-011 | Gửi lại sau khi lỗi | FR-01.08, NFR-04 |
| TC-UI-012 | Hiển thị HTML an toàn | NFR-04 |
| TC-FR03-01 | Lưu ngành hợp lệ vào danh sách rỗng | FR-03.01 |
| TC-FR03-02 | Lưu ngành thứ 5 (biên 4 → 5) | FR-03.01 |
| TC-FR03-03 | Từ chối lưu ngành thứ 6 khi đã đủ 5 | FR-03.02 |
| TC-FR03-04 | Từ chối lưu trùng khi danh sách còn chỗ | FR-03.02 |
| TC-FR03-05 | Lưu trùng khi danh sách đã đủ 5 | FR-03.02, FR-03.03 |
| TC-FR03-06 | Từ chối mã đúng định dạng nhưng không có trong danh mục | FR-03.02 |
| TC-FR03-07 | Mã không tồn tại khi danh sách đã đủ 5 | FR-03.02, FR-03.03 |
| TC-FR03-08 | Từ chối mã sai độ dài (6 và 8 chữ số) | VAL-02, FR-03.02 |
| TC-FR03-09 | Từ chối mã chương trình chữ-số 7140202SN | FR-02.03, FR-03.02 |
| TC-FR05-01 | [Bắt đầu] → Nháp: tải tài liệu lên | FR-05.02 |
| TC-FR05-02 | Nháp: verify với confirmed=false bị từ chối | FR-05.03 |
| TC-FR05-03 | Nháp → Đang dùng (bỏ qua kiểm tra) bị từ chối | FR-05.05 |
| TC-FR05-04 | Nháp → Đã kiểm tra (verify, confirmed=true) | FR-05.03 |
| TC-FR05-05 | Đã kiểm tra → verify lần 2 bị từ chối | FR-05.05 |
| TC-FR05-06 | Đã kiểm tra → Đang dùng (activate) | FR-05.04 |
| TC-FR05-07 | Đang dùng → verify bị từ chối | FR-05.05 |
| TC-FR05-08 | Đang dùng → activate lần 2 bị từ chối | FR-05.05 |
| TC-FR05-09 | Đang dùng → Đã thay thế khi kích hoạt bản mới | FR-05.04, FR-05.06 |
| TC-FR05-10 | Đã thay thế → verify bị từ chối | FR-05.05 |
| TC-FR05-11 | Đã thay thế → Đang dùng (khôi phục bản cũ) bị từ chối | FR-05.05 |
| TC-FR05-12 | Không có tài liệu Đang dùng khi chưa qua Nháp → Đã kiểm tra | FR-05.07 |

## Cập nhật bàn giao 18/12/2026

Đã nhập bộ GQ-34…43 vòng 2 của Lâm tại 380e49c, 30 lượt. RTM và TongKet trong Excel dùng dữ liệu cập nhật. Ba ca UI vẫn gắn chức năng FR-01 và chờ chốt tiêu chí chi tiết. Đã ghi một lượt TC-DA-001 do Đức Anh lưu vào Q–T của Excel. Còn thiếu 13 TC-SESSION và 66 lượt GQ-12…33.

Một số quy tắc trong SRS 1.2 là quyết định bản làm việc. Hồ sơ này không tạo xác nhận nhóm đã ký duyệt các điểm làm rõ. File Doi_soat.json có danh sách và liên kết theo mã.
