# Kiểm thử AI GQ-23 đến GQ-33 — issue #21

Lê Đức Anh tiếp nhận phần việc trước đây giao Thảo. Codex hỗ trợ thực thi và chấm. Reviewer Lê Đức Anh. Đức Anh đã duyệt đăng hồ sơ và tạo issue DA-AI-05.

## Kết quả đợt chính và chạy lại

| Phạm vi | Số lượt | Pass | Fail nội dung | Fail dịch vụ |
|---|---:|---:|---:|---:|
| Đợt chính, 11 câu × 3 | 33 | 29 | 3 | 1 |
| Chạy bổ sung GQ-29-R1 | 1 | 1 | 0 | 0 |
| Tổng log được giữ | 34 | 30 | 3 | 1 |

Đợt chính đạt 29/33 (87,9%) khi tính cả lỗi dịch vụ là chưa đạt. Sau lượt bổ sung riêng, có 33 phản hồi AI đọc được, trong đó 30/33 đạt nội dung và thuộc tính áp dụng (90,9%). Tỷ lệ có phản hồi thành công là 33/34 (97,1%). Lượt chạy lại không thay hoặc xóa log lỗi gốc.

Mỗi câu có ba phản hồi AI để chấm nội dung sau bổ sung. GQ-29 có thêm log 503, tổng bốn lần gửi. GQ-24 có đủ ba phản hồi nhưng đều thiếu một ngành.

## Kết quả theo câu

| Mã | Lượt chính | Pass chính | Fail nội dung | Fail dịch vụ | Chạy lại Pass | Phản hồi AI chấm được |
|---|---:|---:|---:|---:|---:|---:|
| GQ-23 | 3 | 3 | 0 | 0 | 0 | 3 |
| GQ-24 | 3 | 0 | 3 | 0 | 0 | 3 |
| GQ-25 | 3 | 3 | 0 | 0 | 0 | 3 |
| GQ-26 | 3 | 3 | 0 | 0 | 0 | 3 |
| GQ-27 | 3 | 3 | 0 | 0 | 0 | 3 |
| GQ-28 | 3 | 3 | 0 | 0 | 0 | 3 |
| GQ-29 | 3 | 2 | 0 | 1 | 1 | 3 |
| GQ-30 | 3 | 3 | 0 | 0 | 0 | 3 |
| GQ-31 | 3 | 3 | 0 | 0 | 0 | 3 |
| GQ-32 | 3 | 3 | 0 | 0 | 0 | 3 |
| GQ-33 | 3 | 3 | 0 | 0 | 0 | 3 |

## Phát hiện cần xem

GQ-24 ở cả ba lượt chỉ nêu Giáo dục Đặc biệt 7140203 và Sư phạm Địa lý 7140219. PDF còn có Sư phạm công nghệ 7140246, 50 chỉ tiêu. Hai mục đã nêu đúng và có nguồn, danh sách thiếu mục thứ ba. Bản nháp [DA-AI-05](DuThaoIssue/DA-AI-05.md) có bước tái hiện, Expected/Actual và minh chứng, đã được Đức Anh duyệt tạo issue trên GitHub.

GQ-29-2 nhận HTTP 503 từ Gemini. Ứng dụng xử lý thành LLM_UNAVAILABLE và không lưu hội thoại dở. Lượt bổ sung GQ-29-R1 thành công. Xem [lỗi dịch vụ và chạy lại](LoiDichVu_VaChayLai.md).

## Cách chấm

Chấm theo bốn thuộc tính đã lưu trước khi chạy trong ThietKe/KeHoachCham_TruocChay.json: đúng thông tin, nguồn hỗ trợ, không bịa và hành vi phù hợp. Lượt đạt khi mọi thuộc tính áp dụng đều đạt. Không dùng HTTP 200 để chấm nội dung.

- 18 phản hồi có khẳng định dữ kiện đã được đối chiếu đoạn dẫn, metadata nguồn/phiên bản và PDF. Cả 18 đạt nguồn đối với dữ kiện đã nêu. Ba lượt GQ-24 vẫn Fail vì danh sách thiếu ngành.
- 15 phản hồi chỉ nêu thiếu căn cứ, không khẳng định dữ kiện. Nguồn ghi N/A có lý do, không tự gán Pass nguồn.
- Lượt 503 không có đáp án AI để chấm, các thuộc tính ghi Không chấm và kết quả chung Fail dịch vụ.
- Đã đọc phản hồi gốc, nguồn truy xuất và phần dẫn trong cả 34 log. Các kiểm tra tự động đối soát số liệu/metadata được dùng hỗ trợ việc chấm.

## Môi trường và nguồn

- Mã nguồn cố định `6f6e597e23e3d0fd486eb4cf329ba7518387800b`, API 0.7.0.
- Nhà cung cấp thực tế Google Gemini, modelVersion `gemini-3.5-flash-lite` quan sát trực tiếp từ provider JSON ở 33 lượt thành công. Có tổng 34 request nhà cung cấp, 33 HTTP 200 và một HTTP 503.
- temperature=0.1, maxOutputTokens=2048. Prompt đầy đủ và phiên bản thư viện ở AI/environment.json. Mỗi lượt dùng session_id mới, history_limit=0, history gửi vào answer rỗng và provider contents chỉ chứa một lượt user.
- Chạy ứng dụng cục bộ bằng TestClient, SQLite tạm, gọi Gemini thật qua hàm answer gốc. Các wrapper chỉ ghi quan sát request/response và truy xuất, không sửa input chuẩn, prompt, kết quả hoặc logic ứng dụng.
- AUTO_SEED=0. Bản TXT nguồn đã đối chiếu với PDF được upload, verify và activate trong DB QA riêng. Retry dùng DB mới và được ghi ở environment-R1.json.
- PDF 39 trang có SHA-256 `0569b6284548f5e82fd38d83e77033d507fd6a4d3414dc676151d26395efbabd`. TXT nguồn có SHA-256 `fdc467cd5036e87d0444e170bc7ec595d45beefa9eb8fc8e874f5f7946861f1c`. Cùng các hash đã dùng khi review bộ 43 câu.
- Đã đối chiếu các trang tham chiếu và tìm kiếm toàn PDF với chuẩn hóa NFC/khoảng trắng. Các câu điểm chuẩn, học phí, Suzuki và tổng khuôn viên được giới hạn theo nội dung PDF.
- Tài khoản website và DB website không được dùng trong lượt này. Không lưu API key hoặc header xác thực vào hồ sơ.

## Các tệp chính

- BangCham.csv và BangCham.json: 34 dòng chấm, gồm cả lỗi dịch vụ và retry.
- AI/GQ-xx-n.json: input, output ứng dụng, request/response provider, nguồn truy xuất, lịch sử và thời gian.
- AI/environment.json, AI/environment-R1.json: cấu hình và phiên bản nguồn của từng đợt.
- ThietKe/GQ_23_33.json: câu hỏi, Expected và tiêu chí nguyên văn từ bộ đã chốt.
- source_manifest.json và source/: hash, bản mã và nguồn dùng để chạy.
- DuThaoIssue/DA-AI-05.md: nội dung lỗi đã được Đức Anh duyệt đăng.

## Chạy lại

Dùng môi trường Python đã cài source/requirements.txt. Cấu hình Gemini bằng .env cục bộ hoặc biến môi trường, giữ thông tin xác thực ở máy. Từ thư mục hồ sơ, chọn thư mục output mới.

```text
python ChayLai/run_golden.py --config-env .env --out ket_qua_chay_lai
```

Script dùng bản mã đóng băng trong source/. Các input và Expected được sao chép từ gói hồ sơ trước khi chạy. Lệnh chạy lại gọi AI thật và tạo log mới. run_primary_original.py giữ nguyên mã công cụ đã dùng cho đợt chính, có đường dẫn của môi trường gốc để đối chiếu.

## Trạng thái bàn giao

Đã thực hiện đủ GQ-23…33, có đủ ba phản hồi AI/câu để chấm nội dung và lưu thêm lỗi dịch vụ gốc. Phần thiết kế/Expected giữ nguyên mã câu và nội dung đã chốt. Hồ sơ và bug report DA-AI-05 đã được Đức Anh duyệt cập nhật GitHub.


## Xuất bản

Các tệp kết quả, bảng chấm, bản nháp issue và trang xem trước giữ nguyên bản đã duyệt. Trạng thái chờ review/chưa đăng trong các bản chụp đó là trạng thái lúc lập hồ sơ. README này ghi trạng thái xuất bản. SHA256.txt đối chiếu các tệp đã đăng. Liên kết issue lỗi được ghi trong ghi chú bàn giao tại issue #21.
