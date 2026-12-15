# Lần chạy hỏng 15/12/2026 20:14 – KHÔNG tính là lượt AI

Server trả `401 TEAM_LOGIN_REQUIRED` cho mọi lượt vì người chạy nhập sai tài khoản nhóm (sai chữ hoa/thường), nên không có câu hỏi nào đến được chatbot. Nhật ký được giữ lại để minh bạch, theo quy tắc không xóa lượt lỗi khỏi nhật ký. Sau lần này, script `run_golden_ai.py` được sửa để kiểm tra đăng nhập trước và dừng ngay nếu sai.

Lần chạy hợp lệ: `../2026-12-15_2015_GQ-34_GQ-43/BANG_CHAM.md`.
