# HCMUE Hub — Chatbot tuyển sinh, nhóm 1 COMP1307

Ứng dụng FastAPI + SQLite phục vụ bài kiểm thử chatbot tuyển sinh SPS năm 2026. API hiện khai báo phiên bản 0.7.0. Danh mục ngành còn gắn nhãn dự thảo trong ứng dụng.

## Cài và chạy test trên Windows

Mở PowerShell tại thư mục chứa `requirements.txt`, `app/` và `tests/`. Môi trường sạch đã được kiểm tra bằng Python 3.13.14. GitHub Actions dùng Python 3.12 theo `.python-version`.

```powershell
py -0p
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/run_ci_checks.py --output reports/ci
.\.venv\Scripts\python.exe scripts/check_tracked_secrets.py --output reports/ci/secret-scan.json
.\.venv\Scripts\python.exe scripts/smoke_test_environment.py --output reports/environment
```

Nếu máy chỉ có Python 3.12, dùng `py -3.12` ở lệnh tạo venv. Không cần kích hoạt venv vì các lệnh gọi đúng Python trong `.venv`.

`run_ci_checks.py` chạy bộ `tests/`, tạo JUnit, coverage JSON/XML/HTML, log và danh sách phiên bản thư viện. Script trả mã khác 0 khi test lỗi, thiếu báo cáo hoặc nhánh `app.validators` dưới 80%. Các test API và nhà cung cấp trong bộ này dùng mock.

`check_tracked_secrets.py` kiểm tra các tệp được Git theo dõi, chặn mẫu khóa nhà cung cấp, khóa GitHub, private key, giá trị cấu hình đáng nghi và tệp `.env`/DB bị theo dõi. Kết quả chỉ ghi đường dẫn, dòng và tên quy tắc. Mẫu và giá trị giả dùng cho test được phân biệt. Đây là phép kiểm tra theo các quy tắc đã ghi trong script.

`smoke_test_environment.py` tự mở server trên loopback, tạo DB tạm và nguồn QA tổng hợp, kiểm tra trang chủ, API, chat mock, lịch sử và ngành quan tâm rồi dừng server. Không cần API key thật, tài khoản website hay DB đang triển khai. Kết quả này không thay cho nhật ký khảo sát của từng thành viên.

## Chạy giao diện QA để tự khảo sát

Trong PowerShell ở thư mục dự án, dùng cấu hình riêng cho thử nghiệm cục bộ.

```powershell
$env:LLM_MODE='mock'
$env:AUTO_SEED='0'
$env:TEAM_USERNAME=''
$env:TEAM_PASSWORD=''
$env:ADMIN_TOKEN='qa-local-admin'
$env:DB_PATH='.local-test/chatbot.db'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

`qa-local-admin` là giá trị giả chỉ cho môi trường QA này. Server chỉ lắng nghe loopback. Mở `http://127.0.0.1:8000/health`, trang chủ và `/docs`. Health phải báo `llm_mode=mock`. Với `AUTO_SEED=0`, chưa có tài liệu active thì chat trả `503 NO_ACTIVE_DOCUMENT`.

Để thử chat mock, tạo tệp UTF-8 `qa_source.txt` với nội dung tổng hợp, ví dụ `Ngành QA thử nghiệm mã 7140209.` Sau đó dùng Swagger `/docs`.

1. `POST /api/admin/documents`: chọn tệp QA, `source_id=QA-LOCAL`, `X-Admin-Token=qa-local-admin`.
2. Lấy `version_id`, gọi `/verify` với `confirmed=true` sau khi đối chiếu đúng tệp QA vừa tạo, rồi gọi `/activate` với cùng token.
3. Tạo hội thoại và thử câu hỏi liên quan tệp QA. Phản hồi có nhãn mock. Nguồn QA này chỉ để thử kỹ thuật, không dùng làm đáp án tuyển sinh.

Muốn khảo sát website với AI thật, dùng URL và tài khoản nhóm được chia sẻ riêng. Giữ API key và token quản trị ở máy chủ. Hướng dẫn triển khai nằm trong [README_DEPLOY.md](README_DEPLOY.md).

## Môi trường đã kiểm tra

| Thành phần | Kết quả đã ghi nhận |
|---|---|
| Windows, môi trường sạch | Python 3.13.14 |
| FastAPI | 0.168.3 |
| HTTPX | 0.29.0 |
| pytest | 9.2.0 |
| pytest-cov / coverage | 7.1.0 / 7.18.0 |
| Bộ test ứng dụng | 73 Pass, nhánh validators 100% |
| Smoke test HTTP cục bộ | 14 kiểm tra Pass |
| Danh sách thư viện đầy đủ | `reports/ci/requirements-resolved.txt` sau mỗi lần chạy |

Mỗi lần cài từ `requirements.txt` có thể giải quyết phiên bản khác trong khoảng cho phép. Dùng danh sách phiên bản của đúng lượt chạy khi cần đối chiếu kết quả.

## GitHub Actions và tải báo cáo

Workflow `.github/workflows/tests.yml` chạy khi push hoặc pull request, có thêm `workflow_dispatch` để chạy tay. Quy trình gồm cài phụ thuộc, quét tệp được theo dõi, chạy unit/API test và tải `reports/ci/` thành artifact. Dữ liệu gồm `junit.xml`, `test-output.log`, coverage, `environment.json`, `requirements-resolved.txt`, `secret-scan.json` và `summary.json`.

Vào **Actions → Unit and API tests → chọn run → Artifacts → test-reports-…** để tải ZIP. Workflow cấu hình lưu 14 ngày. Bước upload dùng `always()` để giữ báo cáo khi bước trước thất bại. Kết quả từng run và commit nguồn phải được ghi cùng nhau khi nộp bài.

## Hồ sơ kiểm thử

- [Hồ sơ Đức Anh](docs/duc-anh/README.md).
- [Phiên, lịch sử và đăng nhập — #17](docs/duc-anh/issue-17/README.md).
- [Hộp trắng và unit test — #4](docs/duc-anh/issue-4/README.md).
- [Đặc tả SRS 1.2](docs/SRS_HCMUE_Chatbot_v1.2.md).

Mỗi người tự ghi môi trường, thời gian khảo sát 30–45 phút, thao tác, phát hiện và minh chứng vào mẫu của #12. Không đưa mật khẩu, API key hoặc token vào GitHub và ảnh minh chứng. `.env`, `.venv`, DB và `reports/` là dữ liệu cục bộ.
