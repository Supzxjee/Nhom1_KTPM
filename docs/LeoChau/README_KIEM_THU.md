# Kiểm thử lưu ngành quan tâm (FR-03) và trạng thái tài liệu (FR-05)

Người thực hiện: Châu Kiến Lâm (nhánh `LeoChau`) · Ngày chạy: 14/12/2026 · Bản kiểm thử: `main` @ `24f3a0e` (v0.7.0)

Kết quả: **21 ca đã chạy – 20 Pass, 1 Fail, 0 Blocked.** Thêm 1 ca khám phá (ngoài 21 ca) bị Fail. Phát hiện **2 lỗi Major** (BUG-01, BUG-02). Không sửa mã nguồn ứng dụng.

Chi tiết từng ca (dữ liệu, bước, Expected, Actual, trạng thái) nằm ở sheet **TestCase** của `docs/HoSoKiemThu_Nhom01.xlsx`. Lỗi ở sheet **BaoCaoLoi**, truy vết ở sheet **RTM**, số liệu ở sheet **TongKet**.

## 1. FR-03 – Bảng quyết định lưu ngành quan tâm

Thao tác: `POST /api/sessions/{sid}/favorites` với body `{"major_code": "..."}`.

Điều kiện:
- **C1** Mã ngành có tồn tại trong danh mục SPS 2026 không? Mã phải là 7 chữ số ASCII; mã sai định dạng được coi là C1 = N.
- **C2** Ngành đã được lưu trong phiên chưa?
- **C3** Danh sách đã đủ giới hạn 5 ngành chưa?

### 1.1 Bảng đầy đủ (2³ = 8 tổ hợp)

| Luật | C1 tồn tại | C2 đã lưu | C3 đủ 5 | Hành động mong đợi | Ca kiểm thử |
|---|---|---|---|---|---|
| R1 | Y | N | N | Lưu → 200 `{added, count+1}` | TC-FR03-01, 02 |
| R2 | Y | N | Y | Từ chối → 409 `FAVORITES_FULL` | TC-FR03-03 |
| R3 | Y | Y | N | Từ chối → 409 `DUPLICATE_FAVORITE` | TC-FR03-04 |
| R4 | Y | Y | Y | Từ chối → 409 `DUPLICATE_FAVORITE` | TC-FR03-05 |
| R5 | N | N | N | Từ chối → 404 `MAJOR_NOT_FOUND` (422 `INVALID_MAJOR_CODE` nếu sai định dạng) | TC-FR03-06, 08, 09 |
| R6 | N | N | Y | Từ chối → 404 `MAJOR_NOT_FOUND` | TC-FR03-07 |
| R7 | N | Y | N | Không thể xảy ra | – |
| R8 | N | Y | Y | Không thể xảy ra | – |

R7 và R8 không thể xảy ra: mã không tồn tại thì không thể đã được lưu, vì hệ thống không cho lưu mã đó.

### 1.2 Bảng rút gọn (dùng để thiết kế ca)

| | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| C1 tồn tại | N | Y | Y | Y |
| C2 đã lưu | – | Y | N | N |
| C3 đủ 5 | – | – | Y | N |
| Kết quả | 404/422 | 409 trùng | 409 đầy | 200 lưu |

**Giải thích ngắn:** Thứ tự xét điều kiện là định dạng (422) → tồn tại (404) → trùng (409) → đầy (409). Vì vậy ở R4 (vừa trùng vừa đầy) hệ thống báo trùng, còn ở R6 (mã sai và danh sách đầy) hệ thống báo 404. SRS chưa nêu thứ tự ưu tiên khi nhiều điều kiện cùng sai, nên nhóm cần chốt thứ tự này. Trong lúc chờ, TC-FR03-05 và 07 dùng thứ tự hiện tại làm Expected.

9 ca phủ 4 nhóm tình huống được giao: **lưu đúng** (01, 02 – biên 4→5), **mã không hợp lệ** (06, 07 – không tồn tại; 08 – sai độ dài 6/8 số; 09 – mã chữ-số 7140202SN), **lưu trùng** (04, 05) và **vượt giới hạn** (03; 05 và 07 kết hợp với trạng thái đầy).

## 2. FR-05 – Sơ đồ trạng thái tài liệu

![Sơ đồ trạng thái FR-05](so-do-trang-thai-FR05.png)

(Nguồn sơ đồ: `so-do-trang-thai-FR05.dot`, có bản `.svg`.)

| Trạng thái hiện tại | upload | verify `confirmed=true` | verify `confirmed=false` | activate | Ca kiểm thử |
|---|---|---|---|---|---|
| [Bắt đầu] | → **Nháp** (201) | – | – | – (không được có đường tắt) | 01, 12 |
| Nháp | | → **Đã kiểm tra** (200) | 422, giữ Nháp | 409 | 04, 02, 03 |
| Đã kiểm tra | | 409 | | → **Đang dùng** (200) | 05, 06 |
| Đang dùng | | 409 | | 409; kích hoạt bản khác → **Đã thay thế** | 07, 08, 09 |
| Đã thay thế | | 409 | | 409 (trạng thái cuối) | 10, 11 |

**Giải thích ngắn:** Có 4 chuyển hợp lệ: T0 tải lên → Nháp, T1 verify có xác nhận → Đã kiểm tra, T2 activate → Đang dùng, T3 Đang dùng → Đã thay thế khi một bản khác được kích hoạt. Mọi chuyển khác phải bị từ chối với `409 INVALID_STATE`, riêng guard `confirmed=false` trả 422. Bất biến cần giữ là mỗi dataset có **tối đa 1 bản Đang dùng**. API không có endpoint xem trạng thái, nên tester đọc thêm bảng `document_versions` trong SQLite để kiểm tra trạng thái (kiểm thử hộp xám).

12 ca gồm 4 ca chuyển hợp lệ (01, 04, 06, 09) và 8 ca bị từ chối (02 bị guard chặn; 03, 05, 07, 08, 10, 11, 12). TC-FR05-12 kiểm tra rằng không tồn tại đường tắt từ [Bắt đầu] vào Đang dùng. Ca này **Fail** (BUG-02, đường chấm cam trên sơ đồ).

## 3. Kết quả chạy

| Mã ca | Tên | Luật / chuyển | Trạng thái |
|---|---|---|---|
| TC-FR03-01 | Lưu ngành hợp lệ vào danh sách rỗng | Luật R1 (C1=Y, C2=N, C3=N) | Pass |
| TC-FR03-02 | Lưu ngành thứ 5 (biên 4 → 5) | Luật R1 (C1=Y, C2=N, C3=N) | Pass |
| TC-FR03-03 | Từ chối lưu ngành thứ 6 khi đã đủ 5 | Luật R2 (C1=Y, C2=N, C3=Y) | Pass |
| TC-FR03-04 | Từ chối lưu trùng khi danh sách còn chỗ | Luật R3 (C1=Y, C2=Y, C3=N) | Pass |
| TC-FR03-05 | Lưu trùng khi danh sách đã đủ 5 | Luật R4 (C1=Y, C2=Y, C3=Y) | Pass |
| TC-FR03-06 | Từ chối mã đúng định dạng nhưng không có trong danh mục | Luật R5 (C1=N, C3=N) | Pass |
| TC-FR03-07 | Mã không tồn tại khi danh sách đã đủ 5 | Luật R6 (C1=N, C3=Y) | Pass |
| TC-FR03-08 | Từ chối mã sai độ dài (6 và 8 chữ số) | C1 = N do sai định dạng (BVA quanh độ dài 7) | Pass |
| TC-FR03-09 | Từ chối mã chương trình chữ-số 7140202SN | C1 = N theo SRS (mã tra cứu 7 chữ số ASCII) | Pass |
| TC-FR05-01 | [Bắt đầu] → Nháp: tải tài liệu lên | Chuyển hợp lệ T0 | Pass |
| TC-FR05-02 | Nháp: verify với confirmed=false bị từ chối | Guard của T1 (bị từ chối) | Pass |
| TC-FR05-03 | Nháp → Đang dùng (bỏ qua kiểm tra) bị từ chối | Chuyển bị từ chối | Pass |
| TC-FR05-04 | Nháp → Đã kiểm tra (verify, confirmed=true) | Chuyển hợp lệ T1 | Pass |
| TC-FR05-05 | Đã kiểm tra → verify lần 2 bị từ chối | Chuyển bị từ chối | Pass |
| TC-FR05-06 | Đã kiểm tra → Đang dùng (activate) | Chuyển hợp lệ T2 | Pass |
| TC-FR05-07 | Đang dùng → verify bị từ chối | Chuyển bị từ chối | Pass |
| TC-FR05-08 | Đang dùng → activate lần 2 bị từ chối | Chuyển bị từ chối | Pass |
| TC-FR05-09 | Đang dùng → Đã thay thế khi kích hoạt bản mới | Chuyển hợp lệ T3 | Pass |
| TC-FR05-10 | Đã thay thế → verify bị từ chối | Chuyển bị từ chối | Pass |
| TC-FR05-11 | Đã thay thế → Đang dùng (khôi phục bản cũ) bị từ chối | Chuyển bị từ chối | Pass |
| TC-FR05-12 | Không có tài liệu Đang dùng khi chưa qua Nháp → Đã kiểm tra | Chuyển bị từ chối ([Bắt đầu] → Đang dùng) | Fail |
| TC-FR03-EX01 *(khám phá)* | Gửi đồng thời 12 yêu cầu lưu vào cùng một phiên | R2 dưới tải đồng thời | Fail |

| Kỹ thuật | Số ca | Pass | Fail | Blocked |
|---|---|---|---|---|
| Bảng quyết định (FR-03) | 9 | 9 | 0 | 0 |
| Chuyển trạng thái (FR-05) | 12 | 11 | 1 | 0 |
| **Tổng** | **21** | **20** | **1** | **0** |

## 4. Lỗi phát hiện

| Mã | Tóm tắt | Ca | Severity / Priority | Issue |
|---|---|---|---|---|
| BUG-01 | Lưu ngành đồng thời vượt giới hạn 5 ngành (9/20 phiên thử lưu được 6–11 ngành; giao diện hiện "Đã lưu (9/5)") | TC-FR03-EX01 | Major / High | [#28](https://github.com/Supzxjee/Nhom1_KTPM/issues/28) · [nội dung](issues/BUG-01.md) |
| BUG-02 | Khi khởi động, server tự tạo `DV-SEED-HCMUE_SP` ở trạng thái `active`, bỏ qua Nháp → Đã kiểm tra. Chat trả 200 thay vì 503 `NO_ACTIVE_DOCUMENT` | TC-FR05-12 | Major / Medium | [#29](https://github.com/Supzxjee/Nhom1_KTPM/issues/29) · [nội dung](issues/BUG-02.md) |

Ghi chú khác (chưa xếp là lỗi, cần nhóm chốt với SRS): thứ tự ưu tiên lỗi ở R4/R6; lưu thành công trả `200` thay vì `201`.

## 5. Minh chứng

- `evidence/TC-*.txt`: toàn bộ request/response HTTP thực tế và truy vấn DB của từng ca. `evidence/TC-*.png` là ảnh chụp các log đó.
- `evidence/screenshots/`: ảnh chụp giao diện web thật cho 2 lỗi (`BUG_UI_da_luu_vuot_5.png`, `BUG_GET_favorites.png`, `BUG_UI_chat_dung_tai_lieu_seed.png`).

## 6. Chạy lại

1. Từ thư mục gốc repo, chạy server sạch theo `scripts/start_server_qa.ps1`: DB rỗng, `AUTO_SEED=0`, `LLM_MODE=mock`, `ADMIN_TOKEN=qa-admin-token`, cổng 8765.
2. Chạy `python docs/LeoChau/scripts/runner.py` (đặt `QA_DB` trùng `DB_PATH` của server) để chạy TC-FR03-01…09 và TC-FR05-01…11.
3. TC-FR05-12: khởi động server thứ hai với DB mới và không đặt `AUTO_SEED`, rồi làm theo các bước trong sheet TestCase.
4. BUG-01: chạy `python docs/LeoChau/scripts/race.py 20`.
