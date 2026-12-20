# Nguồn bộ đề – Vòng 2 (GQ-34…GQ-43)

- Bộ câu hỏi và rubric lấy **nguyên văn, chỉ đọc** từ PR #27 (`feat/golden-questions-baochau`, commit `d708e2db393b0976fa180d250385cb6956ae52fd`, Bảo Châu, 13/12/2026). PR #27 **không** được merge hay chỉnh sửa.
- `questions_PR27_d708e2d.csv` = bản sao byte-exact của `docs/golden_questions.csv` tại commit đó; `rubric_PR27_d708e2d.md` = bản sao `docs/golden_rubric.md`. SHA-256 ghi trong `meta.json`/báo cáo.
- Đối chiếu: GQ-34…GQ-43 trong PR #27 trùng 100 % (7/7 cột, 0 khác biệt) với `docs/golden_questions.csv` trên nhánh `Lam-Chau` (commit `caa2548`).
- Lý do chạy vòng 2: vòng 1 (15/12, `b077824`) chạy trước khi nhánh nhận bộ đề từ `main`; vòng 2 chạy sau khi bộ đề đã chốt, có nguồn đề truy vết được.
- Script chạy: `run_golden_ai.py` lấy nguyên văn từ commit `b077824` (`scripts/run_golden_ai.py`), vì commit `d50fee5` đã revert vòng 1 và xóa script khỏi nhánh.
