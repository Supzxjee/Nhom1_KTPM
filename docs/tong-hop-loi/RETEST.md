# Kiểm thử xác nhận (retest) – issue #26

Ngày chạy: 20/12/2026 · Người chạy: Châu Kiến Lâm · Python 3.13 · Không sửa mã ứng dụng.

Có hai loại retest:

1. **Kiểm thử xác nhận sau sửa** – chỉ áp dụng được cho TH-09, lỗi duy nhất đã có commit sửa (`6e4b861`).
2. **Retest xác nhận lỗi còn tồn tại** trên mã hiện tại `main` @ `81a8a0d` cho 8 lỗi đang mở. Chưa lỗi nào có commit sửa nên chưa thể đóng.

## 1. Kiểm thử xác nhận sau sửa – TH-09

Lỗi: câu hỏi tự nhiên về một ngành không truy xuất được đoạn tài liệu của ngành đó. Test hồi quy `tests/test_retrieval_regression.py` (thêm ở `bb29896`) làm CI thất bại; commit `6e4b861` (Lê Đức Anh, "Fix natural-language retrieval v0.7") thêm `expand_query_with_catalog()` và trọng số mã ngành trong `app/retrieval.py`.

Cùng một tài liệu `data/HCMUE_SPS_2026.txt` (SHA-256 bắt đầu `608e3227a6895d85`) và cùng câu hỏi *"Ngành Sư phạm Toán học năm 2026 có bao nhiêu chỉ tiêu và các tổ hợp xét tuyển nào?"*. Đoạn chứa đáp án là Đoạn 13 (`7140209 Sư phạm Toán học 140`).

| Phiên bản | 5 đoạn truy xuất | Có Đoạn 13 | Test hồi quy (4 ca) | CI GitHub Actions |
|---|---|---|---|---|
| `bb29896` – trước sửa | Đoạn 2, 6, 7 | Không | Lỗi thu thập: `ImportError: cannot import name 'expand_query_with_catalog'` | [43620619806](https://github.com/Supzxjee/Nhom1_KTPM/actions/runs/43620619806) – failure |
| `6e4b861` – sau sửa | Đoạn 13, 14, 17, 15, 16 | Có (đứng đầu) | 4/4 Pass | [43621495273](https://github.com/Supzxjee/Nhom1_KTPM/actions/runs/43621495273) – success |
| `81a8a0d` – hiện tại | Đoạn 13, 14, 17, 15, 16 | Có (đứng đầu) | 4/4 Pass | [50302729248](https://github.com/Supzxjee/Nhom1_KTPM/actions/runs/50302729248) – success |

**Kết luận: Đạt – đóng TH-09.** Bản sửa giữ được đến phiên bản hiện tại (không hồi quy). Minh chứng: `retest/xac-nhan-sau-sua/` (đầu dò `probe_truy_xuat.py`, kết quả `*.probe.json`, log và JUnit của test hồi quy từng phiên bản).

## 2. Retest các lỗi đang mở trên `81a8a0d`

Script: `retest/retest_local.py`. Kết quả gốc: `retest/ket-qua/retest_results.json`, log: `retest/ket-qua/retest_log.txt`.

Cách chạy lại (thư mục gốc repo):

```powershell
.\.venv\Scripts\python.exe docs\tong-hop-loi\retest\retest_local.py --out docs\tong-hop-loi\retest\ket-qua
```

| Ca retest | Lỗi | Cách chạy | Kết quả thực tế | Kết luận |
|---|---|---|---|---|
| RT-28 | TH-01 (#28) | uvicorn thật, 1 worker, LLM mock; 20 phiên × 12 yêu cầu lưu song song | 15/20 phiên lưu quá 5 ngành; số ngành lưu được 5–12 (lần chạy thử trước đó: 16/20) | Vẫn lỗi |
| RT-29 | TH-02 (#29) | DB mới, không đặt `AUTO_SEED` | `DV-SEED-HCMUE_SP` = `active` ngay khi khởi động; chat trả 200 thay vì 503 | Vẫn lỗi |
| RT-B03 | TH-08 (BUG-03) | Thay mô hình bằng hàm trả cố định, câu GQ-38 | Fallback có xuống dòng → citations Đoạn 2, 5, 11, 12, 18; fallback nguyên văn (đối chứng) → citations rỗng | Vẫn lỗi, nay tái hiện được 100 % |
| RT-31a | TH-03 (#31) | Retrieval của ứng dụng, câu GQ-01 | 5 đoạn: 14, 17, 15, 18, 13; đoạn chứa "Mã tuyển sinh: SPS" là Đoạn 2 | Vẫn lỗi (tầng truy xuất) |
| RT-31b | TH-03 (#31) | Như trên, câu GQ-02 | 5 đoạn: 2, 5, 11, 12, 18; tên trường nằm ở Đoạn 1 | Vẫn lỗi (tầng truy xuất) |
| RT-32 | TH-04 (#32) | Như trên, câu GQ-04 | Chỉ 5/50 đoạn vào ngữ cảnh; danh mục TT 1–48 trải nhiều đoạn | Vẫn lỗi (tầng truy xuất) |
| RT-37 | TH-07 (#37) | Như trên, câu GQ-24 | 5 đoạn: 2, 3, 7, 8, 20; mã 7140246 nằm ở Đoạn 25 | Vẫn lỗi (tầng truy xuất) |

Các danh sách đoạn trên trùng khớp với ngữ cảnh ghi trong issue #31 và #37 lúc phát hiện, nên nguyên nhân ở tầng truy xuất vẫn còn nguyên.

## 3. Chưa retest được

| Lỗi | Lý do | Cần làm |
|---|---|---|
| TH-05 (#33) | Lỗi nằm ở văn bản Gemini sinh ra (nhắc Đoạn 20 ngoài ngữ cảnh), tần suất 1/3 | Chạy lại GQ-03 ≥ 3 phiên mới với Gemini thật sau khi có bản sửa |
| TH-06 (#34) | Cần Gemini thật để xem có hỏi làm rõ không | Chạy lại BS-05 và câu A3, A4 của phiên thăm dò 1 với Gemini thật |
| TH-03, TH-04, TH-07 (tầng AI) | Cần Gemini thật | Sau khi sửa truy xuất, chạy lại GQ-01, 02, 04, 24 mỗi câu 3 phiên mới |

Phiên này không có khóa Gemini và không đăng nhập máy chủ nhóm, nên không chạy lượt AI thật nào. Không có kết quả mock nào được tính là kết quả AI thật.
