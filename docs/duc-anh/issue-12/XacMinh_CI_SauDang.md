# Xác minh CI và artifact sau khi đăng #12

- Commit chứa workflow và các script: `a5ea5caac1866ce8065c6462c0bea44d71a42332`.
- [Run GitHub Actions thành công](https://github.com/Supzxjee/Nhom1_KTPM/actions/runs/50290164528). Python 3.12.16 trên runner Ubuntu.
- Kết quả tải từ artifact: **73/73 test Pass**, 0 Fail/Error/Skip, coverage nhánh validators **100%**.
- Quét 346 tệp được Git theo dõi: 0 phát hiện theo quy tắc scanner.
- [Artifact trên GitHub](https://github.com/Supzxjee/Nhom1_KTPM/actions/runs/50290164528/artifacts/17223444746), tên `test-reports-50290164528-1`. Đã tải ZIP thật và mở kiểm tra các báo cáo.
- ZIP 32079 byte, SHA-256 `5ab7c419145eb435d6b7766b2dc7c9a0ff38847cb868700334d13d7fc171eba8`. Mã băm khớp digest do GitHub công bố.
- Có JUnit, coverage JSON/XML/HTML, environment.json, requirements-resolved.txt, summary.json, secret-scan.json và test-output.log. environment.json ghi đúng commit của run.
- Artifact GitHub hết hạn lúc 2027-01-01T11:56:24Z. [Bản ZIP lưu cùng hồ sơ](CI_SauDang/issue12-ci-50290164528.zip) được giữ để đối chiếu sau thời hạn này.

[JSON xác minh](CI_SauDang/verification.json) và [run/job/artifact metadata](CI_SauDang/github_run.json).

Người phụ trách các issue #4, #12, #17 và #21 đã được chuyển sang Lê Đức Anh (@Supzxjee) theo cập nhật phân công. Các issue #4, #17 và #21 đã đóng và chuyển Done ngày 21/12/2026; #12 đang In Progress.

Đức Anh đã hoàn thành [nhật ký khảo sát](MauKhaoSat/KhaoSat_3ThanhVien.md): khoảng 45 phút ngày 21/12/2026 trên hcmuehub.online bằng Edge. Bảo Châu và Kiến Lâm chưa điền nhật ký.

## Cập nhật 21/12/2026

CI run [50719026017](https://github.com/Supzxjee/Nhom1_KTPM/actions/runs/50719026017): 73/73 Pass, validators 20/20 nhánh. Đã tải và mở artifact, SHA-256 khớp GitHub. [ZIP](CI_20261221/issue12-ci-50719026017.zip) · [JSON xác minh](CI_20261221/verification.json).
