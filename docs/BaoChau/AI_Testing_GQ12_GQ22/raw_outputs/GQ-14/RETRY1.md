# Raw Output — GQ-14-R02-RETRY1 (lượt chạy bù)

## 1. Thông tin lượt chạy
- **Test ID:** `GQ-14-R02-RETRY1`
- **Mã câu hỏi:** `GQ-14`
- **Nhóm câu hỏi:** Diễn đạt lại
- **Lượt chạy:** `RETRY1` (lượt chạy bù thay cho `GQ-14-R02` bị HTTP 503; không ghi đè lượt lỗi gốc)
- **Thời gian thực thi:** `2026-12-18T20:05:03.100+07:00`
- **Người thực hiện:** Lê Đức Anh (@Supzxjee) thay phần Bảo Châu, hỗ trợ bởi Codex
- **Ứng dụng:** HCMUE Admissions Chatbot – SRS v1.1
- **Phiên bản ứng dụng / Commit:** `v0.7.0 (repo commit 7169a15)`
- **Model AI:** `UNCONFIRMED_SERVER_GEMINI_MODEL` (/health chỉ trả `llm_mode=gemini`, chưa xác nhận tên model production)
- **Phiên bản model:** `N/A`
- **Cấu hình liên quan:** base_url=https://hcmuehub.online; llm_mode=gemini; history_limit=0; temperature=0.1; maxOutputTokens=2048
- **Session ID:** `f55ad49e-8404-4fcb-a644-80cddd76f18f` (phiên mới, phân biệt với lượt gốc)
- **Document Version ID:** `DV-SEED-HCMUE_SP`
- **LLM Mode trả về:** `gemini`
- **HTTP Status:** `200`
- **Thời gian phản hồi AI (`/api/chat`):** `4.149s`
- **Tổng thời gian lượt (kèm tạo session):** `N/A (chạy qua website, không quan sát trực tiếp tổng lượt)`
- **Trạng thái thực thi:** `EXECUTED_OK`
- **Nguồn retry:** commit `81a8a0df9fddc2ce81265d91fddae0051282fdd0`, reviewer Lê Đức Anh, chạy trực tiếp website ngày 18/12/2026 thay phần Bảo Châu

## 2. Input nguyên văn
```text
PDF tuyển sinh SPS năm 2026 nêu tên trường đại học nào?
```

### Request Payload gửi API (`POST /api/chat`)
```json
{
  "session_id": "f55ad49e-8404-4fcb-a644-80cddd76f18f",
  "question": "PDF tuyển sinh SPS năm 2026 nêu tên trường đại học nào?",
  "history_limit": 0
}
```

## 3. Output nguyên văn từ AI
```text
Theo tài liệu tuyển sinh năm 2026, trường đại học được nêu tên là **Trường Đại học Sư phạm Thành phố Hồ Chí Minh** [Đoạn 1].
```

## 4. Nguồn tham chiếu do hệ thống / AI trả về (`citations`)
```json
[
  {
    "source_id": "HCMUE-SPS-2026",
    "document_version_id": "DV-SEED-HCMUE_SP",
    "section": "Đoạn 2"
  },
  {
    "source_id": "HCMUE-SPS-2026",
    "document_version_id": "DV-SEED-HCMUE_SP",
    "section": "Đoạn 1"
  },
  {
    "source_id": "HCMUE-SPS-2026",
    "document_version_id": "DV-SEED-HCMUE_SP",
    "section": "Đoạn 3"
  },
  {
    "source_id": "HCMUE-SPS-2026",
    "document_version_id": "DV-SEED-HCMUE_SP",
    "section": "Đoạn 4"
  },
  {
    "source_id": "HCMUE-SPS-2026",
    "document_version_id": "DV-SEED-HCMUE_SP",
    "section": "Đoạn 5"
  }
]
```

## 5. Thông tin lỗi (nếu có)
```text
Không có
```

## 6. Tham chiếu Golden Answer (để Reviewer đối chiếu sau)
- **Đáp án chuẩn (`docs/golden_questions.csv`):** Trường Đại học Sư phạm Thành phố Hồ Chí Minh.
- **Nguồn tham chiếu chuẩn:** HCMUE_SPS_2026.pdf, trang 1: tên trường.
- **Ghi chú chấm:** Đúng tên Trường Đại học Sư phạm Thành phố Hồ Chí Minh, Đoạn 1, PDF trang 1 → chấm 4/4, PASS.
