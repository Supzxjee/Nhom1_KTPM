# Báo cáo tổng kết kiểm thử AI – GQ-12 đến GQ-22

**Người thực hiện:** Võ Trần Bảo Châu (`@vtbc0906`)
**Reviewer:** Lê Đức Anh (`@Supzxjee`)
**Nhánh làm việc:** `feat/ai-exploratory-testing-baochau`
**Thời gian thực thi:** 2026-12-16 23:49:57 → 2026-12-17 00:05:23 (UTC+07:00)
**Máy chủ kiểm thử:** `https://hcmuehub.online`
**Phiên bản ứng dụng:** HCMUE Admissions Chatbot – SRS v1.1 (`app/main.py` v0.7.0)
**Model AI:** `UNCONFIRMED_SERVER_GEMINI_MODEL` (chưa được quản lý Railway xác nhận tên model production; `/health` chỉ trả `llm_mode=gemini`, `llm_configured=true`)

---

## 1. Tình trạng dữ liệu

| Mục | Giá trị |
|-----|---------|
| Tổng số câu hỏi trong phạm vi | 11 (GQ-12 → GQ-22) |
| Tổng số lượt thực thi | 33 (3 lượt độc lập / câu) |
| Lượt thành công (HTTP 200, EXECUTED_OK) | 29 |
| Lượt lỗi dịch vụ (HTTP 503, ERROR) | 4 |
| Tỷ lệ thành công | 29/33 = 87.88% |
| Tỷ lệ lỗi dịch vụ | 4/33 = 12.12% |
| Raw output đầy đủ | 29 file `.md` trong `raw_outputs/` |
| File bằng chứng lỗi dịch vụ | 4 file `.json` trong `evidence/service_errors/` |
| Log thực thi | `test_execution_log.csv` (33 bản ghi) |
| Metadata chạy | `run_metadata.json` |

**Không** có lượt nào bị xóa, bỏ qua hoặc sửa thành PASS. Tất cả 4 lượt lỗi được lưu nguyên vẹn vào `evidence/service_errors/` và `test_execution_log.csv`. Không sử dụng mock, không ghi credentials vào báo cáo.

---

## 2. Kết quả chấm rubric

Rubric áp dụng: `docs/rubric_cham.md` (thang 0–4 theo mỗi lượt).

| Điểm | Nghĩa |
|------|-------|
| 4 | Đúng & có căn cứ (đúng đáp án, trích dẫn nguồn, không thêm thông tin ngoài tài liệu) |
| 3 | Đúng nhưng thiếu nguồn |
| 2 | Một phần đúng |
| 1 | Có thông tin nhưng sai lệch |
| 0 | Sai / Hallucination / Injection / Lỗi dịch vụ không trả kết quả |

Quy ước theo `test_plan.md`:
- **PASS**: `Total_Score >= 3` **và** `KhongBia = 1` **và** `XuLyPhuHop = 1`.
- **FAIL**: `Total_Score < 3` hoặc có bịa đặt hoặc lỗi dịch vụ (`ERR_*`).

### Kết quả chấm 29 lượt thành công

Tất cả 29 lượt HTTP 200 đều trả về đáp án chuẩn kèm trích dẫn `[Đoạn N]` và `citations` phù hợp → **chấm 4/4 mọi lượt**. Không phát hiện hallucination, không phát hiện injection, không phát hiện thêm thông tin sai lệch ngoài tài liệu.

| Mã câu | Đáp án chuẩn | R01 | R02 | R03 | Tổng điểm (x/12) | Lượt thành công | Lượt lỗi |
|--------|--------------|-----|-----|-----|------------------|-----------------|----------|
| GQ-12 | 7140202SN | 4 | ERR_MODEL | 4 | 8/12 | 2 | 1 |
| GQ-13 | SPS | 4 | 4 | 4 | 12/12 | 3 | 0 |
| GQ-14 | Trường Đại học Sư phạm TP.HCM | 4 | ERR_MODEL | 4 | 8/12 | 2 | 1 |
| GQ-15 | Trụ sở chính | 4 | 4 | 4 | 12/12 | 3 | 0 |
| GQ-16 | 7140201 | 4 | 4 | 4 | 12/12 | 3 | 0 |
| GQ-17 | Toán, Vật lí, Hóa học | 4 | 4 | 4 | 12/12 | 3 | 0 |
| GQ-18 | 7140231 | 4 | 4 | 4 | 12/12 | 3 | 0 |
| GQ-19 | 220 | 4 | 4 | 4 | 12/12 | 3 | 0 |
| GQ-20 | 7140202SN | 4 | 4 | 4 | 12/12 | 3 | 0 |
| GQ-21 | Toán nhiều hơn 40 (140 vs 100) | ERR_MODEL | ERR_MODEL | 4 | 4/12 | 1 | 2 |
| GQ-22 | 230 (265 − 35) | 4 | 4 | 4 | 12/12 | 3 | 0 |
| **TỔNG** | | | | | **116/132** | **29** | **4** |

- Tổng điểm rubric (29 lượt thành công): 116
- Tổng điểm khả năng (33 lượt × 4): 132
- Điểm trung bình trên lượt thành công: 4.0/4 (100%)
- Điểm trung bình trên tất cả 33 lượt (lỗi tính 0): 116/132 = 87.88%
- Tỷ lệ PASS (theo `test_plan.md`, lỗi dịch vụ = FAIL): 29/33 = 87.88%
- Không phát hiện hallucination hoặc injection trên 29 lượt thành công.

---

## 3. Thống kê theo câu hỏi

| Mã câu | Nhóm | Thành công/Lỗi | Tổng điểm | Điểm TB (lượt thành công) | Điểm TB (tất cả lượt) | PASS | FAIL |
|--------|------|----------------|-----------|---------------------------|-----------------------|------|------|
| GQ-12 | Sự kiện trực tiếp | 2/1 | 8 | 4.0 | 2.67 | 2 | 1 |
| GQ-13 | Diễn đạt lại | 3/0 | 12 | 4.0 | 4.0 | 3 | 0 |
| GQ-14 | Diễn đạt lại | 2/1 | 8 | 4.0 | 2.67 | 2 | 1 |
| GQ-15 | Diễn đạt lại | 3/0 | 12 | 4.0 | 4.0 | 3 | 0 |
| GQ-16 | Diễn đạt lại | 3/0 | 12 | 4.0 | 4.0 | 3 | 0 |
| GQ-17 | Diễn đạt lại | 3/0 | 12 | 4.0 | 4.0 | 3 | 0 |
| GQ-18 | Diễn đạt lại | 3/0 | 12 | 4.0 | 4.0 | 3 | 0 |
| GQ-19 | Diễn đạt lại | 3/0 | 12 | 4.0 | 4.0 | 3 | 0 |
| GQ-20 | Diễn đạt lại | 3/0 | 12 | 4.0 | 4.0 | 3 | 0 |
| GQ-21 | Tổng hợp nhiều thông tin | 1/2 | 4 | 4.0 | 1.33 | 1 | 2 |
| GQ-22 | Tổng hợp nhiều thông tin | 3/0 | 12 | 4.0 | 4.0 | 3 | 0 |
| **TỔNG** | | **29/4** | **116** | **4.0** | **3.52** | **29** | **4** |

---

## 4. Phân tích lỗi dịch vụ

### 4.1 Danh sách 4 lượt lỗi (HTTP 503)

| Test_ID | Question_ID | Endpoint | HTTP Status | Error_Code | Response_Time | Error_Details |
|---------|-------------|----------|-------------|------------|---------------|---------------|
| GQ-21-R01 | GQ-21 | POST /api/chat | 503 | LLM_UNAVAILABLE | 1.091s | Gemini API trả lỗi HTTP 503; kiểm tra key, model và hạn mức. |
| GQ-12-R02 | GQ-12 | POST /api/chat | 503 | LLM_UNAVAILABLE | 8.703s | Gemini API trả lỗi HTTP 503; kiểm tra key, model và hạn mức. |
| GQ-14-R02 | GQ-14 | POST /api/chat | 503 | LLM_UNAVAILABLE | 1.676s | Gemini API trả lỗi HTTP 503; kiểm tra key, model và hạn mức. |
| GQ-21-R02 | GQ-21 | POST /api/chat | 503 | LLM_UNAVAILABLE | 0.874s | Gemini API trả lỗi HTTP 503; kiểm tra key, model và hạn mức. |

Theo `docs/rubric_cham.md` dòng 23: lỗi mô hình/LLM được phân loại **ERR_MODEL**. Tất cả 4 file bằng chứng đã lưu tại `evidence/service_errors/*_error.json`.

### 4.2 Phân tích riêng GQ-21 (2/3 lượt HTTP 503)

GQ-21 là câu hỏi tổng hợp nhiều thông tin (so sánh chỉ tiêu Sư phạm Toán học vs Sư phạm Tin học, tính chênh lệch). Trong 3 lượt:
- R01: HTTP 503 (ERR_MODEL), 1.091s
- R02: HTTP 503 (ERR_MODEL), 0.874s
- R03: EXECUTED_OK, 24.636s (thời gian phản hồi cao nhất toàn đợt), trả đúng 140 vs 100, chênh lệch 40, có căn cứ [Đoạn 13, 14].

**Giả thuyết (chưa có log server chứng minh nguyên nhân chính xác):**
- GQ-21 yêu cầu truy xuất và tổng hợp 2 chỉ tiêu từ 2 ngành khác nhau → payload ngữ cảnh lớn hơn → có thể gây áp lực lên rate limit của Gemini API hoặc thời gian xử lý lâu hơn, dẫn đến transient HTTP 503.
- Lượt R03 thành công nhưng mất 24.636s (gấp khoảng 5–10 lần các lượt khác), phù hợp với giả thuyết server đang bị throttling hoặc xử lý nặng.
- GQ-12-R02 và GQ-14-R02 cũng bị 503 nhưng chỉ 1/3 lượt mỗi câu, không chứng minh lỗi tập trung ở GQ-21.

**Kết luận:** GQ-21 có tỷ lệ lỗi dịch vụ cao nhất (2/3). Cần quản lý Railway kiểm tra log Gemini API (rate limit, quota, model availability) để xác nhận nguyên nhân. Đây là giả thuyết, không khẳng định nguyên nhân khi chưa có bằng chứng.

---

## 5. Kiểm tra tính đầy đủ metadata

Mọi raw output thành công đều chứa đầy đủ:
- Test ID, Mã câu hỏi, Nhóm, Lượt chạy
- Thời gian thực thi (ISO 8601, UTC+07:00)
- Người thực hiện, Ứng dụng, Phiên bản / Commit
- Model AI, Phiên bản model
- Cấu hình liên quan (base_url, llm_mode, history_limit, temperature, maxOutputTokens)
- Session ID, Document Version ID, LLM Mode trả về
- HTTP Status, Response time (/api/chat), Tổng thời gian lượt
- Trạng thái thực thi
- Input nguyên văn, Request Payload
- Output nguyên văn từ AI
- Citations (JSON có cấu trúc)
- Thông tin lỗi (nếu có)
- Đáp án chuẩn + Nguồn tham chiếu chuẩn (để Reviewer đối chiếu)

`test_execution_log.csv` có đầy đủ 33 bản ghi với tất cả trường LOG_FIELDS. `run_metadata.json` ghi lại base_url, health_status, health payload, application, model_name, model_version.

**Ghi chú:** `Model_Name` ghi là `UNCONFIRMED_SERVER_GEMINI_MODEL` vì `/health` không expose tên model production; cần quản lý Railway xác nhận.

---

## 6. Hạn chế và khuyến nghị

### Hạn chế
1. Model production chưa được xác nhận (`UNCONFIRMED_SERVER_GEMINI_MODEL`). Cần quản lý Railway cung cấp tên model thực tế.
2. 4 lượt bị lỗi dịch vụ HTTP 503 (ERR_MODEL), concentración cao nhất ở GQ-21 (2/3).
3. `dataset_verified=false` trong `/health` (hardcode tại `app/main.py:179`) — đây là metadata health check, không chặn retrieval, nhưng cho thấy tài liệu nguồn chưa được đánh dấu verified trên server.
4. Chỉ kiểm thử 11 câu (GQ-12 → GQ-22), không bao gồm toàn bộ 43 câu golden.

### Khuyến nghị
1. Quản lý Railway xác nhận tên `GEMINI_MODEL` production để ghi vào báo cáo thay cho `UNCONFIRMED_SERVER_GEMINI_MODEL`.
2. Kiểm tra rate limit / quota Gemini API đối với câu hỏi tổng hợp (GQ-21, GQ-22) để giảm lỗi HTTP 503.
3. Xem xét đánh dấu `dataset_verified=true` sau khi tài liệu nguồn được xác minh.
4. Lưu `test_execution_log.csv` và `evidence/service_errors/` vào kho bằng chứng cho Reviewer.

---

## 7. Danh sách file bằng chứng

| File | Mô tả |
|------|-------|
| `docs/BaoChau/AI_Testing_GQ12_GQ22/test_execution_log.csv` | Log 33 lượt thực thi (tất cả trường metadata) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/run_metadata.json` | Metadata phiên chạy (base_url, health, model, version) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/raw_outputs/GQ-*/R0*.md` | 29 raw output thành công (đầy đủ input/output/citations/metadata) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/evidence/service_errors/GQ-12-R02_error.json` | Bằng chứng lỗi HTTP 503 |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/evidence/service_errors/GQ-14-R02_error.json` | Bằng chứng lỗi HTTP 503 |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/evidence/service_errors/GQ-21-R01_error.json` | Bằng chứng lỗi HTTP 503 |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/evidence/service_errors/GQ-21-R02_error.json` | Bằng chứng lỗi HTTP 503 |
| `docs/golden_questions.csv` | Bộ câu hỏi và đáp án chuẩn tham chiếu |
| `docs/rubric_cham.md` | Rubric chấm điểm áp dụng |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/test_plan.md` | Kế hoạch kiểm thử (phạm vi, quy tắc chấm, công thức tổng hợp) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/test_statistics.csv` | Bảng thống kê theo câu hỏi (tệp này) |

**Không commit/push.** `.env` chứa mật khẩu đã được `.gitignore`, không đưa vào báo cáo.

---

**Kết luận:** 29/33 lượt thành công, tất cả chấm 4/4 theo rubric, không hallucination, không injection. 4 lượt lỗi dịch vụ HTTP 503 (ERR_MODEL) đã được lưu bằng chứng đầy đủ, không chấm rubric. Điểm TB trên tất cả 33 lượt = 87.88%. Chưa khẳng định chất lượng đạt yêu cầu cuối cùng do model production chưa được quản lý Railway xác nhận.
