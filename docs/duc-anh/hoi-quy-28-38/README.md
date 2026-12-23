# Sửa lỗi, kiểm thử xác nhận và hồi quy cho #28, #38

Ngày chạy: 23/12/2026. Phụ trách: Lê Đức Anh. Công cụ hỗ trợ viết bản sửa, test và chạy: Claude. Môi trường: Python 3.13.18, LLM mock, DB tạm, Chrome.

| Lỗi | Nguyên nhân | Cách sửa (`app/main.py`) |
|---|---|---|
| #28 | Đếm rồi mới ghi, không khóa giữa hai bước | `BEGIN IMMEDIATE` trước khi đếm trong `add_favorite` |
| #38 | So câu fallback từng ký tự nên lọt khi có xuống dòng | Chuẩn hóa khoảng trắng trước khi so |

## Kết quả

Cùng bộ 179 ca trên `main` 051eb8f và bản sửa: 73 test có sẵn, 37 test tự động API/UI của Kiến Lâm, 63 test hộp trắng, 6 test xác nhận mới (`tests/test_fix_28_38.py`).

| | Trước sửa | Sau sửa |
|---|---:|---:|
| Pass | 174 | 178 |
| Fail (tái hiện #28, #38) | 4 | 0 |
| XFAIL (API-12, #28) | 1 | 0 |
| XPASS (API-12, #28) | 0 | 1 |

Không có ca nào từ đạt thành không đạt. API-12 giờ đã qua, nên cần bỏ dấu `xfail` khi gộp nhánh của Kiến Lâm.

Giới hạn: #38 được xác nhận bằng mô hình thay thế trả cố định, chưa chạy lại với Gemini thật.
