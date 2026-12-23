"""Execute up to 33 real independent AI test runs for GQ-12..GQ-22.

Rules enforced by this script:
- Never runs in mock mode (refuses if /health reports llm_mode == 'mock' or llm_configured != true).
- Every run creates a brand-new session (POST /api/sessions) and sends history_limit=0.
- Uses the exact question string from docs/golden_questions.csv without modification.
- Never overwrites existing raw output files or previous error records.
- Persists test_execution_log.csv incrementally after every single turn so mid-run stops are recoverable.
- Supports --resume (skip completed turns) and --retry-errors (retry ERROR/TIMEOUT as distinct RETRY records).
- Records HTTP 401, 403, 429, 500, 502, 503, non-JSON responses, and timeouts to log + evidence/service_errors/.
- Never writes secrets, passwords, or API keys into any log or output file.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[4]
BASE_DIR = Path(__file__).resolve().parents[1]
TARGET_IDS = [f"GQ-{i}" for i in range(12, 23)]
TESTER_NAME = "Võ Trần Bảo Châu (@vtbc0906)"

LOG_FIELDS = [
    "Test_ID", "Question_ID", "Run_Number", "Execution_Date", "Execution_Time",
    "Timezone", "Application", "Application_Version", "Model_Name", "Model_Version",
    "Input_File", "Output_File", "Source", "Response_Time", "Execution_Status",
    "Error_Details", "Tester",
]


def get_git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT,
            text=True,
            encoding="utf-8",
        ).strip()
    except Exception:
        return "unknown"


def load_questions(csv_path: Path) -> dict[str, dict[str, str]]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = {row["Mã câu hỏi"].strip(): row for row in csv.DictReader(f)}
    missing = [qid for qid in TARGET_IDS if qid not in rows]
    if missing:
        raise RuntimeError(f"Missing question IDs in {csv_path}: {missing}")
    return rows


def load_existing_log(log_csv_path: Path) -> list[dict[str, str]]:
    if not log_csv_path.exists():
        return []
    with log_csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save_log_atomic(log_csv_path: Path, rows: list[dict[str, str]]) -> None:
    tmp_path = log_csv_path.with_suffix(".csv.tmp")
    with tmp_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    tmp_path.replace(log_csv_path)


def extract_session_id_from_raw(raw_path: Path) -> str:
    if not raw_path.is_file():
        return ""
    text = raw_path.read_text(encoding="utf-8")
    m = re.search(r"\*\*Session ID:\*\*\s*`([^`]*)`", text)
    return m.group(1).strip() if m else ""


def parse_error_payload(resp: httpx.Response) -> tuple[str, str]:
    """Return (error_code, human_readable_detail) without exposing secrets."""
    try:
        data = resp.json()
    except ValueError:
        snippet = resp.text[:1000].strip()
        return f"HTTP_{resp.status_code}_NON_JSON", f"HTTP {resp.status_code}: {snippet}"

    err_obj = data.get("error") if isinstance(data, dict) else None
    if isinstance(err_obj, dict):
        code = str(err_obj.get("code") or f"HTTP_{resp.status_code}")
        msg = str(err_obj.get("message") or "")
        return code, f"HTTP {resp.status_code} [{code}]: {msg}"
    return f"HTTP_{resp.status_code}", f"HTTP {resp.status_code}: {json.dumps(data, ensure_ascii=False)[:1000]}"


def next_retry_suffix(base_raw_dir: Path, run_number: int, existing_tids: set[str], base_tid: str) -> tuple[str, str]:
    idx = 1
    while True:
        retry_tid = f"{base_tid}-RETRY{idx}"
        retry_rel = f"raw_outputs/{base_raw_dir.name}/R{run_number:02d}_retry{idx}.md"
        if retry_tid not in existing_tids and not (BASE_DIR / retry_rel).exists():
            return retry_tid, retry_rel
        idx += 1


def write_raw_output_md(
    out_path: Path,
    *,
    test_id: str,
    qid: str,
    run_number: int,
    question_group: str,
    question_text: str,
    expected_answer: str,
    ref_source: str,
    timestamp_iso: str,
    app_name: str,
    app_version: str,
    model_name: str,
    model_version: str,
    config_notes: str,
    session_id: str,
    request_payload: dict,
    http_status: int | None,
    chat_response_time_s: float,
    total_time_s: float,
    status: str,
    answer_text: str,
    citations: list,
    document_version_id: str,
    mode: str,
    error_detail: str,
) -> None:
    if out_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing raw output: {out_path}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    citations_pretty = json.dumps(citations, ensure_ascii=False, indent=2)
    req_pretty = json.dumps(request_payload, ensure_ascii=False, indent=2)
    content = f"""# Raw Output — {test_id}

## 1. Thông tin lượt chạy
- **Test ID:** `{test_id}`
- **Mã câu hỏi:** `{qid}`
- **Nhóm câu hỏi:** {question_group}
- **Lượt chạy:** `Run {run_number:02d}`
- **Thời gian thực thi:** `{timestamp_iso}`
- **Người thực hiện:** {TESTER_NAME}
- **Ứng dụng:** {app_name}
- **Phiên bản ứng dụng / Commit:** `{app_version}`
- **Model AI:** `{model_name}`
- **Phiên bản model:** `{model_version}`
- **Cấu hình liên quan:** {config_notes}
- **Session ID:** `{session_id}`
- **Document Version ID:** `{document_version_id}`
- **LLM Mode trả về:** `{mode}`
- **HTTP Status:** `{http_status if http_status is not None else 'N/A'}`
- **Thời gian phản hồi AI (`/api/chat`):** `{chat_response_time_s:.3f}s`
- **Tổng thời gian lượt (kèm tạo session):** `{total_time_s:.3f}s`
- **Trạng thái thực thi:** `{status}`

## 2. Input nguyên văn
```text
{question_text}
```

### Request Payload gửi API (`POST /api/chat`)
```json
{req_pretty}
```

## 3. Output nguyên văn từ AI
```text
{answer_text}
```

## 4. Nguồn tham chiếu do hệ thống / AI trả về (`citations`)
```json
{citations_pretty}
```

## 5. Thông tin lỗi (nếu có)
```text
{error_detail or 'Không có'}
```

## 6. Tham chiếu Golden Answer (để Reviewer đối chiếu sau)
- **Đáp án chuẩn (`docs/golden_questions.csv`):** {expected_answer}
- **Nguồn tham chiếu chuẩn:** {ref_source}
"""
    out_path.write_text(content, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Run 33 independent real AI tests for GQ-12..GQ-22.")
    ap.add_argument("--base-url", required=True, help="Running FastAPI base URL (e.g. http://127.0.0.1:8000 or https://hcmuehub.online)")
    ap.add_argument("--model-name", default=None, help="Configured LLM model name (recommended to specify explicitly)")
    ap.add_argument("--model-version", default="N/A", help="Model version if known")
    ap.add_argument("--runs", type=int, default=3, help="Independent runs per question (default: 3)")
    ap.add_argument("--pause", type=float, default=4.0, help="Seconds to pause between calls")
    ap.add_argument("--timeout", type=float, default=90.0, help="HTTP timeout in seconds")
    ap.add_argument("--limit", type=int, default=0, help="Maximum new turns to execute in this invocation (0 = no limit)")
    ap.add_argument("--resume", action="store_true", help="Resume without re-running turns already recorded in test_execution_log.csv")
    ap.add_argument("--retry-errors", action="store_true", help="With --resume, retry ERROR/TIMEOUT turns into separate RETRY records without deleting prior errors")
    args = ap.parse_args()

    if args.runs < 3:
        sys.exit("ERROR: Minimum 3 independent runs per question is required.")
    if args.retry_errors and not args.resume:
        sys.exit("ERROR: --retry-errors must be combined with --resume.")

    log_csv_path = BASE_DIR / "test_execution_log.csv"
    existing_rows = load_existing_log(log_csv_path)

    # Protect against accidental overwrite of existing evidence/logs when --resume is not set.
    if not args.resume:
        existing_raw = list((BASE_DIR / "raw_outputs").glob("*/*.md")) if (BASE_DIR / "raw_outputs").exists() else []
        if existing_rows or existing_raw:
            sys.exit(
                "REFUSED: Existing log or raw outputs detected. "
                "Use --resume to continue unfinished turns without overwriting existing raw outputs."
            )

    questions = load_questions(ROOT / "docs" / "golden_questions.csv")
    user = os.getenv("API_USERNAME", "").strip() or os.getenv("TEAM_USERNAME", "").strip()
    pwd = os.getenv("API_PASSWORD", "") or os.getenv("TEAM_PASSWORD", "")
    auth = httpx.BasicAuth(user, pwd) if user else None

    commit_hash = get_git_commit()
    client = httpx.Client(base_url=args.base_url.rstrip("/"), auth=auth, timeout=args.timeout, trust_env=False)

    health_resp = client.get("/health")
    if health_resp.status_code != 200:
        sys.exit(f"BLOCKED: /health returned HTTP {health_resp.status_code}: {health_resp.text[:300]}")
    try:
        health = health_resp.json()
    except ValueError:
        sys.exit(f"BLOCKED: /health returned non-JSON: {health_resp.text[:300]}")

    llm_mode = str(health.get("llm_mode", "")).lower()
    if llm_mode == "mock" or not health.get("llm_configured"):
        sys.exit(f"BLOCKED: Server is not running real AI (health={health}). Refusing to execute mock/unconfigured runs.")

    probe = client.post("/api/sessions")
    if probe.status_code == 401:
        sys.exit("BLOCKED: 401 TEAM_LOGIN_REQUIRED. Set API_USERNAME/API_PASSWORD environment variables.")
    if probe.status_code == 403:
        sys.exit("BLOCKED: 403 Forbidden on probe POST /api/sessions.")
    if probe.status_code != 201:
        sys.exit(f"BLOCKED: Probe POST /api/sessions failed with HTTP {probe.status_code}: {probe.text[:300]}")

    openapi = client.get("/openapi.json")
    try:
        app_info = openapi.json().get("info", {}) if openapi.status_code == 200 else {}
    except ValueError:
        app_info = {}
    app_name = app_info.get("title", "HCMUE Admissions Chatbot – SRS v1.1")
    app_ver_num = app_info.get("version", "0.7.0")
    app_version = f"v{app_ver_num} (repo commit {commit_hash})"

    env_model = os.getenv("GEMINI_MODEL", "").strip()
    if args.model_name:
        model_name = args.model_name.strip()
    elif env_model:
        model_name = env_model
    elif llm_mode == "gemini":
        model_name = "UNCONFIRMED_SERVER_GEMINI_MODEL (default_in_code: gemini-3.5-flash-lite)"
        print("WARNING: --model-name not provided and /health does not expose GEMINI_MODEL.", file=sys.stderr)
    else:
        model_name = f"UNCONFIRMED_{llm_mode.upper()}_MODEL"

    err_dir = BASE_DIR / "evidence" / "service_errors"
    err_dir.mkdir(parents=True, exist_ok=True)
    (BASE_DIR / "evidence" / "screenshots").mkdir(parents=True, exist_ok=True)

    meta_path = BASE_DIR / "run_metadata.json"
    run_started_iso = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat()
    meta_record = {
        "updated_at": run_started_iso,
        "base_url": args.base_url.rstrip("/"),
        "health_status": health_resp.status_code,
        "health": health,
        "application": app_name,
        "application_version": app_version,
        "model_name": model_name,
        "model_version": args.model_version,
        "resume_mode": args.resume,
        "retry_errors": args.retry_errors,
    }
    meta_path.write_text(json.dumps(meta_record, ensure_ascii=False, indent=2), encoding="utf-8")

    rows_out = list(existing_rows)
    existing_tids = {r["Test_ID"].strip() for r in rows_out}
    completed_ok_pairs: set[tuple[str, int]] = set()
    attempted_pairs: set[tuple[str, int]] = set()
    seen_session_ids: set[str] = set()

    for r in rows_out:
        qid_r = r["Question_ID"].strip()
        run_r = int(r["Run_Number"].strip())
        attempted_pairs.add((qid_r, run_r))
        out_f = BASE_DIR / r["Output_File"].strip()
        sid = extract_session_id_from_raw(out_f)
        if sid:
            seen_session_ids.add(sid)
        if r["Execution_Status"].strip() == "EXECUTED_OK" and out_f.is_file():
            completed_ok_pairs.add((qid_r, run_r))

    config_notes = (
        f"base_url={args.base_url.rstrip('/')}; llm_mode={llm_mode}; "
        "history_limit=0; temperature=0.1; maxOutputTokens=2048"
    )

    executed_now = 0
    for run_num in range(1, args.runs + 1):
        for qid in TARGET_IDS:
            pair = (qid, run_num)
            base_tid = f"{qid}-R{run_num:02d}"

            if pair in completed_ok_pairs:
                print(f"[SKIP] {base_tid} already completed (EXECUTED_OK).")
                continue

            if pair in attempted_pairs:
                if not args.retry_errors:
                    print(f"[SKIP] {base_tid} already has a recorded attempt; pass --retry-errors to retry.")
                    continue
                test_id, raw_rel = next_retry_suffix(BASE_DIR / "raw_outputs" / qid, run_num, existing_tids, base_tid)
            else:
                test_id = base_tid
                raw_rel = f"raw_outputs/{qid}/R{run_num:02d}.md"

            if args.limit and executed_now >= args.limit:
                print(f"Reached --limit {args.limit}; stopping cleanly. Use --resume to continue.")
                return

            q_row = questions[qid]
            q_text = q_row["Câu hỏi"].strip()
            raw_abs = BASE_DIR / raw_rel
            if raw_abs.exists():
                sys.exit(f"REFUSED: Target raw output already exists: {raw_abs}")

            now_dt = dt.datetime.now(dt.timezone(dt.timedelta(hours=7)))
            exec_date = now_dt.strftime("%Y-%m-%d")
            exec_time = now_dt.strftime("%H:%M:%S")
            tz_str = "UTC+07:00"
            iso_ts = now_dt.isoformat()

            session_id = ""
            req_payload: dict = {}
            http_status: int | None = None
            answer_text = ""
            citations: list = []
            doc_version_id = ""
            mode_resp = ""
            exec_status = "ERROR"
            error_code = ""
            error_detail = ""
            endpoint_failed = ""
            raw_body_snippet = ""
            chat_elapsed = 0.0

            t_total_0 = time.perf_counter()
            try:
                s_resp = client.post("/api/sessions")
                if s_resp.status_code != 201:
                    http_status = s_resp.status_code
                    endpoint_failed = "POST /api/sessions"
                    error_code, error_detail = parse_error_payload(s_resp)
                    raw_body_snippet = s_resp.text[:1500]
                else:
                    try:
                        s_data = s_resp.json()
                    except ValueError:
                        s_data = {}
                    session_id = str(s_data.get("session_id") or "").strip()
                    if not session_id:
                        http_status = s_resp.status_code
                        endpoint_failed = "POST /api/sessions"
                        error_code = "INVALID_SESSION_RESPONSE"
                        error_detail = f"HTTP 201 without session_id: {s_resp.text[:500]}"
                        raw_body_snippet = s_resp.text[:1500]
                    elif session_id in seen_session_ids:
                        http_status = s_resp.status_code
                        endpoint_failed = "POST /api/sessions"
                        error_code = "DUPLICATE_SESSION_ID"
                        error_detail = f"Duplicate session_id returned by server: {session_id}"
                    else:
                        seen_session_ids.add(session_id)
                        req_payload = {"session_id": session_id, "question": q_text, "history_limit": 0}
                        t_chat_0 = time.perf_counter()
                        c_resp = client.post("/api/chat", json=req_payload)
                        chat_elapsed = round(time.perf_counter() - t_chat_0, 3)
                        http_status = c_resp.status_code
                        if c_resp.status_code == 200:
                            try:
                                payload = c_resp.json()
                            except ValueError:
                                endpoint_failed = "POST /api/chat"
                                error_code = "HTTP_200_NON_JSON"
                                error_detail = f"HTTP 200 returned non-JSON body: {c_resp.text[:1000]}"
                                raw_body_snippet = c_resp.text[:1500]
                            else:
                                if not isinstance(payload, dict):
                                    endpoint_failed = "POST /api/chat"
                                    error_code = "INVALID_JSON_TYPE"
                                    error_detail = f"Expected JSON object, got {type(payload).__name__}"
                                    raw_body_snippet = c_resp.text[:1500]
                                else:
                                    answer_text = str(payload.get("answer") or "")
                                    citations = payload.get("citations") or []
                                    doc_version_id = str(payload.get("document_version_id") or "")
                                    mode_resp = str(payload.get("mode") or "")
                                    if mode_resp == "mock":
                                        endpoint_failed = "POST /api/chat"
                                        error_code = "MOCK_MODE_RESPONSE"
                                        error_detail = "Server returned mode=mock; invalid for real AI testing."
                                    elif not answer_text.strip():
                                        endpoint_failed = "POST /api/chat"
                                        error_code = "EMPTY_ANSWER"
                                        error_detail = "Empty answer returned with HTTP 200."
                                        raw_body_snippet = c_resp.text[:1500]
                                    else:
                                        exec_status = "EXECUTED_OK"
                        else:
                            endpoint_failed = "POST /api/chat"
                            error_code, error_detail = parse_error_payload(c_resp)
                            raw_body_snippet = c_resp.text[:1500]
            except httpx.TimeoutException as exc:
                exec_status = "TIMEOUT"
                endpoint_failed = "POST /api/chat" if session_id else "POST /api/sessions"
                error_code = "ERR_TIMEOUT"
                error_detail = f"{type(exc).__name__}: {exc}"
            except httpx.HTTPError as exc:
                exec_status = "ERROR"
                endpoint_failed = "POST /api/chat" if session_id else "POST /api/sessions"
                error_code = type(exc).__name__
                error_detail = f"{type(exc).__name__}: {exc}"

            total_elapsed = round(time.perf_counter() - t_total_0, 3)
            if exec_status != "EXECUTED_OK" and chat_elapsed == 0.0:
                chat_elapsed = total_elapsed

            if exec_status in ("ERROR", "TIMEOUT"):
                err_file = err_dir / f"{test_id}_error.json"
                if err_file.exists():
                    sys.exit(f"REFUSED: Error evidence file already exists: {err_file}")
                err_file.write_text(
                    json.dumps(
                        {
                            "test_id": test_id,
                            "question_id": qid,
                            "run": run_num,
                            "timestamp": iso_ts,
                            "endpoint": endpoint_failed,
                            "http_status": http_status,
                            "error_code": error_code,
                            "status": exec_status,
                            "chat_response_time_s": chat_elapsed,
                            "total_time_s": total_elapsed,
                            "error_detail": error_detail,
                            "raw_body_snippet": raw_body_snippet,
                        },
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )

            write_raw_output_md(
                raw_abs,
                test_id=test_id,
                qid=qid,
                run_number=run_num,
                question_group=q_row["Nhóm"],
                question_text=q_text,
                expected_answer=q_row["Đáp án chuẩn"],
                ref_source=q_row["Nguồn tham chiếu"],
                timestamp_iso=iso_ts,
                app_name=app_name,
                app_version=app_version,
                model_name=model_name,
                model_version=args.model_version,
                config_notes=config_notes,
                session_id=session_id,
                request_payload=req_payload,
                http_status=http_status,
                chat_response_time_s=chat_elapsed,
                total_time_s=total_elapsed,
                status=exec_status,
                answer_text=answer_text,
                citations=citations,
                document_version_id=doc_version_id,
                mode=mode_resp,
                error_detail=error_detail,
            )

            source_summary = "; ".join(
                f"{c.get('source_id', '')}:{c.get('section', '')}" for c in citations
            ) if citations else "Không có citations"

            new_row = {
                "Test_ID": test_id,
                "Question_ID": qid,
                "Run_Number": f"{run_num:02d}",
                "Execution_Date": exec_date,
                "Execution_Time": exec_time,
                "Timezone": tz_str,
                "Application": app_name,
                "Application_Version": app_version,
                "Model_Name": model_name,
                "Model_Version": args.model_version,
                "Input_File": raw_rel,
                "Output_File": raw_rel,
                "Source": source_summary,
                "Response_Time": f"{chat_elapsed:.3f}s",
                "Execution_Status": exec_status,
                "Error_Details": error_detail,
                "Tester": TESTER_NAME,
            }
            rows_out.append(new_row)
            existing_tids.add(test_id)
            attempted_pairs.add(pair)
            if exec_status == "EXECUTED_OK":
                completed_ok_pairs.add(pair)

            # Persist immediately after every single turn to guarantee crash/stop recovery.
            save_log_atomic(log_csv_path, rows_out)
            executed_now += 1

            print(f"[{test_id}] status={exec_status} http={http_status} chat_time={chat_elapsed:.3f}s")
            if args.pause > 0 and not (args.limit and executed_now >= args.limit):
                time.sleep(args.pause)

    print(f"Completed invocation: {executed_now} new turns executed, {len(rows_out)} total rows in {log_csv_path}")


if __name__ == "__main__":
    main()
