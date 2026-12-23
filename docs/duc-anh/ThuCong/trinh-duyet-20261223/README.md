# Lượt chạy bằng trình duyệt ngày 23/12/2026

47 ca TC-DA-002…035 và TC-SESSION-001…013. Phụ trách: Lê Đức Anh. **Người/công cụ thực thi: Claude điều khiển Google Chrome qua Playwright**, không phải lượt người bấm tay.

- Môi trường: uvicorn cục bộ, SQLite tạm, LLM mock, nguồn QA, đúng tiền điều kiện của ca. Không chạy trên hcmuehub.online.
- TC-DA gửi qua Swagger UI (`/docs`), ảnh là màn hình thật. Ca chat thành công có thêm ảnh giao diện chat.
- TC-SESSION gửi yêu cầu từ trang trong trình duyệt. Ảnh `_bang-http.png` là bảng script kết xuất từ yêu cầu và phản hồi thật; các ảnh còn lại là giao diện ứng dụng.
- Số lần gọi mô hình và lịch sử gửi đi được ghi tại hàm `answer` của máy chủ thử.

Lượt chạy đầu báo TC-DA-013 sai do script so tên trường quá chặt: API trả `body.extra`, vẫn nêu đúng trường `extra`. Đã sửa phép so và chạy lại toàn bộ.

[Kết quả](KetQua_TrinhDuyet.csv) · [Môi trường](moi_truong.json) · `anh/` · `log/`

## Tự chạy lại trên Windows

Mở PowerShell tại thư mục gốc của repo, máy có Google Chrome và mạng.

```powershell
.\.venv\Scripts\python.exe -m pip install playwright
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe docs\duc-anh\ThuCong\trinh-duyet-20261223\chay_trinh_duyet.py --root . --nguoi-chay "Lê Đức Anh" --out docs\duc-anh\ThuCong\trinh-duyet-tu-chay
```

`--nguoi-chay` ghi đúng người gõ lệnh. Kết quả nằm trong thư mục `--out`, không ghi đè lượt này.
