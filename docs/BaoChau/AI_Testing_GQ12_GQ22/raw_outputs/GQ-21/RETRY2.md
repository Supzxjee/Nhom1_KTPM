# Raw Output — GQ-21-R02-RETRY1 (lượt chạy bù)

## 1. Thông tin lượt chạy
- **Test ID:** `GQ-21-R02-RETRY1`
- **Mã câu hỏi:** `GQ-21`
- **Nhóm câu hỏi:** Tổng hợp nhiều thông tin
- **Lượt chạy:** `RETRY1` (lượt chạy bù thay cho `GQ-21-R02` bị HTTP 503; không ghi đè lượt lỗi gốc)
- **Thời gian thực thi:** `2026-12-18T20:05:34.091+07:00`
- **Người thực hiện:** Lê Đức Anh (@Supzxjee) thay phần Bảo Châu, hỗ trợ bởi Codex
- **Ứng dụng:** HCMUE Admissions Chatbot – SRS v1.1
- **Phiên bản ứng dụng / Commit:** `v0.7.0 (repo commit 7169a15)`
- **Model AI:** `UNCONFIRMED_SERVER_GEMINI_MODEL` (/health chỉ trả `llm_mode=gemini`, chưa xác nhận tên model production)
- **Phiên bản model:** `N/A`
- **Cấu hình liên quan:** base_url=https://hcmuehub.online; llm_mode=gemini; history_limit=0; temperature=0.1; maxOutputTokens=2048
- **Session ID:** `e2616128-78fb-4701-aa11-fb4c8475f265` (phiên mới, phân biệt với lượt gốc)
- **Document Version ID:** `DV-SEED-HCMUE_SP`
- **LLM Mode trả về:** `gemini`
- **HTTP Status:** `200`
- **Thời gian phản hồi AI (`/api/chat`):** `1.429s`
- **Tổng thời gian lượt (kèm tạo session):** `N/A (chạy qua website, không quan sát trực tiếp tổng lượt)`
- **Trạng thái thực thi:** `EXECUTED_OK`
- **Nguồn retry:** commit `81a8a0df9fddc2ce81265d91fddae0051282fdd0`, reviewer Lê Đức Anh, chạy trực tiếp website ngày 18/12/2026 thay phần Bảo Châu

## 2. Input nguyên văn
```text
So sánh chỉ tiêu giữa Sư phạm Toán học và Sư phạm Tin học: ngành nào nhiều hơn và chênh lệch bao nhiêu?
```

### Request Payload gửi API (`POST /api/chat`)
```json
{
  "session_id": "e2616128-78fb-4701-aa11-fb4c8475f265",
  "question": "So sánh chỉ tiêu giữa Sư phạm Toán học và Sư phạm Tin học: ngành nào nhiều hơn và chênh lệch bao nhiêu?",
  "history_limit": 0
}
```

## 3. Output nguyên văn từ AI
```text
Dựa trên tài liệu tuyển sinh:

- **Sư phạm Toán học** có số lượng tuyển sinh là **140** chỉ tiêu [Đoạn 13].
- **Sư phạm Tin học** có số lượng tuyển sinh là **100** chỉ tiêu [Đoạn 14].

So sánh giữa hai ngành:

- Ngành **Sư phạm Toán học** có số lượng tuyển sinh nhiều hơn ngành Sư phạm Tin học.
- Mức chênh lệch là: $140 - 100 = 40$ chỉ tiêu.
```

## 4. Nguồn tham chiếu do hệ thống / AI trả về (`citations`)
```json
[
  {
    "source_id": "HCMUE-SPS-2026",
    "document_version_id": "DV-SEED-HCMUE_SP",
    "section": "Đoạn 13"
  },
  {
    "source_id": "HCMUE-SPS-2026",
    "document_version_id": "DV-SEED-HCMUE_SP",
    "section": "Đoạn 14"
  },
  {
    "source_id": "HCMUE-SPS-2026",
    "document_version_id": "DV-SEED-HCMUE_SP",
    "section": "Đoạn 17"
  },
  {
    "source_id": "HCMUE-SPS-2026",
    "document_version_id": "DV-SEED-HCMUE_SP",
    "section": "Đoạn 15"
  },
  {
    "source_id": "HCMUE-SPS-2026",
    "document_version_id": "DV-SEED-HCMUE_SP",
    "section": "Đoạn 18"
  }
]
```

## 5. Thông tin lỗi (nếu có)
```text
Không có
```

## 6. Tham chiếu Golden Answer (để Reviewer đối chiếu sau)
- **Đáp án chuẩn (`docs/golden_questions.csv`):** Sư phạm Toán học nhiều hơn 40 chỗ (140 so với 100)
- **Nguồn tham chiếu chuẩn:** HCMUE_SPS_2026.pdf, trang 10, TT 12 (140); trang 11, TT 13 (100)
- **Ghi chú chấm:** Đủ 140 và 100, xác định Sư phạm Toán nhiều hơn 40, dẫn đủ Đoạn 13/14, PDF trang 10/11 TT 12/13 → chấm 4/4, PASS.
