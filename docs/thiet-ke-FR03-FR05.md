# Thiết kế ca kiểm thử hộp đen: FR-03 (Bảng quyết định) & FR-05 (Chuyển trạng thái)

Căn cứ: `app/main.py` (`add_favorite`, `verify_document`, `activate_document`). Test case nằm ở sheet `TestCase` (TC-FR03-01…09, TC-FR05-01…12).

## 1. FR-03 – Lưu ngành quan tâm

Điều kiện: **C1** Mã ngành tồn tại? · **C2** Chưa lưu? · **C3** Số lượng < 5?

### 1.1 Bảng đầy đủ 8 quy tắc

| Quy tắc | C1 | C2 | C3 | Hành động | Test case |
|---|---|---|---|---|---|
| R1 | Y | Y | Y | Lưu, 200 | TC-FR03-01, 02, 08 |
| R2 | Y | Y | N | 409 `FAVORITES_FULL` | TC-FR03-03 |
| R3 | Y | N | Y | 409 `DUPLICATE_FAVORITE` | TC-FR03-04 |
| R4 | Y | N | N | 409 `DUPLICATE_FAVORITE` | TC-FR03-05 |
| R5 | N | Y | Y | 404 `MAJOR_NOT_FOUND` | TC-FR03-06 |
| R6 | N | Y | N | 404 `MAJOR_NOT_FOUND` | TC-FR03-07 |
| R7 | N | N | Y | Không thể xảy ra | – |
| R8 | N | N | N | Không thể xảy ra | – |

R7, R8 là tổ hợp bất khả thi: mã không tồn tại thì không thể đã được lưu.

### 1.2 Bảng rút gọn

| | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| C1 Tồn tại? | N | Y | Y | Y |
| C2 Chưa lưu? | – | N | Y | Y |
| C3 < 5? | – | – | N | Y |
| Hành động | 404 | 409 trùng | 409 đầy | Lưu 200 |
| Gộp từ | R5–R8 | R3, R4 | R2 | R1 |

### 1.3 Điểm cần đối chiếu với đặc tả
- R4 (vừa trùng vừa đầy): code trả `DUPLICATE_FAVORITE` vì kiểm tra trùng trước kiểm tra đầy. Nếu đặc tả không nêu thứ tự, nhóm cần chốt.
- Thứ tự kiểm tra thực tế: định dạng (422) → phiên (404) → tồn tại (404) → trùng (409) → đầy (409).
- Mã `7140202SN` có trong CSV nhưng `major_code_7` rỗng nên API trả 422 (TC-FR03-09).

## 2. FR-05 – Vòng đời tài liệu

Trạng thái: **Nháp** (`draft`) → **Đã kiểm tra** (`verified`) → **Đang dùng** (`active`) → **Đã thay thế** (`replaced`).

```
[Bắt đầu] --upload--> Nháp --verify(confirmed=true)--> Đã kiểm tra --activate--> Đang dùng --(activate bản khác)--> Đã thay thế
```

### 2.1 Bảng chuyển trạng thái (4 trạng thái × 2 sự kiện)

| Trạng thái hiện tại | verify | activate | Test case |
|---|---|---|---|
| Nháp | → Đã kiểm tra | 409 | 02, 05 |
| Đã kiểm tra | 409 | → Đang dùng | 06, 03 |
| Đang dùng | 409 | 409 | 07, 08 |
| Đã thay thế | 409 | 409 | 09, 10 |

Ngoài bảng: TC-FR05-01 (tạo → Nháp), TC-FR05-04 (Đang dùng → Đã thay thế khi kích hoạt bản khác), TC-FR05-11 (guard `confirmed=false` → 422), TC-FR05-12 (404 không tồn tại).

## 3. Lưu ý khi chạy
- Chưa chạy được ứng dụng trong môi trường soạn (thiếu fastapi, không có mạng), nên kết quả mong đợi suy ra từ code và test hiện có (`tests/test_api.py`). Cột Trạng thái đang để `Not Run`.
- Chạy với `AUTO_SEED=0` để DB sạch, `ADMIN_TOKEN=test-admin-token`.
