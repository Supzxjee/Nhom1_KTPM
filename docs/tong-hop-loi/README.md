# Issue #26 – Tổng hợp lỗi, retest và kiểm thử hồi quy

Người thực hiện: Châu Kiến Lâm · 20/12/2026 · Nhánh `Tong-hop-loi` = `Lam-Chau` (`380e49c`) + `main` (`81a8a0d`). Không sửa mã ứng dụng: `app/` giống hệt `main`.

## Kết quả

| Việc cần làm | Kết quả | Tệp |
|---|---|---|
| 1. Nhận lỗi, loại trùng, đủ thông tin | 9 lỗi thật sau khi loại trùng (8 mở, 1 đóng); 14 mục bị loại hoặc gộp, có lý do | [TONG_HOP_LOI.md](TONG_HOP_LOI.md), sheet **BaoCaoLoi** trong `docs/HoSoKiemThu_Nhom01.xlsx` |
| 2. Theo dõi vòng đời, ≥ 1 kiểm thử xác nhận sau sửa | TH-09: sửa ở `6e4b861`, retest Đạt, đóng. 8 lỗi mở: retest 20/12 cho thấy 7 ca chạy được đều vẫn tái hiện | [RETEST.md](RETEST.md), `retest/` |
| 3. Hồi quy trước/sau một thay đổi, phiên bản, CI; 5 Whys | Thay đổi `24f3a0e` → `81a8a0d`: 173 ca, 0 ca đổi kết quả, CI xanh cả hai bên. 5 Whys cho TH-01 (#28) | [HOI_QUY.md](HOI_QUY.md), `hoi-quy/`, [5_WHYS_TH-01.md](5_WHYS_TH-01.md) |
| 4. Đối chiếu mốc 7 lỗi | 9 lỗi thật ≥ 7; 7 đã có issue. Không tính Swag Labs, issue giao việc, lỗi 503 phía Gemini, quan sát chỉ có ở mock | [TONG_HOP_LOI.md](TONG_HOP_LOI.md) mục 3–4 |

## Việc còn lại cần người có quyền GitHub làm

1. Tạo issue TH-08 từ [DuThaoIssue/TH-08_BUG-03.md](DuThaoIssue/TH-08_BUG-03.md), rồi điền số issue vào cột N sheet BaoCaoLoi.
2. (Nên làm) Tạo rồi đóng issue TH-09 từ [DuThaoIssue/TH-09_truy_xuat_v07.md](DuThaoIssue/TH-09_truy_xuat_v07.md) để lỗi đã sửa có bản ghi.
3. Bình luận kết quả retest 20/12 vào các issue #28, #29, #31, #32, #37 (vẫn tái hiện) và #33, #34 (chưa retest được).
4. Đẩy nhánh `Tong-hop-loi` để GitHub Actions chạy CI trên nhánh này.

## Giới hạn

- Không có bản sửa nào cho 8 lỗi đang mở, nên chưa thể retest sau sửa hoặc đóng chúng.
- Không chạy lượt Gemini thật trong đợt này. TH-05 (#33), TH-06 (#34) và phần AI của TH-03, TH-04, TH-07 chưa retest.
- Excel tổng hợp `docs/duc-anh/tong-hop-13-20/HoSoKiemThu_TongHop_13_20.xlsx` của Đức Anh không bị sửa. Sheet BaoCaoLoi trong đó dùng mã BUG-07/BUG-08 và chưa có TH-08, TH-09, nên cần đồng bộ với bảng này khi chốt hồ sơ.

## Chạy lại

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.\.venv\Scripts\python.exe docs\tong-hop-loi\retest\retest_local.py --out docs\tong-hop-loi\retest\ket-qua
.\.venv\Scripts\python.exe -m pytest -v -rxs
```

Đầu dò kiểm thử xác nhận TH-09 phải chạy trong thư mục gốc của từng phiên bản (`git worktree add ..\v bb29896`):
`python docs\tong-hop-loi\retest\xac-nhan-sau-sua\probe_truy_xuat.py <đường dẫn HCMUE_SPS_2026.txt> <đường dẫn majors CSV>`.
