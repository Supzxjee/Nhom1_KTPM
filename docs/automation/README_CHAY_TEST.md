# Chạy kiểm thử tự động UI/API

Issue #24, người thực hiện: Châu Kiến Lâm. Danh sách kịch bản và yêu cầu nằm ở [ANH_XA_YEU_CAU.md](ANH_XA_YEU_CAU.md).

## 1. Cấu trúc

```
tests/
  test_auto_api_scenarios.py   # API-01 … API-14 (pytest + TestClient/httpx)
  ui/
    conftest.py                # tự bật server uvicorn (mock, DB tạm) + Playwright, chụp ảnh cuối mỗi test
    pages/home_page.py         # Page Object trang chủ
    test_ui_scenarios.py       # UI-01 … UI-05
  test_api.py, test_validators.py, ...   # test kế thừa, giữ nguyên
pytest.ini                     # marker api/ui, JUnit legacy (ghi thuộc tính llm_mode)
requirements-dev.txt           # playwright, pytest-html (chỉ cần cho UI/báo cáo HTML)
```

Locator UI dùng các id cố định có sẵn trong `app/index.html`: `#majorCode`, `#lookupBtn`, `#lookupResult`, `#tabSaved`, `#savedPanel`, `#question`, `#sendBtn`, `#messages`, `#clearBtn` và `#drawer`. Nút lưu ngành được tìm theo role và tên hiển thị. Bộ test không dùng XPath theo vị trí. Các thao tác đều nằm trong `HomePage`, nên khi giao diện đổi chỉ cần sửa một file.

## 2. Cài đặt (Windows PowerShell, tại thư mục gốc repo)

Đã kiểm tra với Python 3.13, pytest 9.1, Playwright 1.63, pytest-html 4.2.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

Nếu không tải được Chromium, có thể dùng Chrome đã cài sẵn trên máy:

```powershell
$env:PW_EXECUTABLE="C:\Program Files\Google\Chrome\Application\chrome.exe"
```

## 3. Lệnh chạy

```powershell
# Toàn bộ (kế thừa + API + UI) kèm JUnit, HTML, log – đây là lệnh đã dùng cho lần chạy nộp
.\.venv\Scripts\python.exe -m pytest -v -rxs --junitxml=reports/junit.xml --html=reports/report.html --self-contained-html | Tee-Object reports/pytest_log.txt

# Chỉ kịch bản API / chỉ UI
.\.venv\Scripts\python.exe -m pytest -m api -v
.\.venv\Scripts\python.exe -m pytest -m ui -v
$env:PW_HEADED="1"; .\.venv\Scripts\python.exe -m pytest -m ui -v   # xem trình duyệt chạy

# Một kịch bản
.\.venv\Scripts\python.exe -m pytest -v -k API10
```

Kết quả nằm trong `reports/` (thư mục này đã được thêm vào `.gitignore`):
- `junit.xml`
- `report.html`
- `pytest_log.txt`
- `ui/*.png`: ảnh màn hình cuối mỗi test UI

Nếu máy chưa cài Playwright, các test UI tự **skip** và test API vẫn chạy. Nhờ vậy GitHub Actions hiện tại vẫn chạy được mà không cần sửa workflow.

### Chạy với server thật (live)

```powershell
$env:API_BASE_URL="https://<domain>.up.railway.app"
$env:API_USERNAME="<tài khoản nhóm>"; $env:API_PASSWORD="<mật khẩu nhóm>"
.\.venv\Scripts\python.exe -m pytest -m api -v -rs --junitxml=reports/junit_live.xml
# UI trên server thật (dùng cùng API_USERNAME/API_PASSWORD để đăng nhập nhóm):
$env:UI_BASE_URL="https://<domain>.up.railway.app"; .\.venv\Scripts\python.exe -m pytest -m ui -v
```

Một số lưu ý khi chạy live:
- Dùng tên biến `API_USERNAME` và `API_PASSWORD`. Không dùng `TEAM_USERNAME`, vì `tests/conftest.py` xóa biến đó khỏi môi trường test.
- Các ca hỏi đáp (API-05, 07, 08) dùng tài liệu đang ở trạng thái Đang dùng trên server. Nếu server chưa có tài liệu, các ca này **skip với lý do `BLOCKED`** chứ không bị tính là Fail.
- API-13 sẽ **thay thế tài liệu đang dùng**. Ca này chỉ chạy khi đặt cả `QA_ADMIN_TOKEN` và `QA_ALLOW_ADMIN_WRITE=1`. **Không bật** khi chạy trên server demo chung của nhóm.
- API-06 cần DB rỗng, nên chỉ chạy được ở chế độ in-process.
- Khi server live chạy `LLM_MODE=gemini`, JUnit ghi `llm_mode=gemini`. Kết quả các ca AI khi đó vẫn chỉ kiểm tra cấu trúc response và trích dẫn. Độ đúng nội dung được chấm bằng bộ Golden Questions.

## 4. Kết quả lần chạy nộp (14/12/2026)

Các file lưu trong thư mục [ket-qua-2026-12-14/](ket-qua-2026-12-14/):

| File | Nội dung |
|---|---|
| `junit.xml`, `report.html`, `pytest_log.txt` | Chạy toàn bộ in-process: **110 test – 109 Pass, 1 XFAIL, 0 Fail** |
| `report_tong_quan.png` | Ảnh tổng quan báo cáo HTML |
| `ui/*.png` | Ảnh màn hình cuối 6 lượt chạy UI |
| `junit_live_local.xml`, `pytest_log_live_local.txt` | Chạy `-m api` ở chế độ live với một server uvicorn cục bộ có bật đăng nhập nhóm và chưa có tài liệu: 25 Pass, 5 Skip (3 ca BLOCKED do chưa có tài liệu, API-06, API-13), 1 XFAIL. Lần chạy này nhằm chứng minh chế độ live và cách ghi Blocked hoạt động đúng. |

Môi trường chạy:
- Ubuntu, Python 3.13.18, Chrome headless 1366×800, locale vi-VN.
- `LLM_MODE=mock`, `AUTO_SEED=0`.
- Mã ứng dụng: `main` @ `24f3a0e`.

## 5. Lỗi chặn (mục 3 của issue)

**Không có lỗi dịch vụ hay lệch SRS nào chặn việc chạy test.** Vì vậy lần này không cần sửa mã và retest. Hai lỗi đã biết từ issue #2 được xử lý như sau:

| Lỗi | Ảnh hưởng tới bộ tự động | Xử lý |
|---|---|---|
| BUG-01 ([#28](https://github.com/Supzxjee/Nhom1_KTPM/issues/28)): lưu đồng thời vượt giới hạn 5 ngành | API-12 tái hiện lỗi ở mọi lần chạy (một phiên lưu được 9 ngành). Lỗi không chặn các ca khác. | API-12 được đánh dấu `xfail(strict=False)`, có lý do trỏ tới BUG-01. Ca vẫn chạy mỗi lần và báo **XPASS** khi lỗi được sửa, nên dùng làm test hồi quy. Bằng chứng: `docs/LeoChau/evidence/TC-FR03-EX01.*`. |
| BUG-02 ([#29](https://github.com/Supzxjee/Nhom1_KTPM/issues/29)): auto-seed tự kích hoạt tài liệu khi khởi động | Nếu để mặc định, DB không bao giờ rỗng, nên API-06 không kiểm tra được 503. | Môi trường test do nhóm kiểm soát đặt `AUTO_SEED=0`: fixture `client` trong `tests/conftest.py` và server UI trong `tests/ui/conftest.py`. Test nạp tài liệu qua đúng luồng FR-05. Không sửa mã ứng dụng. |

