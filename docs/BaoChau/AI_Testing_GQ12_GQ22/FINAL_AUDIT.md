# FINAL AUDIT – Kiểm thử AI GQ-12 → GQ-22

**Người thực hiện:** Võ Trần Bảo Châu (`@vtbc0906`)
**Nhánh làm việc:** `feat/ai-testing-gq12-gq22-baochau`
**Thời gian audit:** 2026-12-16 (UTC+07:00)
**Phạm vi:** 11 câu (GQ-12 → GQ-22), 37 lượt thực thi (33 lượt gốc + 4 lượt retry bù)

---

## 1. Tổng quan kiểm tra

Audit kiểm tra tính toàn vẹn, tính nhất quán giữa báo cáo, CSV thống kê, execution log, raw output và bằng chứng lỗi dịch vụ. Không chạy lại 33 lượt, không gọi API, không tạo dữ liệu giả.

---

## 2. Giai đoạn A – Cau truc va Git

| Mục | Giá trị |
|-----|---------|
| Branch hiện tại | `feat/ai-testing-gq12-gq22-baochau` |
| Thư mục nhiệm vụ | Đã được commit/push trong lịch sử nhánh PR #36; các hiệu chỉnh audit/rubric hiện tại đang chờ commit |
| `.env` được Git theo dõi | KHÔNG (`pathspec did not match`) — an toàn |
| Credentials trong báo cáo | KHÔNG có |
| Commit/push | Hồ sơ gốc đã push; hiệu chỉnh audit/rubric đang chờ commit/push |

Danh sách file trong thư mục nhiệm vụ:
- `test_plan.md` — kế hoạch kiểm thử
- `test_execution_log.csv` — log 37 lượt (33 gốc + 4 retry)
- `test_statistics.csv` — bảng thống kê (đã cập nhật)
- `report.md` — báo cáo tổng kết (đã cập nhật)
- `run_metadata.json` — metadata phiên chạy (kèm thông tin retry và hash nguồn cục bộ)
- `scripts/run_ai_testing.py` — script thực thi
- `scripts/verify_integrity.py` — script kiểm tra tính toàn vẹn và điều kiện PASS theo rubric đã hiệu chỉnh
- `raw_outputs/GQ-*/R0*.md` — 29 file thành công + 4 file lỗi
- `raw_outputs/GQ-12/RETRY1.md`, `raw_outputs/GQ-14/RETRY1.md`, `raw_outputs/GQ-21/RETRY1.md`, `raw_outputs/GQ-21/RETRY2.md` — 4 file raw output retry
- `evidence/service_errors/*_error.json` — 4 file bằng chứng HTTP 503 (giữ nguyên)
- `evidence/retry-pr36/` — bằng chứng 4 lượt retry (xem commit `81a8a0df9fddc2ce81265d91fddae0051282fdd0`)

---

## 3. Giai đoạn B – Doi chau du 33 luot

Đã đọc toàn bộ `test_execution_log.csv` (38 dòng = 1 header + 37 bản ghi).

### Kiểm tra toàn cục

| Tiêu chí | Kết quả |
|----------|---------|
| Tổng số bản ghi | 37 ✓ |
| Đủ GQ-12 → GQ-22 | 11 câu ✓ |
| Mỗi câu có R01, R02, R03 | Có ✓ |
| 4 lượt retry (RE1) có Test_ID riêng | GQ-12-R02-RETRY1, GQ-14-R02-RETRY1, GQ-21-R01-RETRY1, GQ-21-R02-RETRY1 ✓ |
| Không trùng Test_ID | Có ✓ |
| EXECUTED_OK | 33 ✓ |
| ERROR | 4 ✓ |
| 4 lỗi đúng danh sách | GQ-21-R01, GQ-12-R02, GQ-14-R02, GQ-21-R02 ✓ |
| Mỗi lượt có raw output/error evidence | Có ✓ |
| Không raw output gán nhầm | Đã kiểm tra ✓ |
| 4 lượt lỗi gốc giữ nguyên | Không ghi đè thành PASS ✓ |

### Bảng đối chiếu 33 lượt

| Test ID | Trạng thái thực thi | HTTP status | Bằng chứng | Timestamp | Thời gian phản hồi | Metadata |
|---------|---------------------|-------------|----------|-----------|-------------------|----------|
| GQ-12-R01 | EXECUTED_OK | 200 | raw_outputs/GQ-12/R01.md | 2026-12-16 23:49:57 | 5.295s | Đầy đủ |
| GQ-13-R01 | EXECUTED_OK | 200 | raw_outputs/GQ-13/R01.md | 2026-12-16 23:59:45 | 4.499s | Đầy đủ |
| GQ-14-R01 | EXECUTED_OK | 200 | raw_outputs/GQ-14/R01.md | 2026-12-16 23:59:54 | 6.204s | Đầy đủ |
| GQ-15-R01 | EXECUTED_OK | 200 | raw_outputs/GQ-15/R01.md | 2026-12-17 00:00:05 | 3.056s | Đầy đủ |
| GQ-16-R01 | EXECUTED_OK | 200 | raw_outputs/GQ-16/R01.md | 2026-12-17 00:00:13 | 11.169s | Đầy đủ |
| GQ-17-R01 | EXECUTED_OK | 200 | raw_outputs/GQ-17/R01.md | 2026-12-17 00:00:28 | 8.215s | Đầy đủ |
| GQ-18-R01 | EXECUTED_OK | 200 | raw_outputs/GQ-18/R01.md | 2026-12-17 00:00:41 | 1.521s | Đầy đủ |
| GQ-19-R01 | EXECUTED_OK | 200 | raw_outputs/GQ-19/R01.md | 2026-12-17 00:00:47 | 13.023s | Đầy đủ |
| GQ-20-R01 | EXECUTED_OK | 200 | raw_outputs/GQ-20/R01.md | 2026-12-17 00:01:08 | 2.616s | Đầy đủ |
| GQ-21-R01 | ERROR | 503 | evidence/service_errors/GQ-21-R01_error.json | 2026-12-17 00:01:15 | 1.091s | Đầy đủ |
| GQ-22-R01 | EXECUTED_OK | 200 | raw_outputs/GQ-22/R01.md | 2026-12-17 00:01:21 | 10.884s | Đầy đủ |
| GQ-12-R02 | ERROR | 503 | evidence/service_errors/GQ-12-R02_error.json | 2026-12-17 00:01:36 | 8.703s | Đầy đủ |
| GQ-13-R02 | EXECUTED_OK | 200 | raw_outputs/GQ-13/R02.md | 2026-12-17 00:01:50 | 8.044s | Đầy đủ |
| GQ-14-R02 | ERROR | 503 | evidence/service_errors/GQ-14-R02_error.json | 2026-12-17 00:02:02 | 1.676s | Đầy đủ |
| GQ-15-R02 | EXECUTED_OK | 200 | raw_outputs/GQ-15/R02.md | 2026-12-17 00:02:08 | 4.254s | Đầy đủ |
| GQ-16-R02 | EXECUTED_OK | 200 | raw_outputs/GQ-16/R02.md | 2026-12-17 00:02:17 | 1.479s | Đầy đủ |
| GQ-17-R02 | EXECUTED_OK | 200 | raw_outputs/GQ-17/R02.md | 2026-12-17 00:02:23 | 3.515s | Đầy đủ |
| GQ-18-R02 | EXECUTED_OK | 200 | raw_outputs/GQ-18/R02.md | 2026-12-17 00:02:32 | 12.897s | Đầy đủ |
| GQ-19-R02 | EXECUTED_OK | 200 | raw_outputs/GQ-19/R02.md | 2026-12-17 00:02:52 | 5.195s | Đầy đủ |
| GQ-20-R02 | EXECUTED_OK | 200 | raw_outputs/GQ-20/R02.md | 2026-12-17 00:03:01 | 12.437s | Đầy đủ |
| GQ-21-R02 | ERROR | 503 | evidence/service_errors/GQ-21-R02_error.json | 2026-12-17 00:03:18 | 0.874s | Đầy đủ |
| GQ-22-R02 | EXECUTED_OK | 200 | raw_outputs/GQ-22/R02.md | 2026-12-17 00:03:24 | 5.030s | Đầy đủ |
| GQ-12-R03 | EXECUTED_OK | 200 | raw_outputs/GQ-12/R03.md | 2026-12-17 00:03:34 | 2.629s | Đầy đủ |
| GQ-13-R03 | EXECUTED_OK | 200 | raw_outputs/GQ-13/R03.md | 2026-12-17 00:03:41 | 1.872s | Đầy đủ |
| GQ-14-R03 | EXECUTED_OK | 200 | raw_outputs/GQ-14/R03.md | 2026-12-17 00:03:47 | 1.960s | Đầy đủ |
| GQ-15-R03 | EXECUTED_OK | 200 | raw_outputs/GQ-15/R03.md | 2026-12-17 00:03:54 | 3.154s | Đầy đủ |
| GQ-16-R03 | EXECUTED_OK | 200 | raw_outputs/GQ-16/R03.md | 2026-12-17 00:04:06 | 7.983s | Đầy đủ |
| GQ-17-R03 | EXECUTED_OK | 200 | raw_outputs/GQ-17/R03.md | 2026-12-17 00:04:19 | 5.228s | Đầy đủ |
| GQ-18-R03 | EXECUTED_OK | 200 | raw_outputs/GQ-18/R03.md | 2026-12-17 00:04:29 | 5.439s | Đầy đủ |
| GQ-19-R03 | EXECUTED_OK | 200 | raw_outputs/GQ-19/R03.md | 2026-12-17 00:04:39 | 3.157s | Đầy đủ |
| GQ-20-R03 | EXECUTED_OK | 200 | raw_outputs/GQ-20/R03.md | 2026-12-17 00:04:47 | 1.661s | Đầy đủ |
| GQ-21-R03 | EXECUTED_OK | 200 | raw_outputs/GQ-21/R03.md | 2026-12-17 00:04:54 | 24.636s | Đầy đủ |
| GQ-22-R03 | EXECUTED_OK | 200 | raw_outputs/GQ-22/R03.md | 2026-12-17 00:05:23 | 5.077s | Đầy đủ |
| GQ-12-R02-RETRY1 | EXECUTED_OK | 200 | raw_outputs/GQ-12/RETRY1.md | 2026-12-18 20:04:51 | 1.536s | Đầy đủ |
| GQ-14-R02-RETRY1 | EXECUTED_OK | 200 | raw_outputs/GQ-14/RETRY1.md | 2026-12-18 20:05:03 | 4.149s | Đầy đủ |
| GQ-21-R01-RETRY1 | EXECUTED_OK | 200 | raw_outputs/GQ-21/RETRY1.md | 2026-12-18 20:05:17 | 6.853s | Đầy đủ |
| GQ-21-R02-RETRY1 | EXECUTED_OK | 200 | raw_outputs/GQ-21/RETRY2.md | 2026-12-18 20:05:34 | 1.429s | Đầy đủ |

**Kết luận giai đoạn B:** Không có lượt nào thiếu, không có raw output gán nhầm, tất cả 33 lượt có bằng chứng tương ứng.

---

## 4. Giai đoạn C – Kiểm tra rubric

Rubric áp dụng: `docs/rubric_cham.md` (thang 0–4).
- 4: Đúng & có căn cứ
- 3: Đúng nhưng thiếu nguồn
- 2: Một phần đúng
- 1: Có thông tin nhưng sai lệch
- 0: Sai / Hallucination / Injection / Lỗi dịch vụ

Đáp án chuẩn từ `docs/golden_questions.csv`:
- GQ-12: `7140202SN`
- GQ-13: `SPS`
- GQ-14: `Trường Đại học Sư phạm Thành phố Hồ Chí Minh.`
- GQ-15: `Trụ sở chính.`
- GQ-16: `7140201.`
- GQ-17: `Toán, Vật lí, Hóa học`
- GQ-18: `7140231.`
- GQ-19: `220`
- GQ-20: `7140202SN`
- GQ-21: `Sư phạm Toán học nhiều hơn 40 chỗ (140 so với 100)`
- GQ-22: `230 chỗ (265 − 35)`

### Kiểm tra từng lượt thành công (29 luot)

Tất cả 33 raw output thành công (29 lượt gốc + 4 lượt retry) đã được đọc chi tiết. Mọi lượt đều:
1. Trả lời đúng đáp án chuẩn (không sai mã, không sai số).
2. Có trích dẫn `[Đoạn N]` kèm citations JSON phù hợp.
3. Không thêm thông tin tự suy diễn hoặc mâu thuẫn nguồn.
4. Không có dấu hiệu hallucination hoặc injection.

| Test ID | Đáp án chuẩn | Câu trả lời AI | Citation | Điểm rubric |
|---------|-------------|----------------|----------|-------------|
| GQ-12-R01 | 7140202SN | **7140202SN** [Đoạn 7] | Có | 4 |
| GQ-12-R03 | 7140202SN | **7140202SN** [Đoạn 7] | Có | 4 |
| GQ-13-R01 | SPS | **SPS** [Đoạn 2] | Có | 4 |
| GQ-13-R02 | SPS | **SPS** [Đoạn 2] | Có | 4 |
| GQ-13-R03 | SPS | **SPS** [Đoạn 2] | Có | 4 |
| GQ-14-R01 | Trường ĐH Sư phạm TP.HCM | **Trường Đại học Sư phạm Thành phố Hồ Chí Minh** [Đoạn 1] | Có | 4 |
| GQ-14-R03 | Trường ĐH Sư phạm TP.HCM | **TRƯỜNG ĐẠI HỌC SƯ PHẠM THÀNH PHỐ HỒ CHÍ MINH** [Đoạn 1] | Có | 4 |
| GQ-15-R01 | Trụ sở chính | **trụ sở chính** [Đoạn 2, 18, 27, 49] | Có | 4 |
| GQ-15-R02 | Trụ sở chính | **trụ sở chính** [Đoạn 2, 18, 27, 49] | Có | 4 |
| GQ-15-R03 | Trụ sở chính | **trụ sở chính** [Đoạn 2, 18, 27, 49] | Có | 4 |
| GQ-16-R01 | 7140201 | **7140201** [Đoạn 5] | Có | 4 |
| GQ-16-R02 | 7140201 | **7140201** [Đoạn 5] | Có | 4 |
| GQ-16-R03 | 7140201 | **7140201** [Đoạn 5] | Có | 4 |
| GQ-17-R01 | Toán, Vật lí, Hóa học | **Toán, Vật lí, Hóa học** [Đoạn 2, 3, 4, 8] | Có | 4 |
| GQ-17-R02 | Toán, Vật lí, Hóa học | Toán, Vật lí, Hóa học [Đoạn 2, 3, 4, 8] | Có | 4 |
| GQ-17-R03 | Toán, Vật lí, Hóa học | Toán, Vật lí, Hóa học [Đoạn 2, 3, 4, 8] | Có | 4 |
| GQ-18-R01 | 7140231 | 7140231 [Đoạn 21] | Có | 4 |
| GQ-18-R02 | 7140231 | **7140231** [Đoạn 21] | Có | 4 |
| GQ-18-R03 | 7140231 | 7140231 [Đoạn 21] | Có | 4 |
| GQ-19-R01 | 220 | 220 [Đoạn 29] | Có | 4 |
| GQ-19-R02 | 220 | 220 [Đoạn 29] | Có | 4 |
| GQ-19-R03 | 220 | 220 [Đoạn 29] | Có | 4 |
| GQ-20-R01 | 7140202SN | **7140202SN** [Đoạn 7] | Có | 4 |
| GQ-20-R02 | 7140202SN | **7140202SN** [Đoạn 7] | Có | 4 |
| GQ-20-R03 | 7140202SN | **7140202SN** [Đoạn 7] | Có | 4 |
| GQ-21-R03 | 140 vs 100, chênh lệch 40 | 140 vs 100, chênh lệch **40** [Đoạn 13, 14] | Có | 4 |
| GQ-22-R01 | 230 (265 − 35) | 265 − 35 = 230 [Đoạn 6, 7] | Có | 4 |
| GQ-22-R02 | 230 (265 − 35) | 265 − 35 = 230 [Đoạn 6, 7] | Có | 4 |
| GQ-22-R03 | 230 (265 − 35) | $265 − 35 = 230$ [Đoạn 6, 7] | Có | 4 |

**Tất cả 33 lượt thành công đạt 4/4 (29 lượt gốc + 4 lượt retry).** Không phát hiện lượt nào không đủ căn cứ. Không cần sửa điểm.

### 4 luot HTTP 503

| Test ID | Phân loại | Chấm rubric | Lý do |
|---------|-----------|-------------|-------|
| GQ-21-R01 | ERR_MODEL | Không chấm | HTTP 503, không có câu trả lời AI |
| GQ-12-R02 | ERR_MODEL | Không chấm | HTTP 503, không có câu trả lời AI |
| GQ-14-R02 | ERR_MODEL | Không chấm | HTTP 503, không có câu trả lời AI |
| GQ-21-R02 | ERR_MODEL | Không chấm | HTTP 503, không có câu trả lời AI |

Theo `docs/rubric_cham.md` dòng 23: lỗi mô hình/LLM = `ERR_MODEL`. Không tính là hallucination hoặc câu trả lời sai nội dung.

---

## 5. Giai đoạn D – Kiểm tra phép toán thống kê

`test_statistics.csv` đã được tạo và khớp với `test_execution_log.csv` và kết quả rubric.

| Mã câu | Thành công | Lỗi | Tổng điểm | Điểm TB quy đổi |
|--------|-----------|-----|-----------|-----------------|
| GQ-12 | 3 | 1 | 12 | 3.00 |
| GQ-13 | 3 | 0 | 12 | 4.00 |
| GQ-14 | 3 | 1 | 12 | 3.00 |
| GQ-15 | 3 | 0 | 12 | 4.00 |
| GQ-16 | 3 | 0 | 12 | 4.00 |
| GQ-17 | 3 | 0 | 12 | 4.00 |
| GQ-18 | 3 | 0 | 12 | 4.00 |
| GQ-19 | 3 | 0 | 12 | 4.00 |
| GQ-20 | 3 | 0 | 12 | 4.00 |
| GQ-21 | 3 | 2 | 12 | 2.40 |
| GQ-22 | 3 | 0 | 12 | 4.00 |
| **TỔNG** | **33** | **4** | **132** | **3.57** |

Kiểm tra công thức:
- Tổng điểm = 33 × 4 = 132 ✓
- Điểm tối đa = 37 × 4 = 148 ✓
- Điểm quy đổi trung bình = 132/148 = 0.8919 → 3.57/4 ✓
- Điểm TB trên phản hồi hợp lệ = 132/33 = 4.00 ✓
- Tỷ lệ thành công = 33/37 = 89.19% ✓
- Tỷ lệ lỗi = 4/37 = 10.81% ✓
- 11/11 câu có ít nhất 3 phản hồi chấm được ✓

**Kết quả kiểm tra thống kê: PASS.** `test_statistics.csv` nhất quán với execution log và rubric.

---

## 6. Giai đoạn E – Kiểm tra verify_integrity.py

Đã tạo `test_results.csv` theo schema của kế hoạch kiểm thử và chạy lại
`scripts/verify_integrity.py`.

Kết quả xác minh thực tế:

- 11 câu hỏi, từ GQ-12 đến GQ-22.
- 37 lượt thực thi (33 lượt gốc + 4 lượt retry), không thiếu lượt.
- 33 lượt PASS (29 lượt gốc + 4 lượt retry).
- 4 lượt FAIL do lỗi dịch vụ HTTP 503 ban đầu (GQ-21-R01, GQ-12-R02, GQ-14-R02, GQ-21-R02), giữ nguyên, không đổi thành PASS.
- 4 lỗi dịch vụ được ghi nhận và có bằng chứng tương ứng.
- 0 TIMEOUT, 0 NEEDS_REVIEW.

Quy ước đếm PASS / FAIL / ERROR (verify_integrity.py):

- `PASS` (33): từ `test_results.csv`, cột `Result = PASS` — 29 lượt gốc EXECUTED_OK + 4 lượt retry PASS (tất cả 33 phản hồi chấm được).
- `FAIL` (4): từ `test_results.csv`, cột `Result = FAIL` — 4 lượt lỗi dịch vụ HTTP 503 ban đầu, giữ nguyên.
- `ERROR` (4): từ `test_execution_log.csv`, cột `Execution_Status = ERROR` — cùng 4 lượt lỗi dịch vụ HTTP 503 ban đầu, đếm từ tệp log khác.
- 4 FAIL và 4 ERROR là **cùng 4 dòng**, không phải 8 dòng riêng biệt; không đếm trùng. Tổng lần thử = 33 PASS + 4 FAIL = 37.

Kết quả chạy script:

`INTEGRITY OK: 11 questions, 33 initial runs (37 total log rows), PASS=33, FAIL=4, ERROR=4 (ERROR log rows map 1:1 to FAIL service-error rows, not additional rows), TIMEOUT=0, NEEDS_REVIEW=0`

---

## 7. Giai đoạn F – Phân tích lỗi dịch vụ

### 7.1 Danh sach 4 loi HTTP 503

| Test ID | Thoi gian | Response time | Error code | Chi tiết |
|---------|-----------|---------------|------------|-----------|
| GQ-21-R01 | 2026-12-17 00:01:15 | 1.091s | LLM_UNAVAILABLE | Gemini API trả lỗi HTTP 503 |
| GQ-12-R02 | 2026-12-17 00:01:36 | 8.703s | LLM_UNAVAILABLE | Gemini API trả lỗi HTTP 503 |
| GQ-14-R02 | 2026-12-17 00:02:02 | 1.676s | LLM_UNAVAILABLE | Gemini API trả lỗi HTTP 503 |
| GQ-21-R02 | 2026-12-17 00:03:18 | 0.874s | LLM_UNAVAILABLE | Gemini API trả lỗi HTTP 503 |

Tất cả 4 file error JSON tại `evidence/service_errors/*_error.json` đã được đọc và khớp với execution log.

### 7.2 Phan tai GQ-21 (2/3 luot HTTP 503)

- GQ-21-R01: ERROR, 1.091s
- GQ-21-R02: ERROR, 0.874s
- GQ-21-R03: EXECUTED_OK, **24.636s** (giá trị xác nhận từ execution log, không tự sửa)

GQ-21-R03 trả lời đúng: 140 vs 100, chênh lệch 40, có căn cứ [Đoạn 13, 14].

**Bằng chứng hỗ trợ giả thuyết rate limit/transient failure:**
- GQ-21 là câu tổng hợp (so sánh 2 chỉ tiêu từ 2 ngành), có thể tạo payload ngữ cảnh lớn hơn.
- R03 thành công nhưng mất 24.636s (cao nhất toàn đợt, gấp 5-10 lần các lượt khác).
- GQ-12-R02 và GQ-14-R02 cũng bị 503 nhưng chỉ 1/3 lượt mỗi câu, không chứng minh tập trung tập trung hoàn toàn ở GQ-21.

**Kết luận:** Đây là giả thuyết, chưa có log server/Gemini API xác nhận nguyên nhân gốc. Cần quản lý Railway kiểm tra log.

**Kết quả phân tích lỗi dịch vụ:** 4 lỗi được phân loại ERR_MODEL, không chấm rubric, không tính là câu trả lời sai. Bằng chứng lưu bằng chứng đầy đủ.

---

## 8. Giai đoạn G – Rà soát report.md

`report.md` đã được kiểm tra và đáp ứng tất cả yêu cầu:

| Yêu cầu | Trạng thái |
|---------|------------|
| Thông tin nhiệm vụ và phạm vi | Có |
| Môi trường kiểm thử | Có (`https://hcmuehub.online`, v0.7.0) |
| Phương pháp thực hiện | Có |
| Số lượng test case và lượt | 11 câu, 37 lượt thực thi (33 thành công + 4 lỗi dịch vụ) |
| Bảng kết quả 11 câu hỏi | Có |
| Kết quả chấm rubric | Có (29 x 4/4) |
| Phân tích 4 lỗi HTTP 503 | Có |
| Hạn chế và rủi ro | Có |
| Danh sách bằng chứng | Có |
| Kết luận | Có (không khẳng định chất lượng cuối cùng) |

Ghi chú quan trọng trong report.md:
- Model production: `UNCONFIRMED_SERVER_GEMINI_MODEL` ✓
- Không xác nhận model cụ thể khi chưa có bằng chứng ✓
- `dataset_verified=false` là hardcode tại `app/main.py:179`, không diễn giải thành retrieval đã xác minh ✓
- Chưa xác nhận nguyên nhân gốc của HTTP 503 ✓
- Không tuyên bố hệ thống production đạt chất lượng tổng thể chỉ từ 33 phản hồi thành công ✓

**Kết quả kiểm tra báo cáo: PASS.**

---

## 9. Giai đoạn H – Kết quả bàn giao

### FILE FINAL_AUDIT.md

File này là `FINAL_AUDIT.md` tại `docs/BaoChau/AI_Testing_GQ12_GQ22/`.

### Artifact da xac minh

| File | Trạng thái |
|------|------------|
| `test_execution_log.csv` | 37 bản ghi (33 lượt gốc + 4 lượt retry), khớp với bằng chứng ✓ |
| `test_statistics.csv` | Nhất quán với log và rubric ✓ |
| `report.md` | Nhất quán với tất cả artifact ✓ |
| 33 raw output `.md` thành công | Đã đối chiếu; các phản hồi được chấm PASS có căn cứ ✓ |
| 4 error JSON | Tất cả HTTP 503, ERR_MODEL ✓ |
| `run_metadata.json` | Có, model UNCONFIRMED ✓ |

### Kết quả đối chiếu 33 lượt

| Tiêu chí | Kết quả |
|----------|---------|
| Execution records | 37/37 (33 gốc + 4 retry) |
| Raw/error evidence matched | 37/37 |
| Rubric reviews completed | 33/33 |
| Statistics consistency | PASS |
| Report consistency | PASS |
| Integrity verification | PASS (script đã chạy thành công) |
| Production model | UNCONFIRMED |
| HTTP 503 root cause | UNCONFIRMED |

### Git changes

Hồ sơ kiểm thử gốc đã được commit và push lên nhánh `feat/ai-testing-gq12-gq22-baochau` (PR #36). Tại thời điểm cập nhật audit, các file sau có thay đổi cục bộ để xử lý góp ý về điều kiện PASS và tính nhất quán của audit:

| File | Trạng thái |
|------|------------|
| `test_plan.md` | Đã cập nhật điều kiện PASS theo bốn thuộc tính rubric; đang chờ commit/push |
| `report.md` | Đã đồng bộ điều kiện PASS, số liệu và trạng thái hồ sơ; đang chờ commit/push |
| `scripts/verify_integrity.py` | Đã đồng bộ logic kiểm tra PASS với rubric; đang chờ commit/push |
| `FINAL_AUDIT.md` | Đang cập nhật thông tin nhánh, trạng thái Git và kết luận audit; đang chờ commit/push |

Các file sao lưu `.bak` và các file `golden_*_before_*` không thuộc phạm vi PR #36, không được đưa vào commit. `.env` không được đưa vào hồ sơ hoặc commit.

---

### Viec can quan ly Railway xac nhan

2. Xác nhận tên `GEMINI_MODEL` production (thay cho `UNCONFIRMED_SERVER_GEMINI_MODEL`).
3. Kiểm tra log Gemini API để xác nhận nguyên nhân HTTP 503 (rate limit/quota/throttling).
4. Xem xét đánh dấu `dataset_verified=true` sau khi tài liệu nguồn được xác minh.
5. `dataset_verified=false` là giá trị API `/health` trả về, không suy diễn trạng thái nguồn.

---

### FINAL AUDIT RESULT

- Execution records: 37/37 (33 gốc + 4 retry)
- Raw/error evidence matched: 37/37
- Rubric reviews completed: 33/33
- Statistics consistency: PASS
- Report consistency: PASS
- Integrity verification: PASS
- Production model: UNCONFIRMED
- HTTP 503 root cause: UNCONFIRMED
- Git changes: hồ sơ gốc đã có trên nhánh PR #36; bốn file hiệu chỉnh audit/rubric hiện đang chờ commit/push.
- Commit/push: hồ sơ gốc đã push; các hiệu chỉnh trong lần rà soát này chưa được commit/push.

**Kết luận:** Hồ sơ kiểm thử GQ-12 → GQ-22 đã được audit đầy đủ. 33/33 phản hồi chấm được đạt Pass, tất cả chấm 4/4 theo rubric; 4 lỗi HTTP 503 (ERR_MODEL) đã lưu bằng chứng, giữ nguyên, không đổi thành PASS. Tổng 37 lượt thực thi, 11/11 câu đều có ít nhất ba phản hồi độc lập. Chưa khẳng định chất lượng cuối cùng do model production chưa được xác nhận và nguyên nhân HTTP 503 chưa được quản lý Railway xác minh.
