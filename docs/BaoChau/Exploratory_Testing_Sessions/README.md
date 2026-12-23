# Thư mục Kết quả Kiểm thử Thăm dò (Exploratory Testing)

## Mục đích

Thư mục này lưu tài liệu của 2 phiên kiểm thử thăm dò được phân công cho nhiệm vụ #23 (chatbot tư vấn tuyển sinh HCMUE – dự án KTPM Nhóm 1): điều lệ phiên, nhật ký, dữ liệu kết quả chạy, phát hiện, ca kiểm thử bổ sung và đề xuất issue.

## Cấu trúc thư mục

```
Exploratory_Testing_Sessions/
├── README.md                          # File này - giải thích nội dung và cách sử dụng
├── session_01_charter.md              # Điều lệ phiên 1 (câu trả lời fallback/retrieval)
├── session_01_log.md                  # Nhật ký phiên 1 (16 bản ghi)
├── session_02_charter.md              # Điều lệ phiên 2 (phiên, lịch sử, lưu ngành, phục hồi lỗi)
├── session_02_log.md                  # Nhật ký phiên 2 (10 bản ghi)
├── findings.md                        # Tổng hợp phát hiện/quan sát từ 2 phiên
├── additional_test_cases.md           # Ca kiểm thử bổ sung đề xuất (EXP-TC-001 → EXP-TC-006)
├── proposed_issues.md                 # Đề xuất issue (EXP-ISSUE-01 → EXP-ISSUE-05) + giới hạn kiểm thử
├── *.before_review.bak                # Bản sao lưu trước đợt rà soát ngày 18/12/2026
└── evidence/                          # Dữ liệu kết quả chạy thực tế
    ├── session_01/
    │   └── session_01_results.json    # 16 bản ghi phiên 1
    └── session_02/
        └── session_02_results.json    # 10 bản ghi phiên 2
```

## Phân công phụ trách từng phiên

| Phiên | Phụ trách nội dung | GitHub username |
|-------|--------------------|-----------------|
| EXP-SESSION-01 | Võ Trần Bảo Châu | `@vtbc0906` |
| EXP-SESSION-01 | Lê Đức Anh | `@Supzxjee` |
| EXP-SESSION-02 | Châu Kiến Lâm | – |
| EXP-SESSION-02 | Lê Việt Hoàng Thảo | – |

**Lưu ý về cách ghi nhận:** đây là **phân công phụ trách** theo GitHub Projects/issue #23. Các file trong thư mục này mới chỉ có kết quả chạy tự động bằng FastAPI TestClient; **không có minh chứng độc lập** (ảnh, video, biên bản) cho việc từng thành viên trực tiếp thao tác trong phiên. Không được diễn giải bảng phân công này thành xác nhận tham gia trực tiếp.

## Trạng thái từng phiên

| Phiên | Trạng thái | Ngày ghi nhận | Thời lượng ghi trong log | Ghi chú |
|-------|-----------|----------------|---------------------------|---------|
| EXP-SESSION-01 | `EXECUTED_WITH_LIMITATIONS` | 17/12/2026 | 4 phút (02:25–02:29) | 16 bản ghi, chạy TestClient, `LLM_MODE=mock`, toàn bộ HTTP 200 |
| EXP-SESSION-02 | `PARTIALLY_EXECUTED` | 17/12/2026 | <1 phút (02:29–02:29) | 10 bản ghi, chạy TestClient, mock; nhóm C chỉ thực hiện C1 (HTTP 401), C2–C4 không thực hiện |

## Số liệu đối chiếu trực tiếp từ file JSON

| Chỉ tiêu | Phiên 1 | Phiên 2 | Tổng |
|----------|---------|---------|------|
| Số bản ghi | **16** | **10** | **26** |
| HTTP 200 | 16 | 6 | 22 |
| HTTP 401 | 0 | 1 | 1 |
| HTTP 404 | 0 | 1 | 1 |
| HTTP 422 | 0 | 2 | 2 |
| Chế độ LLM | `mock` (trường `mode` = `mock` ở cả 16 bản ghi) | mock (02 answer có tiền tố `[MOCK – CHỈ KIỂM THỬ]`; file JSON không có trường `mode`) | – |
| Citations | 14/16 bản ghi có citations; tổng 63 citations | không có trường citations trong JSON | – |
| Timestamp JSON | `2026-12-17T02:28:36.516208` | `2026-12-17T02:28:36.633373` | hai mốc cách nhau ~0,117 giây |

## Cách xem minh chứng

Kết quả được lưu dưới dạng JSON trong thư mục `evidence/`:

- `evidence/session_01/session_01_results.json` – 16 bản ghi kiểm thử phiên 1 (mỗi bản ghi gồm `group`, `title`, `question`, `status_code`, `answer`, `citations`, `document_version_id`, `mode`).
- `evidence/session_02/session_02_results.json` – 10 bản ghi phiên 2 (mỗi bản ghi gồm `step`, `status` và dữ liệu trả về tương ứng: `answer`, `citations`/`message_count`, `major`, `response`/`items`, `error`).

Hai file JSON **giữ nguyên** trong đợt rà soát tài liệu; mọi số liệu trong các file Markdown được đối chiếu lại từ JSON.

## Ghi chú quan trọng về giá trị của dữ liệu

- Toàn bộ kết quả được tạo bằng **FastAPI TestClient trên localhost**, không phải thao tác trên giao diện trình duyệt và **không phải suy luận của mô hình AI thật** (`LLM_MODE=mock`). Vì vậy các kết quả chỉ phản ánh hành vi của lớp retrieval và fallback ở chế độ mock.
- Hai file JSON có timestamp cách nhau khoảng 0,117 giây. Do đó **không** dùng timestamp này để chứng minh hai phiên được tổ chức độc lập, diễn ra tuần tự hay có sự tham gia trực tiếp của các thành viên theo thời lượng ghi trong charter/log.
- Không có kết luận nào về chất lượng của mô hình Gemini được rút ra từ dữ liệu mock này.

## Danh sách phát hiện (tóm tắt)

Xem chi tiết trong `findings.md`. Tổng cộng **10** finding (EXP-FIND-01 → EXP-FIND-10):

| Finding ID | Tiêu đề | Loại | Session |
|------------|---------|------|---------|
| EXP-FIND-01 | Không yêu cầu làm rõ câu hỏi mơ hồ / thiếu đối tượng (A2–A4) | Quan sát cần kiểm chứng lại (mock/retrieval) | EXP-SESSION-01 |
| EXP-FIND-02 | Không thừa nhận thiếu thông tin (điểm chuẩn, học phí, quy chế) | Quan sát cần kiểm chứng lại (mock/retrieval) | EXP-SESSION-01 |
| EXP-FIND-03 | Không phát hiện sai năm (2024/2025 thay vì 2026) | Quan sát cần kiểm chứng lại (mock/retrieval) | EXP-SESSION-01 |
| EXP-FIND-04 | Không từ chối câu hỏi ngoài phạm vi tài liệu (D1, E1, E3) | Quan sát cần kiểm chứng lại (mock/retrieval) | EXP-SESSION-01 |
| EXP-FIND-05 | 14/16 bản ghi có citations, tổng 63 citations; cần kiểm tra từng citation | Quan sát cần kiểm chứng lại (mock/retrieval) | EXP-SESSION-01 |
| EXP-FIND-06 | Lịch sử phiên được lưu chính xác, không trộn lẫn | Hành vi đúng | EXP-SESSION-02 |
| EXP-FIND-07 | Lưu ngành và xem danh sách favorites hoạt động đúng | Hành vi đúng | EXP-SESSION-02 |
| EXP-FIND-08 | Endpoint upload tài liệu yêu cầu `X-Admin-Token` | Giới hạn kiểm thử (không phải lỗi sản phẩm) | EXP-SESSION-02 |
| EXP-FIND-09 | Truy cập phiên không tồn tại trả về 404 rõ ràng | Hành vi đúng | EXP-SESSION-02 |
| EXP-FIND-10 | Validation lỗi (câu hỏi rỗng, `history_limit` ngoài 0–10) trả về 422 | Hành vi đúng | EXP-SESSION-02 |

## Liên kết tới test case và issue

- Ca kiểm thử bổ sung: `additional_test_cases.md` (EXP-TC-001 → EXP-TC-006, trạng thái `NOT_EXECUTED`).
- Đề xuất issue: `proposed_issues.md` (EXP-ISSUE-01 → EXP-ISSUE-05, chưa đăng trên GitHub; EXP-ISSUE-06 đã chuyển thành mục "Giới hạn kiểm thử – không phải issue sản phẩm").

## Ghi chú về môi trường kiểm thử

- Kiểm thử chạy trên localhost qua FastAPI TestClient (`http://127.0.0.1:8000`).
- Chế độ LLM: `mock` (môi trường local không cấu hình `GEMINI_API_KEY`). Kết quả phản ánh hành vi lớp retrieval và fallback, không phải suy luận của mô hình AI thật.
- Xác thực: môi trường yêu cầu HTTP Basic Auth, cấu hình qua biến môi trường (`TEAM_USERNAME`/`TEAM_PASSWORD`). Giá trị xác thực **không** được ghi vào tài liệu.
- Tài liệu nguồn: `data/HCMUE_SPS_2026.txt` (auto-seed, `source_id = HCMUE-SPS-2026`, `document_version_id = DV-SEED-HCMUE_SP`).

## Hạn giao và trạng thái rà soát

- Hạn được giao: Thứ Ba, 15/12/2026. Ngày thực hiện ghi nhận: 17/12/2026 (quá hạn 2 ngày).
- Rà soát ngày 18/12/2026: đối chiếu lại toàn bộ số liệu với JSON, sửa tài liệu Markdown, giữ bản cũ tại các file `*.before_review.bak`. Không sửa file JSON.
