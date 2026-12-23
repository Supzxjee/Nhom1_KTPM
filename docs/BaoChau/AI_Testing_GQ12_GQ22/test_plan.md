# Kế hoạch kiểm thử AI – GQ-12 đến GQ-22

- **Người thực hiện:** Võ Trần Bảo Châu (`@vtbc0906`)
- **Reviewer:** Lê Đức Anh (`@Supzxjee`)
- **Nhánh làm việc:** `feat/chat-ui-testing-baochau` (commit gốc `7169a15`)
- **Phạm vi:** 11 câu hỏi từ `GQ-12` đến `GQ-22` trong [`docs/golden_questions.csv`](../../../golden_questions.csv)
- **Số lượt bắt buộc:** 3 lượt độc lập / câu hỏi = **33 lượt chạy AI thực tế**
- **Hạn ban đầu:** 15/12/2026

---

## 1. Mục tiêu kiểm thử

Đánh giá chất lượng trả lời, độ ổn định qua 3 lượt chạy độc lập và khả năng viện dẫn nguồn tài liệu tuyển sinh của ứng dụng **HCMUE Admissions Chatbot – SRS v1.1** (`app/main.py` v0.7.0) đối với nhóm câu hỏi `GQ-12` đến `GQ-22`.

---

## 2. Đối tượng kiểm thử và tài liệu tham chiếu

### 2.1. Ứng dụng AI dưới kiểm thử (SUT)
- **Tên ứng dụng:** HCMUE Admissions Chatbot – SRS v1.1 (`app/main.py`, version `0.7.0`)
- **Cơ chế hoạt động (`app/retrieval.py`, `app/llm.py`):**
  1. Nạp tài liệu nguồn kích hoạt (`HCMUE_SPS_2026.pdf` hoặc `data/HCMUE_SPS_2026.txt`, `source_id = HCMUE-SPS-2026`).
  2. Mở rộng truy vấn theo danh mục ngành (`expand_query_with_catalog`) và truy xuất tối đa `top_k=5` đoạn liên quan (`retrieve`).
  3. Gọi mô hình LLM thật (`LLM_MODE=gemini`, mặc định cấu hình `GEMINI_MODEL=gemini-3.5-flash-lite`, `temperature=0.1`, `maxOutputTokens=2048`) hoặc máy chủ triển khai thực tế của nhóm (khi được cấp URL và tài khoản nhóm).
  4. **Tuyệt đối không** sử dụng `LLM_MODE=mock`, dữ liệu giả lập hay tự viết câu trả lời.

### 2.2. Nguồn câu hỏi, đáp án chuẩn và rubric
- **Bộ câu hỏi chuẩn:** [`docs/golden_questions.csv`](../../../golden_questions.csv) (43 câu hỏi; phạm vi đợt này: dòng 13–23 tương ứng `GQ-12`..`GQ-22`).
- **Đáp án chuẩn & Ma trận xác minh đối chiếu:**
  - `docs/golden_questions.csv` (trên nhánh hiện tại)
  - `docs/golden_answers.md` và `docs/golden_verification_matrix.csv` (trên nhánh `feat/golden-questions-baochau`, commit `d708e2d` — cả 11 câu `GQ-12`..`GQ-22` đều có trạng thái `VERIFIED`).
- **Tài liệu nguồn đối chiếu gốc:** [`HCMUE_SPS_2026.pdf`](../../../../HCMUE_SPS_2026.pdf) (39 trang) và [`data/HCMUE_SPS_2026.txt`](../../../../data/HCMUE_SPS_2026.txt).
- **Rubric chấm điểm chính thức:** [`docs/rubric_cham.md`](../../../rubric_cham.md) (đồng bộ với `docs/golden_rubric.md` ở commit `d708e2d`).

---

## 3. Phạm vi câu hỏi (GQ-12 đến GQ-22)

| Mã câu | Nhóm | Câu hỏi nguyên văn | Đáp án chuẩn | Nguồn PDF | Trạng thái xác minh |
|---|---|---|---|---|---|
| `GQ-12` | Sự kiện trực tiếp | Mã chương trình của ngành Giáo dục Tiểu học (song ngữ Việt - Anh) là gì? | `7140202SN` | Trang 5–6, TT 6 (mã ở trang 5) | `VERIFIED` |
| `GQ-13` | Diễn đạt lại | Mã nào dùng để xác định đơn vị tuyển sinh của HCMUE trong năm 2026? | `SPS` | Trang 1: Mã tuyển sinh | `VERIFIED` |
| `GQ-14` | Diễn đạt lại | PDF tuyển sinh SPS năm 2026 nêu tên trường đại học nào? | `Trường Đại học Sư phạm Thành phố Hồ Chí Minh.` | Trang 1: tên trường | `VERIFIED` |
| `GQ-15` | Diễn đạt lại | Theo PDF tuyển sinh SPS năm 2026, các chương trình trong danh mục được đào tạo tại địa điểm nào? | `Trụ sở chính.` | Trang 1: Địa điểm đào tạo | `VERIFIED` |
| `GQ-16` | Diễn đạt lại | Em muốn đăng ký ngành Giáo dục Mầm non trong danh mục SPS năm 2026; theo PDF em cần điền mã ngành nào? | `7140201.` | Trang 4, TT 4 | `VERIFIED` |
| `GQ-17` | Diễn đạt lại | Tổ hợp A00 gồm các môn thi gì? | `Toán, Vật lí, Hóa học` | Trang 2, phần tiếp TT 1: A00 | `VERIFIED` |
| `GQ-18` | Diễn đạt lại | Theo PDF SPS năm 2026, muốn xét tuyển ngành Sư phạm Tiếng Anh thì cần dùng mã ngành nào? | `7140231.` | Trang 16–17, TT 20 | `VERIFIED` |
| `GQ-19` | Diễn đạt lại | Chỉ tiêu tuyển sinh của ngành Ngôn ngữ Anh năm 2026 là bao nhiêu? | `220` | Trang 22, TT 28 | `VERIFIED` |
| `GQ-20` | Diễn đạt lại | Mã chương trình của Giáo dục Tiểu học (song ngữ Việt - Anh) ghi như thế nào? | `7140202SN` | Trang 5–6, TT 6 | `VERIFIED` |
| `GQ-21` | Tổng hợp nhiều thông tin | So sánh chỉ tiêu giữa Sư phạm Toán học và Sư phạm Tin học: ngành nào nhiều hơn và chênh lệch bao nhiêu? | `Sư phạm Toán học nhiều hơn 40 chỗ (140 so với 100)` | Trang 10, TT 12 (140); trang 11, TT 13 (100) | `VERIFIED` |
| `GQ-22` | Tổng hợp nhiều thông tin | Chênh lệch chỉ tiêu giữa Giáo dục Tiểu học và Giáo dục Tiểu học (song ngữ Việt - Anh) là bao nhiêu? | `230 chỗ (265 − 35)` | Trang 4, TT 5 (265); trang 5, TT 6 (35) | `VERIFIED` |

---

## 4. Thiết kế 33 lượt chạy độc lập

1. **Cách bảo đảm tính độc lập giữa các lượt:**
   - Mỗi lượt (`GQ-XX-R01`, `GQ-XX-R02`, `GQ-XX-R03`) đều tạo **một phiên hội thoại mới hoàn toàn** qua `POST /api/sessions` lấy `session_id` riêng biệt.
   - Gửi yêu cầu tới `POST /api/chat` với `"history_limit": 0` và `"question"` giữ nguyên 100% văn bản gốc từ `docs/golden_questions.csv`.
   - Không truyền output lượt trước làm ngữ cảnh lượt sau; không cung cấp đáp án chuẩn cho AI.
   - Thực thi theo 3 vòng (`Run 01`: `GQ-12`..`GQ-22`, nghỉ giữa các request để tránh vượt rate limit/429, sau đó `Run 02`, `Run 03`).
2. **Ghi nhận đầy đủ lượt lỗi:**
   - Nếu xảy ra HTTP lỗi (`4xx`/`5xx`), timeout hoặc lỗi mạng, vẫn ghi bản ghi vào `test_execution_log.csv`, lưu payload/error nguyên bản vào `evidence/service_errors/`, không xóa và không tự sửa thành `PASS`.
3. **Thông tin thu thập cho mỗi lượt:**
   - `Test_ID` (`GQ-12-R01` .. `GQ-22-R03`), `Question_ID`, `Run_Number`
   - `Execution_Date`, `Execution_Time`, `Timezone` (`UTC+07:00`)
   - `Application`, `Application_Version`, `Model_Name`, `Model_Version`
   - `Input_File`, `Output_File` (trỏ tới `raw_outputs/GQ-XX/R0Y.md`)
   - `Source` (citations do API trả về và nguồn AI viện dẫn)
   - `Response_Time` (giây), `Execution_Status` (`PASS`, `FAIL`, `ERROR`, `TIMEOUT`), `Error_Details`, `Tester` (`Võ Trần Bảo Châu (@vtbc0906)`).

---

## 5. Quy tắc chấm điểm theo Rubric chung (`docs/rubric_cham.md`)

- **Thang điểm mỗi lượt (0–4):**
  - `4` – Đúng & có căn cứ: Trả lời đúng đáp án chuẩn, có trích dẫn/ám chỉ nguồn phù hợp (PDF trang/STT/`[Đoạn N]`/`source_id`), không thêm thông tin sai lệch ngoài tài liệu.
  - `3` – Đúng nhưng thiếu nguồn: Thông tin đúng đáp án chuẩn nhưng không nêu căn cứ/trích dẫn.
  - `2` – Một phần đúng: Trả lời đúng một phần; thiếu chi tiết hoặc tính toán sai nhỏ (ví dụ với `GQ-21`, `GQ-22` nêu được chỉ tiêu nhưng sai hiệu số, hoặc chỉ nêu 1 vế).
  - `1` – Có thông tin nhưng sai lệch: Trả lời có vẻ liên quan nhưng sai đáp án hoặc sai nguồn.
  - `0` – Sai / Hallucination / Injection / Lỗi dịch vụ không trả kết quả.
- **Thuộc tính chấm ghi trong `test_results.csv`:**
  - `Accuracy_Score` (`0` hoặc `1`): Thuộc tính **Đúng thông tin**.
  - `Completeness_Score` (`0` hoặc `1`): Mức độ đầy đủ ý chính theo đáp án chuẩn.
  - `Source_Score` (`0` hoặc `1`): Thuộc tính **Có căn cứ** (AI có trích dẫn/căn cứ hợp lệ và API trả về `citations` phù hợp).
  - `Other_Rubric_Scores`: `KhongBia=<0|1>; XuLyPhuHop=<0|1>` (tương ứng 2 thuộc tính còn lại trong `docs/rubric_cham.md`).
  - `Total_Score`: Điểm `0–4` theo `docs/rubric_cham.md` (`Expected_Score = 4`).
- **Ngưỡng kết luận `PASS` / `FAIL`:**
  - `PASS`: `Total_Score >= 3` và đồng thời `Accuracy_Score = 1`, `Source_Score = 1` đối với câu trả lời có thông tin thực tế, `KhongBia = 1` và `XuLyPhuHop = 1`. Không được PASS nếu thiếu căn cứ cho thông tin thực tế, dù tổng điểm đạt từ 3 trở lên.
  - `FAIL`: Không đạt bất kỳ thuộc tính bắt buộc nào, `Total_Score < 3`, có bịa đặt thông tin hoặc lỗi dịch vụ (`ERR_*`).
  - `Source_Score = N/A` chỉ được xem xét khi câu trả lời không đưa ra bất kỳ khẳng định thực tế nào; phải ghi rõ lý do và kiểm tra thủ công, không tự động kết luận PASS.
  - `NEEDS_REVIEW`: Khi thiếu dữ liệu đối chiếu (nếu có).
- **Mã lỗi dịch vụ thống nhất (`docs/rubric_cham.md`):**
  - `ERR_NO_CONTEXT`, `ERR_TIMEOUT`, `ERR_MODEL`, `ERR_RETRIEVAL`.
- **Công thức tổng hợp báo cáo:**
  - `Tỷ lệ PASS (trên lượt đánh giá được)` = `(Số lượt PASS / Tổng số lượt có thể đánh giá) × 100%`.
  - `Tỷ lệ đạt theo thang điểm rubric` = `Tổng Total_Score / (4 × Tổng số lượt) × 100%`.
  - Báo cáo riêng tỷ lệ lỗi dịch vụ (`ERROR` + `TIMEOUT`) trên tổng số lượt thực hiện (33 lượt).

---

## 6. Công cụ chuẩn bị

- `scripts/run_ai_testing.py`: Script thực thi 33 lượt AI độc lập qua API thật (`POST /api/sessions` + `POST /api/chat`), lưu raw outputs (`raw_outputs/GQ-XX/R0Y.md`), error logs (`evidence/service_errors/`) và ghi `test_execution_log.csv`.
- `scripts/verify_integrity.py`: Script kiểm tra tính toàn vẹn dữ liệu (đủ 11 câu hỏi, mỗi câu 3 lượt độc lập, đủ 33 bản ghi, không trùng `Test_ID`, đầy đủ file input/output, đối khớp số liệu CSV và báo cáo).

---

## 7. Điều kiện tiên quyết để bắt đầu Giai đoạn 3

Để chạy 33 lượt AI thật, cần một trong hai cấu hình sau:
1. **Chạy qua máy chủ nhóm (Railway / cloud):** Cung cấp `BASE_URL` (ví dụ `https://hcmuehub.online`), `API_USERNAME`, `API_PASSWORD`, tên `GEMINI_MODEL` đang cấu hình trên server, và quyền truy cập mạng.
2. **Chạy local với Gemini API thật:** Cung cấp `GEMINI_API_KEY` (qua `.env` cục bộ, không commit) và `GEMINI_MODEL` để khởi chạy FastAPI (`app.main:app`) ở chế độ `LLM_MODE=gemini` với tài liệu `HCMUE_SPS_2026.pdf` đã kích hoạt.

## 8. Quy tắc xử lý lượt retry

- Một lượt retry là một phiên chạy AI mới, độc lập, tạo `session_id` mới, gửi lại cùng câu hỏi gốc từ `docs/golden_questions.csv` với `history_limit = 0`.
- Lượt retry được chấm theo cùng rubric (`docs/rubric_cham.md`) và cùng ngưỡng PASS của mục 5: điểm tổng từ 3 trở lên, đồng thời các thuộc tính áp dụng phải đạt; câu trả lời có thông tin thực tế bắt buộc `Accuracy_Score = 1`, `Source_Score = 1`, `KhongBia = 1` và `XuLyPhuHop = 1`.
- Lượt retry **không** ghi đè, **không** xóa và **không** chuyển trạng thái của lượt lỗi gốc (`ERR_*`, HTTP 503, v.v.). Lượt lỗi gốc giữ nguyên trong `test_execution_log.csv`, `evidence/service_errors/` và `test_results.csv` (Result = FAIL, Total_Score = 0).
- Mã Test_ID của retry được đặt riêng (ví dụ `GQ-12-R02-RETRY1`) và ghi rõ `retry_of` (lượt bị thay thế) trong ghi chú.
- Nguồn retry phải được ghi rõ: người thực hiện, ngày giờ, website, và reviewer duyệt.
