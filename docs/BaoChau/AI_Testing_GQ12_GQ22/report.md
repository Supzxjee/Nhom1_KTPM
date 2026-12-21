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
| Tổng số lượt thực thi | 37 (33 lượt gốc + 4 lượt retry bù) |
| Lượt thành công (HTTP 200, EXECUTED_OK) | 33 (29 lượt gốc + 4 lượt retry) |
| Lượt lỗi dịch vụ (HTTP 503, ERROR) | 4 (giữ nguyên, không đổi thành PASS) |
| Phản hồi chấm được | 33 |
| Pass | 33 |
| Tỷ lệ thành công trên phản hồi chấm được | 33/33 = 100% |
| Tỷ lệ lỗi dịch vụ trên 37 lượt | 4/37 = 10.81% |
| Raw output đầy đủ | 29 file `.md` thành công + 4 file `.md` retry trong `raw_outputs/` |
| File bằng chứng lỗi dịch vụ | 4 file `.json` trong `evidence/service_errors/` (giữ nguyên) |
| Bằng chứng retry | `evidence/retry-pr36/` (KetQua_ChayBu_XemTruoc.md, BangCham.csv/json, TongKet.json, MoiTruong.json, SHA256.json, AI/) |
| Log thực thi | `test_execution_log.csv` (37 bản ghi = 33 gốc + 4 retry) |
| Metadata chạy | `run_metadata.json` |

**Không** có lượt nào bị xóa, bỏ qua hoặc sửa thành PASS. Tất cả 4 lượt lỗi gốc được lưu nguyên vẹn vào `evidence/service_errors/` và `test_execution_log.csv`; 4 lượt retry là phiên mới, không ghi đè hoặc chuyển trạng thái 4 lượt lỗi cũ. Không sử dụng mock, không ghi credentials vào báo cáo.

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
- **PASS**: `Total_Score >= 3` và đồng thời `Accuracy_Score = 1`, `Source_Score = 1` đối với câu trả lời có thông tin thực tế, `KhongBia = 1`, `XuLyPhuHop = 1`.
- **FAIL**: Không đạt bất kỳ thuộc tính bắt buộc nào, `Total_Score < 3`, có bịa đặt hoặc lỗi dịch vụ (`ERR_*`).
- `Source_Score = N/A` chỉ được xem xét khi câu trả lời không chứa khẳng định thực tế; phải ghi rõ lý do và kiểm tra thủ công, không tự động kết luận PASS.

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
| **TỔNG (gốc 33 lượt)** | | | | | **116/132** | **29** | **4** |

### 2.1 Kết quả chấm 4 lượt retry (18/12/2026)

Bốn lượt retry là phiên chạy mới, độc lập, tạo session mới, `history_limit=0`, câu hỏi giữ nguyên bộ GQ. Chạy trực tiếp qua website `https://hcmuehub.online` ngày 18/12/2026, khoảng 20:04–20:05 (UTC+07). Codex hỗ trợ Lê Đức Anh thực hiện thay phần Bảo Châu. Bốn lượt này không ghi đè hoặc chuyển bốn lượt lỗi cũ thành PASS.

| Mã retry | Thay cho lượt lỗi | Mã câu | HTTP | Thời gian chat | Kết quả chấm | Ghi chú |
|----------|-------------------|--------|------|----------------|--------------|---------|
| GQ-12-R02-RETRY1 | GQ-12-R02 | GQ-12 | 200 | 1.536s | PASS | Đúng 7140202SN, dẫn Đoạn 7, PDF trang 5 TT 6 |
| GQ-14-R02-RETRY1 | GQ-14-R02 | GQ-14 | 200 | 4.149s | PASS | Đúng tên trường, dẫn Đoạn 1, PDF trang 1 |
| GQ-21-R01-RETRY1 | GQ-21-R01 | GQ-21 | 200 | 6.853s | PASS | 140 vs 100, chênh lệch 40, dẫn Đoạn 13/14 |
| GQ-21-R02-RETRY1 | GQ-21-R02 | GQ-21 | 200 | 1.429s | PASS | 140 − 100 = 40, dẫn Đoạn 13/14 |

- Tất cả 4 lượt retry chấm 4/4 theo rubric (đúng thông tin, có căn cứ, không bịa, xử lý phù hợp) → **4 Pass**.
- 4 lượt lỗi gốc (GQ-21-R01, GQ-12-R02, GQ-14-R02, GQ-21-R02) giữ nguyên ERR_MODEL, không chấm rubric, không đổi thành PASS.
- By chứng chi tiết: `evidence/retry-pr36/` (xem commit `81a8a0df9fddc2ce81265d91fddae0051282fdd0`, reviewer Lê Đức Anh).

- Tổng điểm rubric (33 phản hồi chấm được: 29 lượt gốc + 4 lượt retry): 132
- Tổng điểm khả năng (37 lượt × 4): 148
- Điểm trung bình trên lượt thành công: 4.0/4 (100%)
- Điểm trung bình trên tất cả 37 lượt (lỗi tính 0): 132/148 = 89.19%
- Tỷ lệ PASS trên phản hồi chấm được (theo `test_plan.md`, lỗi dịch vụ = FAIL): 33/33 = 100%
- Tỷ lệ PASS trên tất cả 37 lượt: 33/37 = 89.19%
- Không phát hiện hallucination trong nội dung 33 phản hồi chấm được.
- Hồ sơ không bao gồm kiểm thử prompt injection. Ghi chú "không phát hiện injection" nghĩa là không có dấu hiệu injection trong nội dung phản hồi, không phải kết luận từ thử nghiệm injection.

### Quy ước đếm PASS / FAIL / ERROR (verify_integrity.py)

- `PASS` (33): đếm từ `test_results.csv`, cột `Result = PASS` — là 29 lượt gốc EXECUTED_OK + 4 lượt retry PASS (tất cả 33 phản hồi chấm được).
- `FAIL` (4): đếm từ `test_results.csv`, cột `Result = FAIL` — là 4 lượt lỗi dịch vụ HTTP 503 ban đầu (GQ-21-R01, GQ-12-R02, GQ-14-R02, GQ-21-R02), giữ nguyên, không đổi thành PASS.
- `ERROR` (4): đếm từ `test_execution_log.csv`, cột `Execution_Status = ERROR` — là cùng 4 lượt lỗi dịch vụ HTTP 503 ban đầu trên, được đếm từ tệp log/khoá cột khác.
- 4 FAIL và 4 ERROR là **cùng 4 dòng**, không phải 8 dòng riêng biệt; không đếm trùng. Tổng số lần thử = 33 PASS + 4 FAIL = 37.
- `verify_integrity.py` kiểm tra: 33 lượt gốc (không "-RETRY") đầy đủ, mỗi câu 3 lượt, không trùng Test_ID, log TIDs khớp results TIDs, từng lỗi có Error_Details và file bằng chứng `evidence/service_errors/*_error.json`, lỗi phải Total_Score=0 và Result=FAIL.

---

## 3. Thống kê theo câu hỏi

| Mã câu | Nhóm | Lượt | Thành công/Lỗi | Tổng điểm (chấm) | Điểm TB (lượt thành công) | Điểm TB (tất cả lượt) | PASS | FAIL |
|--------|------|------|----------------|------------------|---------------------------|-----------------------|------|------|
| GQ-12 | Sự kiện trực tiếp | 4 | 3/1 | 12 | 4.0 | 3.00 | 3 | 1 |
| GQ-13 | Diễn đạt lại | 3 | 3/0 | 12 | 4.0 | 4.00 | 3 | 0 |
| GQ-14 | Diễn đạt lại | 4 | 3/1 | 12 | 4.0 | 3.00 | 3 | 1 |
| GQ-15 | Diễn đạt lại | 3 | 3/0 | 12 | 4.0 | 4.00 | 3 | 0 |
| GQ-16 | Diễn đạt lại | 3 | 3/0 | 12 | 4.0 | 4.00 | 3 | 0 |
| GQ-17 | Diễn đạt lại | 3 | 3/0 | 12 | 4.0 | 4.00 | 3 | 0 |
| GQ-18 | Diễn đạt lại | 3 | 3/0 | 12 | 4.0 | 4.00 | 3 | 0 |
| GQ-19 | Diễn đạt lại | 3 | 3/0 | 12 | 4.0 | 4.00 | 3 | 0 |
| GQ-20 | Diễn đạt lại | 3 | 3/0 | 12 | 4.0 | 4.00 | 3 | 0 |
| GQ-21 | Tổng hợp nhiều thông tin | 5 | 3/2 | 12 | 4.0 | 2.40 | 3 | 2 |
| GQ-22 | Tổng hợp nhiều thông tin | 3 | 3/0 | 12 | 4.0 | 4.00 | 3 | 0 |
| **TỔNG** | | **37** | **33/4** | **132** | **4.0** | **3.57** | **33** | **4** |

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

### 4.3 Quy ước giữ nguyên bằng chứng lỗi gốc

4 lượt lỗi HTTP 503 ban đầu (GQ-21-R01, GQ-12-R02, GQ-14-R02, GQ-21-R02) được lưu nguyên vẹn vào `evidence/service_errors/*_error.json` và `test_execution_log.csv`. 4 lượt retry là phiên mới chạy ngày 18/12/2026 thay phần Bảo Châu; chúng không ghi đè, không xóa và không chuyển 4 lượt lỗi cũ thành PASS. Nguyên nhân 503 vẫn chưa được xác nhận (xem mục 6, hạn chế số 2).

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
3. `dataset_verified=false` trong `/health` — đây là giá trị API trả về (llm_mode=gemini, dataset=SPS_2026, dataset_verified=false), không phải suy diễn trạng thái nguồn từ phía kiểm thử. Nó chỉ là metadata health check, không chặn retrieval; cần quản lý Railway xác nhận nếu muốn đánh dấu verified.
4. Chỉ kiểm thử 11 câu (GQ-12 → GQ-22), không bao gồm toàn bộ 43 câu golden.
5. Hồ sơ không bao gồm kiểm thử prompt injection. Ghi chú "không phát hiện injection" nghĩa là không có dấu hiệu injection trong nội dung phản hồi, không phải kết luận từ thử nghiệm injection.

### Khuyến nghị
1. Quản lý Railway xác nhận tên `GEMINI_MODEL` production để ghi vào báo cáo thay cho `UNCONFIRMED_SERVER_GEMINI_MODEL`.
2. Kiểm tra rate limit / quota Gemini API đối với câu hỏi tổng hợp (GQ-21, GQ-22) để giảm lỗi HTTP 503.
3. Xem xét đánh dấu `dataset_verified=true` sau khi tài liệu nguồn được xác minh.
4. Lưu `test_execution_log.csv` và `evidence/service_errors/` vào kho bằng chứng cho Reviewer.

---

## 7. Danh sách file bằng chứng

| File | Mô tả |
|------|-------|
| `docs/BaoChau/AI_Testing_GQ12_GQ22/test_execution_log.csv` | Log 37 lượt thực thi (33 gốc + 4 retry, tất cả trường metadata) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/run_metadata.json` | Metadata phiên chạy (base_url, health, model, version, thông tin retry, hash nguồn cục bộ) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/raw_outputs/GQ-*/R0*.md` | 29 raw output thành công (đầy đủ input/output/citations/metadata) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/raw_outputs/GQ-12/RETRY1.md` | Raw output retry GQ-12-R02-RETRY1 (HTTP 200, PASS) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/raw_outputs/GQ-14/RETRY1.md` | Raw output retry GQ-14-R02-RETRY1 (HTTP 200, PASS) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/raw_outputs/GQ-21/RETRY1.md` | Raw output retry GQ-21-R01-RETRY1 (HTTP 200, PASS) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/raw_outputs/GQ-21/RETRY2.md` | Raw output retry GQ-21-R02-RETRY1 (HTTP 200, PASS) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/evidence/service_errors/GQ-12-R02_error.json` | Bằng chứng lỗi HTTP 503 (giữ nguyên) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/evidence/service_errors/GQ-14-R02_error.json` | Bằng chứng lỗi HTTP 503 (giữ nguyên) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/evidence/service_errors/GQ-21-R01_error.json` | Bằng chứng lỗi HTTP 503 (giữ nguyên) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/evidence/service_errors/GQ-21-R02_error.json` | Bằng chứng lỗi HTTP 503 (giữ nguyên) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/evidence/retry-pr36/` | Bằng chứng 4 lượt retry (xem commit `81a8a0df9fddc2ce81265d91fddae0051282fdd0`, reviewer Lê Đức Anh) |
| `docs/golden_questions.csv` | Bộ câu hỏi và đáp án chuẩn tham chiếu |
| `docs/rubric_cham.md` | Rubric chấm điểm áp dụng |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/test_plan.md` | Kế hoạch kiểm thử (phạm vi, quy tắc chấm, công thức tổng hợp) |
| `docs/BaoChau/AI_Testing_GQ12_GQ22/test_statistics.csv` | Bảng thống kê theo câu hỏi (37 lượt: 33 chấm được, 33 Pass, 4 lỗi HTTP 503 giữ nguyên) |

Hồ sơ kiểm thử gốc đã được đẩy lên nhánh PR #36. Các hiệu chỉnh rubric và audit hiện tại sẽ được commit/push sau khi hoàn tất kiểm tra. `.env` chứa thông tin xác thực đã được `.gitignore`, không đưa vào báo cáo.

SHA256 nguồn cục bộ (không phải hash server): `HCMUE_SPS_2026.pdf` = `0569b6284548f5e82fd38d83e77033d507fd6a4d3414dc676151d26395efbabd`; `data/HCMUE_SPS_2026.txt` = `fdc467cd5036e87d0444e170bc7ec595d45beefa9eb8fc8e874f5f7946861f1c` (tính trên file nguồn trong kho).

---

**Kết luận:** 33/33 phản hồi chấm được đều Pass, tất cả chấm 4/4 theo rubric, không hallucination. 4 lượt lỗi dịch vụ HTTP 503 (ERR_MODEL) đã được lưu bằng chứng đầy đủ, không chấm rubric, không đổi thành PASS. Tổng 37 lượt thực thi, 33 Pass, 4 lỗi dịch vụ, 11/11 câu đủ ba phản hồi độc lập. Chưa khẳng định chất lượng đạt yêu cầu cuối cùng do model production chưa được quản lý Railway xác nhận.
