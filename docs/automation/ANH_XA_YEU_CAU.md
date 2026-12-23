# Ánh xạ kịch bản tự động UI/API ↔ yêu cầu

Người thực hiện: Châu Kiến Lâm · Issue #24 · Lần chạy: 14/12/2026, nhánh `Lam-Chau` (mã ứng dụng = `main` @ `24f3a0e`, v0.7.0)

## Mã yêu cầu dùng trong bảng

| Mã | Nội dung | Ghi chú |
|---|---|---|
| FR-01 | Hỏi đáp theo tài liệu đang dùng, có dẫn nguồn; câu hỏi 1–500 ký tự, `history_limit` 0–10 | |
| FR-02 | Tra cứu ngành theo mã 7 chữ số và năm 2026 | |
| FR-03 | Lưu/xóa ngành quan tâm theo phiên, tối đa 5, không trùng | |
| FR-04 | Tạo phiên, xem/xóa lịch sử hội thoại, tách dữ liệu theo phiên | |
| FR-05 | Vòng đời tài liệu Nháp → Đã kiểm tra → Đang dùng → Đã thay thế | |
| NFR-SEC | API quản trị yêu cầu `X-Admin-Token` | |

> Mã FR-03 và FR-05 đã dùng thống nhất trong Excel/RTM. FR-01, FR-02 và FR-04 lấy theo danh sách chức năng trong issue template và kế hoạch kiểm thử. **Nhóm cần đối chiếu lại với SRS v1.1 trước khi nộp.**

## 1. Kịch bản mới bổ sung (19 kịch bản, 37 lượt chạy khi tính các bộ dữ liệu tham số hóa: API 31, UI 6)

Cột Kết quả là kết quả lần chạy in-process (LLM **mock**): 18 Pass và 1 lỗi đã biết, ghi nhận dạng XFAIL.

| Mã | Tầng | Yêu cầu | Hàm test | Dữ liệu chính | Expected | Kết quả |
|---|---|---|---|---|---|---|
| API-01 | API | FR-02 | `test_API01_tra_cuu_ma_nganh_hop_le` | `GET /api/majors/7140209?year=2026` | 200; `Sư phạm Toán học`, 2026, SPS | Pass |
| API-02 | API | FR-02 | `test_API02_tra_cuu_ma_nganh_khong_hop_le` (5 bộ) | 714020, 71402099, 7140202SN, year=2025, 9999999 | 422 `INVALID_MAJOR_CODE` ×3, 422 `INVALID_YEAR`, 404 `MAJOR_NOT_FOUND`; envelope `{code,message,field}` | Pass 5/5 |
| API-03 | API | FR-04 | `test_API03_tao_phien_moi` | `POST /api/sessions` | 201, UUID; lịch sử và danh sách ngành rỗng | Pass |
| API-04 | API | FR-04 | `test_API04_phien_khong_ton_tai` (5 bộ) | UUID ngẫu nhiên cho 5 endpoint theo phiên | 404 `SESSION_NOT_FOUND` | Pass 5/5 |
| API-05 | API | FR-04 | `test_API05_lich_su_hoi_thoai_va_xoa` | 2 câu hỏi → `DELETE /messages` | 4 tin user/assistant đúng thứ tự; 204; rỗng; phiên hỏi tiếp được | Pass (mock) |
| API-06 | API | FR-01, FR-05 | `test_API06_chat_khi_chua_co_tai_lieu` | DB chưa có tài liệu Đang dùng | 503 `NO_ACTIVE_DOCUMENT`; không lưu tin nhắn | Pass |
| API-07 | API | FR-01 | `test_API07_chat_co_dan_nguon` | "Ngành Sư phạm Toán học có bao nhiêu chỉ tiêu?" | 200; citations có `source_id`, `section`, `document_version_id` = bản Đang dùng | Pass (mock) |
| API-08 | API | FR-01 | `test_API08_cau_hoi_ngoai_tai_lieu_khong_dan_nguon` | "Zyzzyx quux foobar?" | 200; trả lời fallback; `citations = []` | Pass (mock) |
| API-09 | API | FR-01 | `test_API09_bva_cau_hoi_va_history_limit` (9 bộ) | câu hỏi 0/1/500/501 ký tự; history_limit −1/0/10/11/true | ngoài miền → 422; trong miền → khác 422 | Pass 9/9 |
| API-10 | API | FR-03 | `test_API10_them_xoa_nganh_quan_tam` | lưu 5 → lưu thứ 6 → xóa ×2 → lưu lại | 200×5; 409 `FAVORITES_FULL`; 204; 404 `FAVORITE_NOT_FOUND`; 200 | Pass |
| API-11 | API | FR-03, FR-04 | `test_API11_nganh_quan_tam_tach_biet_theo_phien` | phiên A và B cùng lưu 7140209 | B không thấy dữ liệu của A; B lưu cùng mã → 200 | Pass |
| API-12 | API | FR-03 | `test_API12_gioi_han_5_nganh_khi_luu_dong_thoi` | 12 yêu cầu đồng thời × 10 phiên | ≤ 5 ngành mỗi phiên | **XFAIL – BUG-01 ([#28](https://github.com/Supzxjee/Nhom1_KTPM/issues/28))** (thực tế lưu được 9 ngành) |
| API-13 | API | FR-05 | `test_API13_vong_doi_tai_lieu_thay_the_phien_ban` | A Đang dùng; B upload → activate → verify → activate | 409 khi B còn Nháp; chat dùng B; activate lại A → 409 | Pass |
| API-14 | API | NFR-SEC | `test_API14_api_quan_tri_tu_choi_token_sai` (2 bộ) | thiếu token / `sai-token` | upload, verify, activate → 401 `UNAUTHORIZED` | Pass 2/2 |
| UI-01 | UI | FR-02 | `test_UI01_tra_cuu_ma_nganh_hop_le` | nhập 7140209 | thẻ "Sư phạm Toán học", "Mã ngành: 7140209 · SPS · 2026" | Pass |
| UI-02 | UI | FR-02 | `test_UI02_tra_cuu_ma_nganh_khong_hop_le` (2 bộ) | 71402; 9999999 | thông báo "Mã ngành phải gồm đúng 7 chữ số." / "Không tìm thấy mã ngành…"; không có thẻ kết quả | Pass 2/2 |
| UI-03 | UI | FR-03 | `test_UI03_luu_nganh_quan_tam_tu_ket_qua_tra_cuu` | lưu 7140209 rồi 7140202 | "Đã lưu (1/5)" → "Đã lưu (2/5)"; 2 thẻ đúng tên | Pass |
| UI-04 | UI | FR-01 | `test_UI04_hoi_dap_hien_thi_nguon` | "Ngành Sư phạm Toán học có bao nhiêu chỉ tiêu?" | tin người dùng và trả lời; chip "Đoạn n · SRC-UI-TEST" | Pass (mock) |
| UI-05 | UI | FR-04 | `test_UI05_xoa_lich_su_giu_phien` | hỏi → Xóa chat → OK | khung chat trống; phiên vẫn trong danh sách; hỏi tiếp được | Pass (mock) |

**Mock:** Các ca đánh dấu "(mock)" chạy với `LLM_MODE=mock`. Câu trả lời bắt đầu bằng `[MOCK – CHỈ KIỂM THỬ]`, nên các ca này chỉ chứng minh luồng API/UI và cơ chế trích dẫn. **Không dùng các kết quả này làm bằng chứng về chất lượng AI thật.** Chất lượng AI được chấm riêng bằng bộ Golden Questions. JUnit ghi thuộc tính `llm_mode=mock` cho API-05, API-07 và API-08.

## 2. Test kế thừa (giữ nguyên, chạy chung trong cùng lần chạy)

| File | Số test | Yêu cầu bao phủ | Kết quả |
|---|---|---|---|
| `tests/test_api.py` | 13 | FR-01…FR-05, NFR-SEC, định dạng lỗi | Pass 13/13 |
| `tests/test_validators.py` | 40 (gồm tham số hóa) | Kiểm thử hộp trắng `validate_query` (FR-01, FR-02) | Pass |
| `tests/test_team_auth.py` | 3 | Đăng nhập nhóm (HTTP Basic), `/health` công khai | Pass |
| `tests/test_retrieval_regression.py` | 4 | FR-01: truy xuất theo mã/tên ngành | Pass |
| `tests/test_gemini_integration.py`, `test_openai_integration.py` | 13 | Tích hợp LLM bằng **HTTP giả**, không gọi mạng | Pass |

Tổng lần chạy 14/12/2026: **110 test, 109 Pass, 1 XFAIL (BUG-01), 0 Fail, 0 Error** (`ket-qua-2026-12-14/junit.xml`).

Cập nhật 23/12/2026: lỗi #28 đã sửa ở commit 08947e6, API-12 chạy Pass và đã bỏ dấu xfail. Bảng trên giữ nguyên kết quả của lần chạy 14/12/2026.

**Phần bổ sung so với test cũ:** test cũ gộp nhiều kiểm tra vào một hàm và không có UI. Bộ mới tách thành từng kịch bản có mã, yêu cầu, dữ liệu và Expected riêng. Bộ mới cũng bổ sung những phần test cũ chưa có:
- BVA đủ 2 biên của câu hỏi và `history_limit`.
- 404 `SESSION_NOT_FOUND` cho cả 5 endpoint theo phiên.
- Xóa ngành đã xóa trả 404.
- Tách dữ liệu giữa các phiên.
- Lưu đồng thời.
- Từ chối token sai ở cả verify và activate.
- 5 kịch bản UI.
