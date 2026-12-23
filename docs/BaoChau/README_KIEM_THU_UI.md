# Báo cáo kiểm thử giao diện Chat & Xử lý lỗi (TC-UI-001 → TC-UI-012)

- **Người thực hiện:** Võ Trần Bảo Châu (`@vtbc0906`)
- **Nhánh:** `feat/chat-ui-testing-baochau` (dựa trên `main` @ `24f3a0e`)
- **Ngày thực hiện:** 15/12/2026
- **Hồ sơ Excel:** [`docs/HoSoKiemThu_Nhom01.xlsx`](../HoSoKiemThu_Nhom01.xlsx)

## 1. Môi trường thực nghiệm

- **Trình duyệt:** Microsoft Edge `159.0.4402.55` (`HeadlessChrome/159.0.0.0 Edg/159.0.0.0`)
- **Kích thước màn hình (Viewport):** `1366 × 800`
- **Hệ điều hành:** Windows 10/11 x64
- **Ứng dụng:** FastAPI + `app/index.html` chạy cục bộ trên `http://127.0.0.1:8781` (không chỉnh sửa mã nguồn ứng dụng)
- **Tài liệu nguồn:** `data/HCMUE_SPS_2026.txt` (auto-seed `DV-SEED-HCMUE_SP`, `source_id = HCMUE-SPS-2026`)
- **Cấu hình LLM khi chạy:** `LLM_MODE=compatible` kết nối máy chủ stub cục bộ (`http://127.0.0.1:8798/v1/chat/completions`) để kiểm soát chính xác độ trễ (~2.5s cho TC-UI-006, TC-UI-007), lỗi HTTP 503 (TC-UI-010) và phản hồi chứa payload HTML/XSS (TC-UI-012).

## 2. Tổng hợp kết quả

| Chỉ số | Số lượng |
|---|---|
| **Tổng số ca kiểm thử** | **12** |
| **Pass** | **12** |
| **Fail** | **0** |
| **Blocked** | **0** |
| **Not Run** | **0** |
| **Tỷ lệ đạt** | **100%** |

- **Lỗi phát hiện mới:** Không có (0 lỗi; sheet `BaoCaoLoi` không phát sinh bản ghi mới, không cần tạo GitHub Issue mới).

## 3. Chi tiết kết quả và minh chứng

| Mã ca | Tên ca kiểm thử | Mã YC | Kết quả | Minh chứng |
|---|---|---|---|---|
| TC-UI-001 | Hiển thị gợi ý câu hỏi | FR-01 | Pass | [TC-UI-001.png](evidence/TC-UI-001.png) |
| TC-UI-002 | Chọn gợi ý câu hỏi | FR-01 | Pass | [TC-UI-002.png](evidence/TC-UI-002.png) |
| TC-UI-003 | Gửi tin bằng nút Gửi | FR-01, FR-04 | Pass | [TC-UI-003.png](evidence/TC-UI-003.png) |
| TC-UI-004 | Gửi tin bằng Enter | FR-01 | Pass | [TC-UI-004.png](evidence/TC-UI-004.png) |
| TC-UI-005 | Shift+Enter xuống dòng | FR-01 | Pass | [TC-UI-005.png](evidence/TC-UI-005.png) |
| TC-UI-006 | Hiển thị trạng thái chờ | FR-01 | Pass | [TC-UI-006_loading.png](evidence/TC-UI-006_loading.png), [TC-UI-006_done.png](evidence/TC-UI-006_done.png) |
| TC-UI-007 | Ngăn gửi tin lặp | FR-01 | Pass | [TC-UI-007.png](evidence/TC-UI-007.png) |
| TC-UI-008 | Hiển thị nội dung chat | FR-01, FR-04 | Pass | [TC-UI-008.png](evidence/TC-UI-008.png) |
| TC-UI-009 | Hiển thị nguồn tham khảo | FR-01 | Pass | [TC-UI-009.png](evidence/TC-UI-009.png), [TC-UI-009_fallback.png](evidence/TC-UI-009_fallback.png) |
| TC-UI-010 | Xử lý lỗi dịch vụ | FR-01 | Pass | [TC-UI-010.png](evidence/TC-UI-010.png) |
| TC-UI-011 | Gửi lại sau khi lỗi | FR-01 | Pass | [TC-UI-011.png](evidence/TC-UI-011.png) |
| TC-UI-012 | Hiển thị HTML an toàn | FR-01 (An toàn HTML) | Pass | [TC-UI-012.png](evidence/TC-UI-012.png) |

Dữ liệu DOM/API thu thập tự động cho 12 ca được lưu tại [`evidence/execution_results.json`](evidence/execution_results.json).

## 4. Ghi chú truy vết yêu cầu (RTM)

- Tài liệu đặc tả SRS v1.1 bản đầy đủ không nằm trong repository; mã yêu cầu `FR-01` và `FR-04` được đối chiếu theo `docs/ke-hoach-kiem-thu-nhap.md`, `.github/ISSUE_TEMPLATE/bug_report.md`, `app/main.py` và `app/index.html`.
- Với `TC-UI-012` (Hiển thị HTML an toàn / chống XSS), không tự bịa mã NFR chưa có trong tài liệu lưu tại repo, mà ghi nhận trực tiếp dưới `FR-01` (hiển thị câu trả lời an toàn).
