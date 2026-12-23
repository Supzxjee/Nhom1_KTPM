r"""Chạy bộ Golden Questions trên server THẬT (không mock) và lưu nhật ký gốc.

Mỗi lượt = 1 phiên mới (POST /api/sessions) + 1 câu hỏi với history_limit=0, nên các lượt độc lập.
Lượt lỗi (HTTP != 200, timeout, mode=mock...) vẫn được ghi vào nhật ký, không bị bỏ.

Ví dụ (PowerShell):
  $env:API_USERNAME="<tài khoản nhóm>"; $env:API_PASSWORD="<mật khẩu nhóm>"
  .\.venv\Scripts\python.exe scripts/run_golden_ai.py --base-url https://hcmuehub.online --ids GQ-34..GQ-43 --runs 3

Kết quả: docs/ai-eval/<ngày>_<ids>/runs.jsonl (mỗi dòng 1 lượt, có request/response gốc).
Mật khẩu chỉ đọc từ biến môi trường, không ghi vào file.
"""
import argparse
import csv
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]


def parse_ids(spec, all_ids):
    if '..' in spec:
        a, b = spec.split('..')
        return [i for i in all_ids if a <= i <= b]
    return [x.strip() for x in spec.split(',')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base-url', required=True)
    ap.add_argument('--questions', default=str(ROOT / 'docs' / 'golden_questions.csv'))
    ap.add_argument('--ids', default='GQ-34..GQ-43')
    ap.add_argument('--runs', type=int, default=3)
    ap.add_argument('--pause', type=float, default=4.0, help='giây nghỉ giữa các lượt (tránh 429)')
    ap.add_argument('--out', default=None)
    ap.add_argument('--allow-mock', action='store_true', help='chỉ để thử script; lượt mock KHÔNG tính là AI thật')
    a = ap.parse_args()

    rows = {r['Mã câu hỏi'].strip(): r for r in csv.DictReader(open(a.questions, encoding='utf-8-sig'))}
    ids = parse_ids(a.ids, sorted(rows))
    stamp = dt.datetime.now().strftime('%Y-%m-%d_%H%M')
    out = Path(a.out or ROOT / 'docs' / 'ai-eval' / f'{stamp}_{ids[0]}_{ids[-1]}')
    out.mkdir(parents=True, exist_ok=True)
    auth = (os.environ['API_USERNAME'], os.environ.get('API_PASSWORD', '')) if os.getenv('API_USERNAME') else None
    c = httpx.Client(base_url=a.base_url.rstrip('/'), auth=auth, timeout=90)

    health = c.get('/health')
    probe = c.post('/api/sessions')  # /health công khai; kiểm tra đăng nhập nhóm trước khi chạy
    if probe.status_code == 401:
        sys.exit('401 TEAM_LOGIN_REQUIRED: sai/thiếu API_USERNAME hoặc API_PASSWORD (phân biệt hoa thường). Không chạy lượt nào.')
    meta = {'started_at': dt.datetime.now().astimezone().isoformat(), 'base_url': a.base_url,
            'health_status': health.status_code, 'health': health.json() if health.status_code == 200 else health.text[:300],
            'app_version': (c.get('/openapi.json').json().get('info', {}) if probe.status_code == 201 else None),
            'questions_file': a.questions, 'ids': ids, 'runs_per_question': a.runs,
            'gemini_model_note': 'Model do server cấu hình (GEMINI_MODEL); /health không trả tên model – ghi tay từ Railway Variables.'}
    (out / 'meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(meta, ensure_ascii=False))
    if health.status_code != 200:
        sys.exit('Server không sẵn sàng (/health != 200) – ghi Blocked, không chạy.')
    if meta['health'].get('llm_mode') != 'gemini' and not a.allow_mock:
        sys.exit(f"Server đang chạy llm_mode={meta['health'].get('llm_mode')} – không phải AI thật.")

    log = (out / 'runs.jsonl').open('a', encoding='utf-8')
    for run in range(1, a.runs + 1):          # chạy theo vòng: 34..43, rồi lại 34..43 (giảm ảnh hưởng tức thời)
        for qid in ids:
            q = rows[qid]['Câu hỏi'].strip()
            rec = {'question_id': qid, 'run': run, 'question': q, 'started_at': dt.datetime.now().astimezone().isoformat()}
            t0 = time.perf_counter()
            try:
                s = c.post('/api/sessions')
                rec['session_status'] = s.status_code
                sid = s.json().get('session_id')
                rec['session_id'] = sid
                req = {'session_id': sid, 'question': q, 'history_limit': 0}
                r = c.post('/api/chat', json=req)
                rec['request'] = req
                rec['http_status'] = r.status_code
                try:
                    rec['response'] = r.json()
                except ValueError:
                    rec['response_text'] = r.text[:2000]
            except httpx.HTTPError as e:
                rec['error'] = f'{type(e).__name__}: {e}'
            rec['latency_s'] = round(time.perf_counter() - t0, 2)
            log.write(json.dumps(rec, ensure_ascii=False) + '\n'); log.flush()
            resp = rec.get('response', {})
            print(qid, run, rec.get('http_status'), rec['latency_s'], (resp.get('answer') or str(resp.get('error') or rec.get('error')))[:90].replace('\n', ' '))
            time.sleep(a.pause)
    print('Đã lưu', out)


if __name__ == '__main__':
    main()
