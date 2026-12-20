# Hộp trắng và unit test cho validate_query()

Lê Đức Anh nhận làm bổ sung phần Hoàng Thảo. Codex thiết kế, phân tích và chạy test. Reviewer là Lê Đức Anh. Bản xem trước, chưa cập nhật GitHub.

## 1. Hàm và cơ sở kiểm thử

Mã nguồn cố định tại commit `e6ea4efda72e2b1ef8c6422a2c24be72a2883bd1`. Hàm `source/app/validators.py::validate_query()` nhận question, major_code, admission_year và history_limit. Kết quả là danh sách lỗi gồm field, code và message. Danh sách rỗng biểu thị đầu vào hợp lệ.

Expected của bộ bổ sung được lưu trước khi chạy trong `cases_before_run.json`. Dẫn VAL-01…VAL-05 và BG-01 trong SRS 1.2. Điều kiện phải có câu hỏi hoặc mã ngành lấy từ hợp đồng hàm ở docstring, được ghi rõ ở ca thiếu đầu vào. Không dùng kết quả trả về của hàm để tự sinh Expected.

SRS không quy định thứ tự mọi lỗi trong danh sách của hàm. Bộ bổ sung so đúng tập field/code và số lỗi, đồng thời kiểm tra message là chuỗi có nội dung. Không áp đặt so khớp message nguyên văn khi SRS không yêu cầu.

## 2. Kết quả thực thi

| Hạng mục | Kết quả |
|---|---|
| Unit test đã có | 40 Pass |
| Unit test bổ sung WB-001…063 | 63 Pass |
| Tổng pytest | 103 Pass, 0 Fail/Error |
| Câu lệnh trong hàm | 21/21 (100%) |
| Nhánh theo coverage.py | 20/20 (100%) |
| Nhánh chưa bao phủ | 0 |
| Mục tiêu nhánh của issue | ≥80%, đã đạt |
| Vòng lặp trong hàm | Không có, kiểm thử vòng lặp không áp dụng |

Bộ bổ sung gồm biên câu hỏi 0/1/2/499/500/501, trim, emoji và Unicode tổ hợp, mã ngành ASCII và chữ số ngoài ASCII, loại boolean khỏi kiểu số, năm sai kiểu/sai giá trị, biên history_limit -1/0/1/9/10/11, cùng trường hợp nhiều lỗi. Mã 0000000 đúng cấu trúc ở hàm kiểm tra, việc mã có tồn tại thuộc tầng tra cứu.

## 3. Đồ thị luồng điều khiển

Đồ thị chính dùng một nút quyết định cho mỗi biểu thức if/elif đầy đủ. Không thêm cạnh ngoại lệ. Bắt đầu, khởi tạo danh sách, tính độ dài, mỗi thao tác thêm lỗi và return được đánh số riêng. T/F là kết quả của toàn biểu thức.

![CFG](CFG.svg)

| Nút | Vai trò hoặc điều kiện |
|---|---|
| N01 | entry: `Bắt đầu` |
| N02 | action: `errors = []` |
| N03 | D1: `question is None AND major_code is None` |
| N04 | action: `Thêm MISSING_INPUT` |
| N05 | D2: `question is not None` |
| N06 | D3: `question không phải str` |
| N07 | action: `Thêm question INVALID_TYPE` |
| N08 | action: `n = len(question.strip())` |
| N09 | D4: `n < 1 OR n > 500` |
| N10 | action: `Thêm INVALID_QUESTION` |
| N11 | D5: `major_code is not None` |
| N12 | D6: `major_code không phải str` |
| N13 | action: `Thêm major_code INVALID_TYPE` |
| N14 | D7: `Không khớp [0-9]{7}` |
| N15 | action: `Thêm INVALID_MAJOR_CODE` |
| N16 | D8: `year bool OR không int OR khác 2026` |
| N17 | action: `Thêm INVALID_YEAR` |
| N18 | D9: `limit bool OR không int` |
| N19 | action: `Thêm history_limit INVALID_TYPE` |
| N20 | D10: `NOT (0 <= limit <= 10)` |
| N21 | action: `Thêm INVALID_HISTORY_LIMIT` |
| N22 | exit: `return errors` |

Danh sách đủ 31 cạnh nằm trong `CFG.json` và nguồn đồ thị chỉnh sửa được `CFG.dot`.

## 4. Tính V(G) bằng hai cách

Trên cùng đồ thị chính có N=22 nút, E=31 cạnh và P=1 thành phần liên thông.

- Theo cạnh và nút: V(G)=E−N+2P=31−22+2×1=11.
- Theo quyết định: V(G)=số quyết định+1=10+1=11.

Hai kết quả đều bằng 11. Không dùng số đếm nút của đồ thị này với số cạnh của mô hình khác.

## 5. Mười một đường cơ sở có dữ liệu chạy thật

Chọn đường thực tế của 63 ca bổ sung. Mỗi đường được biểu diễn bằng vector 31 cạnh và kiểm tra độc lập tuyến tính bằng khử Gauss với phân số chính xác. Có 11 vector độc lập, bằng V(G)=11. Các ca bên dưới đều Pass và có output trong `traces_and_actual.json`.

| Đường | Ca chứng minh | Input | Expected field/code |
|---|---|---|---|
| P01 | WB-001 | `{"question": "hi"}` | `[]` |
| P02 | WB-002 | `{"major_code": "7140209"}` | `[]` |
| P03 | WB-003 | `{}` | `[["question", "MISSING_INPUT"]]` |
| P04 | WB-004 | `{"question": ""}` | `[["question", "INVALID_QUESTION"]]` |
| P05 | WB-007 | `{"question": 0}` | `[["question", "INVALID_TYPE"]]` |
| P06 | WB-024 | `{"question": "hi", "major_code": "7140209"}` | `[]` |
| P07 | WB-025 | `{"question": "hi", "major_code": "714020"}` | `[["major_code", "INVALID_MAJOR_CODE"]]` |
| P08 | WB-034 | `{"question": "hi", "major_code": 7140209}` | `[["major_code", "INVALID_TYPE"]]` |
| P09 | WB-039 | `{"question": "hi", "admission_year": 2025}` | `[["admission_year", "INVALID_YEAR"]]` |
| P10 | WB-047 | `{"question": "hi", "history_limit": -1}` | `[["history_limit", "INVALID_HISTORY_LIMIT"]]` |
| P11 | WB-053 | `{"question": "hi", "history_limit": true}` | `[["history_limit", "INVALID_TYPE"]]` |

**P01 — WB-001**

N01 → N02 → N03 → N05 → N06 → N08 → N09 → N11 → N16 → N18 → N20 → N22

**P02 — WB-002**

N01 → N02 → N03 → N05 → N11 → N12 → N14 → N16 → N18 → N20 → N22

**P03 — WB-003**

N01 → N02 → N03 → N04 → N05 → N11 → N16 → N18 → N20 → N22

**P04 — WB-004**

N01 → N02 → N03 → N05 → N06 → N08 → N09 → N10 → N11 → N16 → N18 → N20 → N22

**P05 — WB-007**

N01 → N02 → N03 → N05 → N06 → N07 → N11 → N16 → N18 → N20 → N22

**P06 — WB-024**

N01 → N02 → N03 → N05 → N06 → N08 → N09 → N11 → N12 → N14 → N16 → N18 → N20 → N22

**P07 — WB-025**

N01 → N02 → N03 → N05 → N06 → N08 → N09 → N11 → N12 → N14 → N15 → N16 → N18 → N20 → N22

**P08 — WB-034**

N01 → N02 → N03 → N05 → N06 → N08 → N09 → N11 → N12 → N13 → N16 → N18 → N20 → N22

**P09 — WB-039**

N01 → N02 → N03 → N05 → N06 → N08 → N09 → N11 → N16 → N17 → N18 → N20 → N22

**P10 — WB-047**

N01 → N02 → N03 → N05 → N06 → N08 → N09 → N11 → N16 → N18 → N20 → N21 → N22

**P11 — WB-053**

N01 → N02 → N03 → N05 → N06 → N08 → N09 → N11 → N16 → N18 → N19 → N22

## 6. Điều kiện ghép và MC/DC

Áp dụng unique-cause MC/DC. Trong mỗi cặp, chỉ một điều kiện mục tiêu đổi giá trị logic, các điều kiện còn lại giữ nguyên và kết quả quyết định đổi. Các giá trị logic đầy đủ được tính trên cùng input để đối chiếu, còn điều kiện thật sự được đánh giá được lưu riêng trong evaluated_conditions. Điều kiện bị short-circuit có thể không xuất hiện trong log đánh giá.

| Quyết định | Điều kiện thành phần |
|---|---|
| D1 | A: question is None. B: major_code is None. Kết quả A AND B. |
| D4 | A: n<1. B: n>500. Kết quả A OR B. |
| D8 | A: year là bool. B: year không phải int. C: year khác 2026. Kết quả A OR B OR C. |
| D9 | A: limit là bool. B: limit không phải int. Kết quả A OR B. |
| D10 | A: 0≤limit. B: limit≤10. Kết quả NOT(A AND B). |

| Điều kiện | Cặp ca | Vector điều kiện và kết quả quyết định | Kết quả |
|---|---|---|---|
| D1.A | WB-001 / WB-003 | [False, True] → False / [True, True] → True | Pass |
| D1.B | WB-002 / WB-003 | [True, False] → False / [True, True] → True | Pass |
| D4.A | WB-001 / WB-004 | [False, False] → False / [True, False] → True | Pass |
| D4.B | WB-001 / WB-017 | [False, False] → False / [False, True] → True | Pass |
| D8.A | Không có cặp khả thi | Boolean luôn khác 2026 | Infeasible |
| D8.B | WB-001 / WB-045 | [False, False, False] → False / [False, True, False] → True | Pass |
| D8.C | WB-001 / WB-039 | [False, False, False] → False / [False, False, True] → True | Pass |
| D9.A | WB-001 / WB-053 | [False, False] → False / [True, False] → True | Pass |
| D9.B | WB-001 / WB-055 | [False, False] → False / [False, True] → True | Pass |
| D10.A | WB-001 / WB-047 | [True, True] → False / [False, True] → True | Pass |
| D10.B | WB-001 / WB-052 | [True, True] → False / [True, False] → True | Pass |

Có 10 điều kiện đạt cặp unique-cause và một điều kiện không khả thi theo ràng buộc dữ liệu. D8.A không thể độc lập làm đổi quyết định. Khi year là boolean, điều kiện C (year khác 2026) luôn True. Để A tự làm OR đổi kết quả phải giữ B=False và C=False, nhưng không có boolean nào bằng 2026. Các ca year=True/False vẫn đã chạy và trả INVALID_YEAR.

Coverage 20/20 nhánh đo các nhánh if/elif ở mức dòng. Báo cáo MC/DC dùng cặp ca cụ thể ở trên, không suy ra MC/DC từ tỷ lệ coverage.

## 7. Đồ thị bổ sung tách short-circuit

`CFG_short_circuit.svg` tách các toán tử and/or và so sánh chuỗi thành điều kiện nguyên tử. Có N=28, E=43, P=1 và 16 quyết định. Hai cách tính đều cho V(G)=43−28+2=16+1=17. Đây là mô hình mở rộng, giữ riêng với CFG chính V=11.

Đồ thị mở rộng có ràng buộc giữa D1.A và D2. D1.A=False khi và chỉ khi D2=True vì hai điều kiện là “question is None” và “question is not None”. Một số đường trừu tượng của đồ thị không thực thi được. Quan hệ này tạo một ràng buộc tuyến tính độc lập trên các vector đường, làm hạng khả thi tối đa là 16. Đã tìm được 16 đường thực thi độc lập đạt đúng cận đó, lưu tại `CFG_short_circuit.json`. Không gán dữ liệu giả cho đường bất khả thi để đủ 17.

## 8. Cách chạy và minh chứng

Từ thư mục `source/`, dùng môi trường Python đã cài thư viện trong requirements.txt.

```text
python -m pytest tests/test_validators.py tests/test_whitebox_supplement.py -q --cov=app.validators --cov-branch --cov-report=term-missing --cov-report=json:../coverage.json --cov-report=html:../coverage_html --cov-report=xml:../coverage.xml --junitxml=../pytest_results.xml
```

Môi trường đã chạy Python 3.15.2, pytest 9.2.0, pytest-cov 7.1.0, coverage 7.17.3. Không khởi động server, không dùng DB và không gọi mô hình trong đợt unit này.

- `pytest_results.xml`: 103 kết quả test.
- `coverage.json`, `coverage.xml`, `coverage_html/index.html`: báo cáo coverage gốc.
- `cases_before_run.json`, `UnitTest.csv`: 63 ca bổ sung, input và Expected.
- `traces_and_actual.json`: Actual của 63 ca, log quyết định/điều kiện và đường qua CFG.
- `MCDC.json`: cặp ca, vector logic và điều kiện thực sự được đánh giá.
- `source_manifest.json`: commit và hash mã nguồn cố định.

Trace được thu bằng bản sao chẩn đoán có chèn probe vào AST. Với cả 63 ca, output bản sao được đối chiếu bằng với output hàm gốc không sửa. Coverage và pytest chạy trực tiếp trên tệp gốc, không chạy trên bản sao chẩn đoán.

## 9. Đối chiếu đầu ra issue #4

| Đầu ra | Tệp hoặc kết quả |
|---|---|
| Mã và nút CFG | source/app/validators.py, CFG.dot/svg/png/json |
| V(G) bằng hai cách | 11 trên CFG chính, 17 trên CFG mở rộng |
| Đường cơ sở và dữ liệu | 11 đường thực thi độc lập trên CFG chính |
| MC/DC | 10 cặp độc lập khả thi, 1 điều kiện bất khả thi có giải thích |
| Kiểm thử vòng lặp | Không áp dụng vì hàm không có vòng lặp |
| Ít nhất 20 unit test | 103 test Pass, gồm 40 cũ và 63 bổ sung |
| Coverage và nhánh chưa phủ | 100% nhánh, 0 nhánh thiếu |

Hồ sơ sẵn để Đức Anh xem và duyệt đăng. Chưa tạo commit, cập nhật issue hoặc đổi trạng thái Project trong lần chuẩn bị này.
