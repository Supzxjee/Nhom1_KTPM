# Hồ sơ hộp trắng và unit test — issue #4

Đức Anh nhận làm bổ sung phần Thảo. Codex phân tích và thực thi. Đức Anh đã duyệt đăng hồ sơ lên GitHub.

- 103 unit test Pass, gồm 40 ca có sẵn và 63 ca bổ sung.
- Hàm validate_query đạt 21/21 câu lệnh và 20/20 nhánh (100%).
- CFG chính có 22 nút, 31 cạnh, V(G)=11 bằng hai cách. Có 11 đường thực thi độc lập kèm dữ liệu và Expected.
- MC/DC có 10 cặp khả thi đạt. Một điều kiện không thể có cặp unique-cause vì ràng buộc kiểu/giá trị năm, đã phân tích cụ thể.
- Có thêm CFG short-circuit V(G)=17 và phân tích đường bất khả thi. Hàm không có vòng lặp.

Mở `Xem_truoc.html` để đọc gọn. `HopTrang_validate_query.md` là hồ sơ chi tiết. `coverage_html/index.html` là báo cáo coverage gốc. `UnitTest.csv` có 63 ca bổ sung, `pytest_results.xml` có kết quả 103 test.

Mã nguồn cố định tại e6ea4efda72e2b1ef8c6422a2c24be72a2883bd1. Mã ứng dụng và test cũ giữ nguyên byte so với commit này. Expected được lưu trước lượt pytest. Dữ liệu và probe chẩn đoán được ghi riêng, không tính probe thành unit test mới.

Hướng dẫn chạy lại ở mục 8 của hồ sơ chi tiết. Mở bản sao thư mục để chạy lại, giữ log cũ khi xuất báo cáo mới. Script `PhanTich/analyse4.py` phân tích AST/CFG và MC/DC trong môi trường Python có pytest/coverage, nhận `--root` để chọn bộ hồ sơ.

Các tệp báo cáo, dữ liệu và bản xem trước giữ nguyên bản đã duyệt. Trạng thái “chưa đăng/chờ review” trong các bản chụp đó được ghi tại thời điểm chuẩn bị. README này cập nhật trạng thái xuất bản. SHA256.txt đối chiếu các tệp trong thư mục đã đăng.

Tệp conftest.py ở cấp hồ sơ ngăn bộ test minh chứng được thu thập nhầm vào CI của ứng dụng. Các lệnh chạy lại từ source/ trong báo cáo vẫn dùng được.
