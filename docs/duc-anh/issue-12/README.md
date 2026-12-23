# Môi trường và CI — issue #12

**Người thực hiện và reviewer:** Lê Đức Anh (@Supzxjee).

## Kết quả kỹ thuật

| Nội dung | Kết quả |
|---|---|
| Môi trường cục bộ | Venv riêng, cài requirements.txt; pip check không phát hiện phụ thuộc lỗi |
| Unit/API test | 73/73 Pass |
| Coverage nhánh validators | 20/20 nhánh, 100% |
| Smoke HTTP cục bộ | 14/14 kiểm tra Pass |
| Kiểm tra công cụ CI | 4/4 Pass, gồm lưu báo cáo khi test thất bại |
| Workflow | Chạy khi push, pull request và chạy thủ công; Python 3.12; lưu artifact 14 ngày |
| README | Có lệnh cài, chạy ứng dụng, chạy test và tải báo cáo |
| CI đã xác minh | Run 50719026017 tại commit 3557dc9375a9940b844fc553f31631d467e2222b thành công |
| Artifact | Đã tải ZIP, mở JUnit/coverage và đối chiếu SHA-256 khớp GitHub |

[CI thành công](https://github.com/Supzxjee/Nhom1_KTPM/actions/runs/50719026017) · [ZIP báo cáo](CI_20261221/issue12-ci-50719026017.zip) · [JSON xác minh](CI_20261221/verification.json).

Artifact có JUnit, coverage JSON/XML/HTML, môi trường, phiên bản thư viện, summary, kết quả quét tệp và log test. SHA-256: `7509b03a96c4c3158a3e7f5c2afebd287492ced8eaf51f6219d8359a574fee87`.

## Môi trường và cách chạy

- Bộ kiểm tra cục bộ dùng Python 3.13.14, FastAPI 0.168.3, HTTPX 0.29.0 và pytest 9.2.0. Phiên bản đầy đủ tại `KiemThuCucBo/requirements-resolved.txt`.
- Unit/API và smoke dùng mô hình mock, DB QA tạm và nguồn QA tổng hợp. Smoke chạy server loopback.
- `scripts/run_ci_checks.py` thu thập `tests/`, tạo báo cáo và kiểm tra coverage nhánh tối thiểu 80%.
- `scripts/check_tracked_secrets.py` quét các tệp Git theo dõi; không đọc `.env` cá nhân.
- `.github/workflows/tests.yml` lưu `reports/ci/` bằng `upload-artifact` với `always()`.

## Khảo sát cá nhân

| Thành viên | Kết quả khảo sát | Trạng thái |
|---|---|---|
| Đức Anh | Chưa có nhật ký cá nhân. Lượt 47 ca bằng trình duyệt ngày 23/12/2026 do công cụ chạy, không thay cho khảo sát | Chờ tự điền |
| Bảo Châu | | Nhật ký khảo sát |
| Kiến Lâm | | Nhật ký khảo sát |

[Nhật ký của ba thành viên](MauKhaoSat/KhaoSat_3ThanhVien.md).

## Minh chứng các đợt trước

- [CI và artifact ngày 18/12](XacMinh_CI_SauDang.md).
- `KiemThuCucBo/`: cài phụ thuộc, pytest và coverage cục bộ.
- `SmokeMoiTruong/`: 14 kiểm tra HTTP.
- `KiemThuCongCu/`: kiểm tra công cụ hỗ trợ và xử lý test lỗi.
- `HienTrang/` và `MinhChungCI/`: cấu hình và CI baseline.
