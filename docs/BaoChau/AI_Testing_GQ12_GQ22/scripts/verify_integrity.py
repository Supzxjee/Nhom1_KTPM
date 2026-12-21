"""Verify integrity of AI testing artifacts for GQ-12..GQ-22."""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BASE_DIR = Path(__file__).resolve().parents[1]
EXPECTED_QUESTIONS = [f"GQ-{i}" for i in range(12, 23)]


def load_golden_questions() -> dict[str, str]:
    gq_path = ROOT / "docs" / "golden_questions.csv"
    with gq_path.open("r", encoding="utf-8-sig", newline="") as f:
        return {r["Mã câu hỏi"].strip(): r["Câu hỏi"].strip() for r in csv.DictReader(f)}


def extract_section_block(md_text: str, heading_prefix: str) -> str:
    pattern = re.compile(
        rf"{re.escape(heading_prefix)}\s*\n```text\n(.*?)\n```",
        re.DOTALL,
    )
    m = pattern.search(md_text)
    return m.group(1) if m else ""


def extract_field(md_text: str, label: str) -> str:
    m = re.search(rf"\*\*{re.escape(label)}:\*\*\s*`([^`]*)`", md_text)
    return m.group(1).strip() if m else ""


def main() -> int:
    log_path = BASE_DIR / "test_execution_log.csv"
    res_path = BASE_DIR / "test_results.csv"

    errors: list[str] = []
    if not log_path.exists():
        errors.append(f"Missing {log_path}")
    if not res_path.exists():
        errors.append(f"Missing {res_path}")
    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1

    golden_questions = load_golden_questions()

    with log_path.open("r", encoding="utf-8-sig", newline="") as f:
        log_rows = list(csv.DictReader(f))
    with res_path.open("r", encoding="utf-8-sig", newline="") as f:
        res_rows = list(csv.DictReader(f))

    initial_log_rows = [r for r in log_rows if "-RETRY" not in r["Test_ID"].strip()]
    initial_res_rows = [r for r in res_rows if "-RETRY" not in r["Test_ID"].strip()]

    if len(initial_log_rows) != 33:
        errors.append(f"test_execution_log.csv has {len(initial_log_rows)} initial runs, expected 33")
    if len(initial_res_rows) != 33:
        errors.append(f"test_results.csv has {len(initial_res_rows)} initial runs, expected 33")

    log_qids = Counter(r["Question_ID"].strip() for r in initial_log_rows)
    res_qids = Counter(r["Question_ID"].strip() for r in initial_res_rows)

    for qid in EXPECTED_QUESTIONS:
        if log_qids[qid] < 3:
            errors.append(f"{qid} has {log_qids[qid]} initial runs in log, expected >= 3")
        if res_qids[qid] < 3:
            errors.append(f"{qid} has {res_qids[qid]} initial runs in results, expected >= 3")

    log_tids = [r["Test_ID"].strip() for r in log_rows]
    res_tids = [r["Test_ID"].strip() for r in res_rows]
    if len(set(log_tids)) != len(log_tids):
        errors.append("Duplicate Test_ID in test_execution_log.csv")
    if len(set(res_tids)) != len(res_tids):
        errors.append("Duplicate Test_ID in test_results.csv")
    if set(log_tids) != set(res_tids):
        errors.append("Mismatch between Test_IDs in log and results")

    seen_sessions: dict[str, str] = {}
    for r in log_rows:
        tid = r["Test_ID"].strip()
        qid = r["Question_ID"].strip()
        in_f = BASE_DIR / r["Input_File"].strip()
        out_f = BASE_DIR / r["Output_File"].strip()
        if not in_f.is_file():
            errors.append(f"{tid}: missing Input_File {in_f}")
        if not out_f.is_file():
            errors.append(f"{tid}: missing Output_File {out_f}")
        if not r["Execution_Date"].strip() or not r["Execution_Time"].strip() or not r["Timezone"].strip():
            errors.append(f"{tid}: missing execution timestamp/timezone")
        if not r["Model_Name"].strip() or not r["Application_Version"].strip():
            errors.append(f"{tid}: missing model name or application version")
        if not r["Response_Time"].strip():
            errors.append(f"{tid}: missing Response_Time")

        status = r["Execution_Status"].strip()
        if status in ("ERROR", "TIMEOUT"):
            if not r["Error_Details"].strip():
                errors.append(f"{tid}: status {status} missing Error_Details")
            err_json = BASE_DIR / "evidence" / "service_errors" / f"{tid}_error.json"
            if not err_json.is_file():
                errors.append(f"{tid}: missing error evidence file {err_json}")

        if out_f.is_file():
            txt = out_f.read_text(encoding="utf-8")
            raw_input = extract_section_block(txt, "## 2. Input nguyên văn")
            if raw_input.strip() != golden_questions.get(qid, ""):
                errors.append(f"{tid}: raw input does not match docs/golden_questions.csv for {qid}")
            if '"history_limit": 0' not in txt and status == "EXECUTED_OK":
                errors.append(f"{tid}: missing history_limit=0 in request payload")
            sid = extract_field(txt, "Session ID")
            if status == "EXECUTED_OK":
                if not sid:
                    errors.append(f"{tid}: missing Session ID in raw output")
                elif sid in seen_sessions:
                    errors.append(f"{tid}: reused Session ID {sid} already used by {seen_sessions[sid]}")
                else:
                    seen_sessions[sid] = tid
                raw_output = extract_section_block(txt, "## 3. Output nguyên văn từ AI")
                if not raw_output.strip() or "[MOCK" in raw_output:
                    errors.append(f"{tid}: empty or mock raw output in {out_f}")

    log_by_id = {r["Test_ID"].strip(): r for r in log_rows}

    for r in res_rows:
        tid = r["Test_ID"].strip()
        result = r["Result"].strip()
        log_row = log_by_id.get(tid, {})
        status = log_row.get("Execution_Status", "").strip()

        if result not in ("PASS", "FAIL", "NEEDS_REVIEW"):
            errors.append(f"{tid}: invalid Result {result}")

        try:
            total = float(r["Total_Score"].strip())
            if not 0 <= total <= 4:
                errors.append(f"{tid}: Total_Score {total} out of range 0..4")
        except ValueError:
            total = None
            errors.append(f"{tid}: non-numeric Total_Score {r['Total_Score']}")

        component_cols = (
            "Accuracy_Score",
            "Completeness_Score",
            "Source_Score",
        )

        if status in ("ERROR", "TIMEOUT"):
            for col in component_cols:
                if r[col].strip() != "N/A":
                    errors.append(
                        f"{tid}: {col} must be N/A for {status}, got {r[col]}"
                    )
            if r["Other_Rubric_Scores"].strip() != (
                "KhongBia=N/A; XuLyPhuHop=N/A"
            ):
                errors.append(f"{tid}: invalid Other_Rubric_Scores for service error")
            if total != 0 or result != "FAIL":
                errors.append(
                    f"{tid}: service error must have Total_Score=0 and Result=FAIL"
                )
        elif status == "EXECUTED_OK":
            for col in component_cols:
                if r[col].strip() not in ("0", "1"):
                    errors.append(
                        f"{tid}: invalid {col}={r[col]} (expected 0 or 1)"
                    )

            other = r["Other_Rubric_Scores"].strip()
            if other not in (
                "KhongBia=0; XuLyPhuHop=0",
                "KhongBia=0; XuLyPhuHop=1",
                "KhongBia=1; XuLyPhuHop=0",
                "KhongBia=1; XuLyPhuHop=1",
            ):
                errors.append(f"{tid}: invalid Other_Rubric_Scores={other}")

            other_values = {}
            if other:
                try:
                    other_values = {
                        item.split("=")[0]: int(item.split("=")[1])
                        for item in other.split("; ")
                    }
                except (ValueError, IndexError):
                    errors.append(f"{tid}: malformed Other_Rubric_Scores={other}")

            if total is not None:
                if total == 4 and (
                    any(r[col].strip() != "1" for col in component_cols)
                    or other_values != {"KhongBia": 1, "XuLyPhuHop": 1}
                ):
                    errors.append(
                        f"{tid}: Total_Score=4 requires all four rubric attributes to pass"
                    )

                # GQ-12..GQ-22 la cac cau hoi co noi dung thuc te:
                # bat buoc dung thong tin, co can cu, khong bia va xu ly phu hop.
                # Source_Score=N/A khong duoc tu dong PASS trong bo du lieu nay.
                should_pass = (
                    total >= 3
                    and r["Accuracy_Score"].strip() == "1"
                    and r["Source_Score"].strip() == "1"
                    and other_values.get("KhongBia") == 1
                    and other_values.get("XuLyPhuHop") == 1
                )
                expected_result = "PASS" if should_pass else "FAIL"
                if result != expected_result:
                    errors.append(
                        f"{tid}: Result={result}, expected {expected_result}"
                    )
        else:
            errors.append(f"{tid}: unsupported execution status {status}")

    pass_count = sum(1 for r in res_rows if r["Result"].strip() == "PASS")
    fail_count = sum(1 for r in res_rows if r["Result"].strip() == "FAIL")
    nr_count = sum(1 for r in res_rows if r["Result"].strip() == "NEEDS_REVIEW")
    err_count = sum(1 for r in log_rows if r["Execution_Status"].strip() == "ERROR")
    to_count = sum(1 for r in log_rows if r["Execution_Status"].strip() == "TIMEOUT")

    summary_path = BASE_DIR / "test_summary.md"
    if summary_path.is_file():
        summary_txt = summary_path.read_text(encoding="utf-8")
        for label, expected_val in [
            ("PASS", pass_count),
            ("FAIL", fail_count),
            ("ERROR", err_count),
            ("TIMEOUT", to_count),
        ]:
            if str(expected_val) not in summary_txt:
                errors.append(f"test_summary.md may be out of sync: count {expected_val} for {label} not found")

    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1

    print(
        f"INTEGRITY OK: 11 questions, {len(initial_log_rows)} initial runs "
        f"({len(log_rows)} total log rows), PASS={pass_count}, FAIL={fail_count}, "
        f"ERROR={err_count} (ERROR log rows map 1:1 to FAIL service-error rows, "
        f"not additional rows), TIMEOUT={to_count}, NEEDS_REVIEW={nr_count}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
