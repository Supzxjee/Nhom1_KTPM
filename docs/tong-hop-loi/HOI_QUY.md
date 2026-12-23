# Kiểm thử hồi quy trước/sau thay đổi – issue #26

Ngày chạy: 20/12/2026 · Người chạy: Châu Kiến Lâm · Python 3.13.18, pytest 9, Playwright (Chrome cài sẵn qua `PW_EXECUTABLE`).

## 1. Thay đổi được chọn

**`24f3a0e` → `81a8a0d` trên `main`** (10/12 → 18/12/2026). Đây là thay đổi lớn nhất đã vào `main` trong giai đoạn kiểm thử, gồm công việc issue #12 của Lê Đức Anh:

- `.github/workflows/tests.yml` được viết lại: thêm `workflow_dispatch`, `permissions: contents: read`, `timeout-minutes`, đặt `LLM_MODE=mock` và `AUTO_SEED=0`, bước quét bí mật, bước chạy test xuất báo cáo, tải artifact.
- Thêm `scripts/check_tracked_secrets.py`, `scripts/run_ci_checks.py`, `scripts/smoke_test_environment.py`.
- Sửa `.gitignore` (bỏ qua `reports/`, `.local-test/`).

`app/` và `tests/` **giống hệt** giữa hai phiên bản (đã kiểm `diff -r`). Câu hỏi hồi quy vì vậy là: thay đổi pipeline CI và cấu hình có làm đổi kết quả của bất kỳ ca kiểm thử nào không.

## 2. Bộ hồi quy

Cùng một bộ test chạy trên cả hai phiên bản, **173 ca**:

| Thành phần | Số ca | Nguồn |
|---|---|---|
| Test có sẵn (`test_api`, `test_validators`, `test_team_auth`, `test_retrieval_regression`, `test_gemini_integration`, `test_openai_integration`) | 73 | `tests/` |
| 19 kịch bản tự động API/UI (API-01…14, UI-01…05), tính cả bộ tham số | 37 | `Lam-Chau` @ `380e49c` |
| Unit test hộp trắng bổ sung `validate_query` | 63 | `main`: `docs/duc-anh/issue-4/source/tests/test_whitebox_supplement.py` |

Lệnh: `python -m pytest -v -rxs --junitxml=... --html=...` với `PW_EXECUTABLE=/usr/bin/google-chrome`, LLM mock, DB tạm.

## 3. Kết quả

| | Trước (`24f3a0e`) | Sau (`81a8a0d`) |
|---|---|---|
| Tổng ca | 173 | 173 |
| Pass | 172 | 172 |
| XFAIL (lỗi đã biết TH-01, API-12) | 1 | 1 |
| Fail / Error | 0 | 0 |
| Ca đổi kết quả | – | **0** |
| Lệnh CI của phiên bản (chạy cục bộ) | `pytest --cov=app.validators --cov-branch`: 73 Pass, nhánh `validators` 100 % | Quét bí mật: 452 tệp, 0 phát hiện; `run_ci_checks.py`: 73 Pass, nhánh 100 %, kết luận Pass |
| CI GitHub Actions | [48598472281](https://github.com/Supzxjee/Nhom1_KTPM/actions/runs/48598472281) – success | [50302729248](https://github.com/Supzxjee/Nhom1_KTPM/actions/runs/50302729248) – success |

**Kết luận: không có hồi quy.** 173/173 ca có cùng kết quả trước và sau thay đổi. CI trên GitHub xanh ở cả hai commit; pipeline mới còn thêm bước quét bí mật (0 phát hiện) và lưu báo cáo artifact.

Ca API-12 vẫn XFAIL ở cả hai phiên bản. Đây là lỗi TH-01 (#28) chưa sửa, không phải hồi quy. Ca dùng `strict=False`, nên khi lỗi được sửa nó sẽ báo XPASS thay vì Fail. Khi đóng #28 cần bỏ `xfail` hoặc đặt `strict=True` để ca trở thành test hồi quy thật.

## 4. Minh chứng

| Tệp | Nội dung |
|---|---|
| `hoi-quy/truoc_24f3a0e/junit.xml`, `report.html`, `pytest_log.txt` | Bộ 173 ca trên phiên bản trước |
| `hoi-quy/truoc_24f3a0e/ci_lenh_cu.txt` | Lệnh CI cũ chạy cục bộ |
| `hoi-quy/sau_81a8a0d/junit.xml`, `report.html`, `pytest_log.txt` | Bộ 173 ca trên phiên bản sau |
| `hoi-quy/sau_81a8a0d/ci_lenh_moi.txt`, `ci/` | Lệnh CI mới chạy cục bộ: `summary.md`, `secret-scan.json`, `junit_ci.xml`, `environment.json` |

## 5. Lịch sử CI liên quan

46 lần chạy workflow "Unit and API tests" từ 14/11 đến 18/12/2026: 45 success, 1 failure. Lần failure duy nhất là `bb29896` (15/11, giai đoạn phát triển, trước đợt kiểm thử); commit kế tiếp `6e4b861` của bên phát triển chạy success. Mọi lần chạy trên nhánh `Lam-Chau` (`0c356fc`…`380e49c`) đều success.
