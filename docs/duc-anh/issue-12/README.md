# Môi trường và CI — issue #12

**Phụ trách:** Lê Đức Anh (@Supzxjee), tiếp nhận công việc trước đây giao Thảo. **Reviewer:** Lê Đức Anh. Codex hỗ trợ chuẩn bị và thực thi kiểm tra kỹ thuật. Đức Anh đã duyệt đăng hồ sơ và cập nhật workflow lên GitHub.

## Những phần đã thực hiện

| Nội dung | Kết quả và minh chứng |
|---|---|
| Môi trường mới | Tạo venv Python 3.13.14 riêng, cài đúng requirements.txt của commit 5eb111f2443a4339d88052fdf682471107ff66b3 |
| Kiểm tra phụ thuộc | pip check báo No broken requirements found |
| Unit/API test | 73/73 Pass trên môi trường mới, 0 lỗi/fail, nhánh validators 100% |
| Smoke test HTTP | 14/14 kiểm tra đạt trên server loopback thật, DB tạm và nguồn QA tổng hợp |
| Quét tệp theo dõi | 286 tệp trong bản mã và đề xuất, 271 tệp UTF-8, 15 tệp nhị phân bỏ qua. 0 phát hiện theo quy tắc scanner |
| Kiểm tra công cụ hỗ trợ | 4 kiểm tra đạt, gồm chặn khóa mẫu tổng hợp, chặn .env, nhận đúng ô credential rỗng và giữ báo cáo khi test lỗi chủ đích |
| README | Có lệnh tạo venv, cài, chạy test, chạy giao diện QA, nạp nguồn QA và tải artifact |
| Workflow đề xuất | Push/PR/manual, Python 3.12, quét tệp, test, kiểm tra nhánh ≥80%, tạo và upload báo cáo |
| Mẫu khảo sát | Đã chuẩn bị cho 3 thành viên hiện tại. Các mục cá nhân để trống, chờ tự điền |

## Môi trường kiểm tra thực tế

- Mã nguồn cố định `5eb111f2443a4339d88052fdf682471107ff66b3`. Bản thử nằm riêng, không dùng .env hoặc DB ở checkout làm việc của người dùng.
- Python 3.13.14, FastAPI 0.168.3, HTTPX 0.29.0, pytest 9.2.0, pytest-cov 7.1.0, coverage 7.18.0.
- Phiên bản đầy đủ lưu tại `KiemThuCucBo/requirements-resolved.txt`. Mỗi lượt CI sẽ ghi lại phiên bản đã giải quyết từ requirements.txt.
- Lượt test ứng dụng dùng mock. Smoke khởi động uvicorn loopback, kiểm tra /health, trang chủ, Swagger, API version, tạo phiên, nạp/verify/activate nguồn QA, chat, lịch sử, lưu ngành và xóa lịch sử.
- Smoke không dùng mô hình thật, không gửi request tới website và không được tính thành 30–45 phút khảo sát của thành viên.

## CI baseline trước khi cập nhật

[Run hiện có đã thành công](https://github.com/Supzxjee/Nhom1_KTPM/actions/runs/50286465896) tại commit `5eb111f2443a4339d88052fdf682471107ff66b3`. Job chạy trên ubuntu-latest với Python 3.12. [Dữ liệu đối chiếu](MinhChungCI/GitHub_CI_HienTai.json) lưu trạng thái, các bước và API artifacts.

Run baseline trước khi cập nhật có **0 artifact**. Workflow đang chạy mới chỉ in kết quả pytest/coverage vào log. Trong bản đề xuất, bước upload-artifact lưu báo cáo để tải xuống. Workflow mới đã được đăng và xác minh trên đúng commit. Artifact đã tải được, mở kiểm tra và đối chiếu SHA-256 thành công. Xem [kết quả sau khi đăng](XacMinh_CI_SauDang.md).

## Workflow đã cập nhật

Giữ tên workflow Unit and API tests, trigger push/pull_request và Python 3.12. Thêm workflow_dispatch, quyền contents:read và giới hạn job 10 phút. Dùng các script ở scripts/ để mọi người chạy cùng lệnh với CI.

`run_ci_checks.py` thu thập duy nhất tests/, bỏ qua mã test lưu làm minh chứng trong docs. Kết quả gồm junit.xml, log, coverage JSON/XML/HTML, environment.json, requirements-resolved.txt và summary.json. Chỉ trả thành công khi pytest đạt, có báo cáo và số nhánh validators đạt ít nhất 80%.

`check_tracked_secrets.py` kiểm tra danh sách tệp do Git theo dõi. Không đọc .env cá nhân và không in giá trị khớp. Với bản archive, phải cấp manifest đường dẫn rõ ràng, tránh quét nhầm Git repo ở thư mục cha. Phạm vi kiểm tra gồm đường dẫn tệp trạng thái, định dạng khóa phổ biến và literal cấu hình đáng nghi trong UTF-8. Không suy ra kết quả cho nội dung nhị phân hoặc mọi dạng bí mật có thể tồn tại.

Bước upload dùng always(), lưu reports/ci/ thành artifact có tên gắn run ID và attempt, thời hạn 14 ngày. Đã xác minh công cụ vẫn tạo JUnit/coverage và trả mã thất bại khi chèn một test lỗi chủ đích vào bản thử riêng. Ca đó chỉ kiểm tra công cụ CI, được gỡ sau thử và không tính là lỗi ứng dụng.

## Các tệp đã cập nhật

| Đường dẫn GitHub | Nội dung |
|---|---|
| README.md | Hướng dẫn cài/chạy/test và xem CI |
| .github/workflows/tests.yml | Workflow tạo và upload báo cáo |
| scripts/run_ci_checks.py | Lệnh test chung, kết quả và kiểm tra coverage nhánh |
| scripts/check_tracked_secrets.py | Quét tệp theo dõi, báo cáo không lộ giá trị |
| scripts/smoke_test_environment.py | Kiểm tra môi trường HTTP bằng DB QA tạm |
| .gitignore | Bỏ qua reports/, .local-test/ và qa_source.txt |
| Hồ sơ #12 và mẫu khảo sát | Log, báo cáo, phiên bản, bằng chứng CI hiện tại và mẫu 3 người |

Các bản thay thế ở DuThaoCapNhat/, diff đầy đủ ở ThayDoiDuKien.diff. Bản checkout gốc và mã ứng dụng không bị sửa. Đã cập nhật GitHub. Người phụ trách #4/#12/#17/#21 đã chuyển sang Đức Anh, các trạng thái issue được giữ nguyên.

## Phần cần làm tiếp để chốt #12

1. Đã hoàn thành xác minh CI mới, tải artifact và đối chiếu JUnit/coverage với đúng commit. Xem XacMinh_CI_SauDang.md.
2. Đức Anh, Bảo Châu và Kiến Lâm tự thực hiện khảo sát 30–45 phút, điền mẫu và dẫn minh chứng. Nhóm chưa có nhật ký cá nhân, theo xác nhận của Đức Anh.

Hai nhật ký thăm dò vừa tìm thấy trên nhánh Bảo Châu thuộc #23. Nội dung đó ghi TestClient/mock và không có xác nhận người tham gia trực tiếp, nên được giữ riêng. Không dùng thay nhật ký môi trường cá nhân của #12.

## Tài liệu kỹ thuật đã đối chiếu

- [GitHub Docs — lưu báo cáo bằng artifacts](https://docs.github.com/en/actions/tutorials/store-and-share-data).
- [actions/upload-artifact — đường dẫn, thời hạn và xử lý không có tệp](https://github.com/actions/upload-artifact).


## Xuất bản và xác minh CI mới

Bản đã duyệt được đăng cùng workflow và các script ở gốc repo. Các tệp dữ liệu và bản xem trước lưu trạng thái tại thời điểm chuẩn bị. Sau khi push, kết quả run và kiểm tra tải artifact được ghi tại `XacMinh_CI_SauDang.md` khi có kết quả, cùng ghi chú bàn giao trong issue #12. Nhật ký cá nhân còn chờ 3 thành viên thực hiện.



Kết quả xác minh CI sau xuất bản: [73 test Pass, nhánh 100%, artifact đã tải và đối chiếu digest](XacMinh_CI_SauDang.md).
