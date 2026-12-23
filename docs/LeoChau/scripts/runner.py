"""Chạy TC-FR03-01..09 và TC-FR05-01..11 (TC-FR05-12 cần server riêng với AUTO_SEED mặc định, xem README_KIEM_THU.md).
Chạy 21 ca kiểm thử FR-03 / FR-05 trên server thật (uvicorn), ghi lại toàn bộ request/response."""
import json, os, sqlite3, sys, datetime, subprocess, time
from pathlib import Path
import httpx

BASE = os.getenv('QA_BASE', 'http://127.0.0.1:8765')
DB = os.getenv('QA_DB', 'qa_run.db')  # phải trùng DB_PATH của server
ADMIN = {'X-Admin-Token': os.getenv('QA_ADMIN_TOKEN', 'qa-admin-token')}
OUT = Path(os.getenv('QA_OUT', 'evidence_run')); OUT.mkdir(exist_ok=True)
c = httpx.Client(base_url=BASE, timeout=30)
results = {}


class Log:
    def __init__(self, tc):
        self.tc, self.lines = tc, []
    def call(self, method, url, **kw):
        r = c.request(method, url, **kw)
        body = kw.get('json')
        if 'files' in kw:
            body = {'multipart': {'file': kw['files']['file'][0], 'source_id': kw['data']['source_id']}}
        hdr = ' -H "X-Admin-Token: ***"' if 'headers' in kw else ''
        self.lines.append(f'>>> {method} {url}{hdr}' + (f'\n    body: {json.dumps(body, ensure_ascii=False)}' if body is not None else ''))
        try:
            rb = json.dumps(r.json(), ensure_ascii=False, indent=2)
        except Exception:
            rb = r.text or '(rỗng)'
        self.lines.append(f'<<< HTTP {r.status_code}\n{rb}\n')
        return r
    def db(self, sql, args=()):
        con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
        rows = [dict(x) for x in con.execute(sql, args)]; con.close()
        self.lines.append(f'[DB] {sql} {args if args else ""}\n     => {json.dumps(rows, ensure_ascii=False)}\n')
        return rows
    def note(self, s):
        self.lines.append(f'# {s}')
    def save(self, actual, status):
        results[self.tc] = {'actual': actual, 'status': status}
        head = (f'Test case : {self.tc}\nThời điểm : {datetime.datetime.now():%Y-%m-%d %H:%M:%S}\n'
                f'Môi trường: localhost uvicorn, commit 24f3a0e (main), LLM_MODE=mock\n'
                f'Kết quả   : {status}\nThực tế   : {actual}\n' + '=' * 70 + '\n')
        (OUT / f'{self.tc}.txt').write_text(head + '\n'.join(self.lines), encoding='utf-8')
        print(self.tc, status, '|', actual)


def new_session(log, preload=()):
    sid = log.call('POST', '/api/sessions').json()['session_id']
    for code in preload:
        log.call('POST', f'/api/sessions/{sid}/favorites', json={'major_code': code})
    if preload:
        log.note(f'--- Tiền điều kiện xong: đã lưu {len(preload)} ngành. Bắt đầu bước kiểm thử ---')
    return sid


def fav(log, sid):
    return [i['major_code'] for i in log.call('GET', f'/api/sessions/{sid}/favorites').json()['items']]


def err(r):
    try:
        return r.json().get('error', {}).get('code')
    except Exception:
        return None

FIVE = ['7140201', '7140202', '7140203', '7140204', '7140205']

# ---------------- FR-03 ----------------
L = Log('TC-FR03-01'); sid = new_session(L)
r = L.call('POST', f'/api/sessions/{sid}/favorites', json={'major_code': '7140209'}); items = fav(L, sid)
ok = r.status_code == 200 and r.json() == {'added': '7140209', 'count': 1} and items == ['7140209']
L.save(f'HTTP {r.status_code}, body {r.json()}; GET favorites = {items}', 'Pass' if ok else 'Fail')

L = Log('TC-FR03-02'); sid = new_session(L, FIVE[:4])
r = L.call('POST', f'/api/sessions/{sid}/favorites', json={'major_code': '7140205'}); items = fav(L, sid)
ok = r.status_code == 200 and r.json().get('count') == 5 and items == FIVE
L.save(f'HTTP {r.status_code}, body {r.json()}; GET favorites có {len(items)} ngành', 'Pass' if ok else 'Fail')

L = Log('TC-FR03-03'); sid = new_session(L, FIVE)
r = L.call('POST', f'/api/sessions/{sid}/favorites', json={'major_code': '7140206'}); items = fav(L, sid)
ok = r.status_code == 409 and err(r) == 'FAVORITES_FULL' and items == FIVE
L.save(f'HTTP {r.status_code}, error.code={err(r)}; danh sách vẫn {len(items)} ngành, 7140206 {"có" if "7140206" in items else "không có"}', 'Pass' if ok else 'Fail')

L = Log('TC-FR03-04'); sid = new_session(L, ['7140209'])
r = L.call('POST', f'/api/sessions/{sid}/favorites', json={'major_code': '7140209'}); items = fav(L, sid)
ok = r.status_code == 409 and err(r) == 'DUPLICATE_FAVORITE' and r.json()['error']['field'] == 'major_code' and items == ['7140209']
L.save(f'HTTP {r.status_code}, error.code={err(r)}, field={r.json()["error"]["field"]}; số ngành = {len(items)}', 'Pass' if ok else 'Fail')

L = Log('TC-FR03-05'); sid = new_session(L, FIVE)
r = L.call('POST', f'/api/sessions/{sid}/favorites', json={'major_code': '7140203'}); items = fav(L, sid)
ok = r.status_code == 409 and err(r) == 'DUPLICATE_FAVORITE' and items == FIVE
L.save(f'HTTP {r.status_code}, error.code={err(r)}; danh sách vẫn {len(items)} ngành', 'Pass' if ok else 'Fail')

L = Log('TC-FR03-06'); sid = new_session(L)
r = L.call('POST', f'/api/sessions/{sid}/favorites', json={'major_code': '9999999'}); items = fav(L, sid)
ok = r.status_code == 404 and err(r) == 'MAJOR_NOT_FOUND' and items == []
L.save(f'HTTP {r.status_code}, error.code={err(r)}; danh sách = {items}', 'Pass' if ok else 'Fail')

L = Log('TC-FR03-07'); sid = new_session(L, FIVE)
r = L.call('POST', f'/api/sessions/{sid}/favorites', json={'major_code': '9999999'}); items = fav(L, sid)
ok = r.status_code == 404 and err(r) == 'MAJOR_NOT_FOUND' and items == FIVE
L.save(f'HTTP {r.status_code}, error.code={err(r)}; danh sách vẫn {len(items)} ngành', 'Pass' if ok else 'Fail')

L = Log('TC-FR03-08'); sid = new_session(L)
r = L.call('POST', f'/api/sessions/{sid}/favorites', json={'major_code': '714020'})
r2 = L.call('POST', f'/api/sessions/{sid}/favorites', json={'major_code': '71402099'}); items = fav(L, sid)
ok = all(x.status_code == 422 and err(x) == 'INVALID_MAJOR_CODE' for x in (r, r2)) and items == []
L.save(f'714020 → HTTP {r.status_code} {err(r)}; 71402099 → HTTP {r2.status_code} {err(r2)}; danh sách = {items}', 'Pass' if ok else 'Fail')

L = Log('TC-FR03-09'); sid = new_session(L)
r = L.call('POST', f'/api/sessions/{sid}/favorites', json={'major_code': '7140202SN'}); items = fav(L, sid)
ok = r.status_code == 422 and err(r) == 'INVALID_MAJOR_CODE' and items == []
L.save(f'HTTP {r.status_code}, error.code={err(r)}; danh sách = {items}', 'Pass' if ok else 'Fail')

# ---------------- FR-05 ----------------
def upload(log, name, text):
    return log.call('POST', '/api/admin/documents', headers=ADMIN,
                    files={'file': (name, text.encode('utf-8'), 'text/plain')}, data={'source_id': 'SRC-QA-LEOCHAU'})

def status_of(log, vid):
    rows = log.db('SELECT version_id,status,verified_at IS NOT NULL AS has_verified_at FROM document_versions WHERE version_id=?', (vid,))
    return rows[0]['status'] if rows else None

DOC_A = 'Muc 1. Hoc phi nam 2026 cua nganh Su pham Toan hoc la 0 dong do duoc mien hoc phi.\n'
DOC_B = 'Muc 2. Phien ban B: Nganh Su pham Tin hoc tuyen sinh nam 2026 tai co so SPS.\n'

L = Log('TC-FR05-01')
r = upload(L, 'doc_A.txt', DOC_A); A = r.json().get('version_id'); st = status_of(L, A)
ok = r.status_code == 201 and r.json().get('status') == 'draft' and A.startswith('DV-') and st == 'draft'
L.save(f'HTTP {r.status_code}, status={r.json().get("status")}, version_id={A}; DB status={st}', 'Pass' if ok else 'Fail')

L = Log('TC-FR05-02'); L.note(f'Tiền điều kiện: A={A} đang draft')
r = L.call('POST', f'/api/admin/documents/{A}/verify', headers=ADMIN, json={'confirmed': False}); st = status_of(L, A)
ok = r.status_code == 422 and err(r) == 'CONFIRMATION_REQUIRED' and st == 'draft'
L.save(f'HTTP {r.status_code}, error.code={err(r)}; A vẫn {st}', 'Pass' if ok else 'Fail')

L = Log('TC-FR05-03')
r = L.call('POST', f'/api/admin/documents/{A}/activate', headers=ADMIN); st = status_of(L, A)
ok = r.status_code == 409 and err(r) == 'INVALID_STATE' and st == 'draft'
L.save(f'HTTP {r.status_code}, error.code={err(r)}; A vẫn {st}', 'Pass' if ok else 'Fail')

L = Log('TC-FR05-04')
r = L.call('POST', f'/api/admin/documents/{A}/verify', headers=ADMIN, json={'confirmed': True}); st = status_of(L, A)
ok = r.status_code == 200 and r.json().get('status') == 'verified' and st == 'verified'
L.save(f'HTTP {r.status_code}, status={r.json().get("status")}; DB status={st}', 'Pass' if ok else 'Fail')

L = Log('TC-FR05-05')
r = L.call('POST', f'/api/admin/documents/{A}/verify', headers=ADMIN, json={'confirmed': True}); st = status_of(L, A)
ok = r.status_code == 409 and err(r) == 'INVALID_STATE' and st == 'verified'
L.save(f'HTTP {r.status_code}, error.code={err(r)}; A vẫn {st}', 'Pass' if ok else 'Fail')

L = Log('TC-FR05-06')
sid = new_session(L)
r0 = L.call('POST', '/api/chat', json={'session_id': sid, 'question': 'Hoc phi Su pham Toan hoc?', 'history_limit': 0})
L.note('Trước khi kích hoạt: chat phải trả 503 NO_ACTIVE_DOCUMENT')
r = L.call('POST', f'/api/admin/documents/{A}/activate', headers=ADMIN); st = status_of(L, A)
rc = L.call('POST', '/api/chat', json={'session_id': sid, 'question': 'Hoc phi Su pham Toan hoc?', 'history_limit': 0})
ok = r0.status_code == 503 and r.status_code == 200 and st == 'active' and rc.status_code == 200 and rc.json().get('document_version_id') == A
L.save(f'Chat trước: HTTP {r0.status_code} {err(r0)}; activate → HTTP {r.status_code}, status={r.json().get("status")}; DB={st}; chat sau → HTTP {rc.status_code}, document_version_id={rc.json().get("document_version_id")}', 'Pass' if ok else 'Fail')

L = Log('TC-FR05-07')
r = L.call('POST', f'/api/admin/documents/{A}/verify', headers=ADMIN, json={'confirmed': True}); st = status_of(L, A)
ok = r.status_code == 409 and err(r) == 'INVALID_STATE' and st == 'active'
L.save(f'HTTP {r.status_code}, error.code={err(r)}; A vẫn {st}', 'Pass' if ok else 'Fail')

L = Log('TC-FR05-08')
r = L.call('POST', f'/api/admin/documents/{A}/activate', headers=ADMIN); st = status_of(L, A)
act = L.db("SELECT COUNT(*) AS n FROM document_versions WHERE status='active'")[0]['n']
ok = r.status_code == 409 and err(r) == 'INVALID_STATE' and st == 'active' and act == 1
L.save(f'HTTP {r.status_code}, error.code={err(r)}; A vẫn {st}; số bản active = {act}', 'Pass' if ok else 'Fail')

L = Log('TC-FR05-09')
rB = upload(L, 'doc_B.txt', DOC_B); B = rB.json()['version_id']
L.call('POST', f'/api/admin/documents/{B}/verify', headers=ADMIN, json={'confirmed': True})
L.note(f'--- Tiền điều kiện xong: A={A} active, B={B} verified ---')
r = L.call('POST', f'/api/admin/documents/{B}/activate', headers=ADMIN)
sa, sb = status_of(L, A), status_of(L, B)
act = L.db("SELECT COUNT(*) AS n FROM document_versions WHERE status='active'")[0]['n']
rc = L.call('POST', '/api/chat', json={'session_id': sid, 'question': 'Nganh Su pham Tin hoc?', 'history_limit': 0})
ok = r.status_code == 200 and sa == 'replaced' and sb == 'active' and act == 1 and rc.json().get('document_version_id') == B
L.save(f'activate B → HTTP {r.status_code}; A={sa}, B={sb}; số bản active={act}; chat dùng {rc.json().get("document_version_id")}', 'Pass' if ok else 'Fail')

L = Log('TC-FR05-10')
r = L.call('POST', f'/api/admin/documents/{A}/verify', headers=ADMIN, json={'confirmed': True}); st = status_of(L, A)
ok = r.status_code == 409 and err(r) == 'INVALID_STATE' and st == 'replaced'
L.save(f'HTTP {r.status_code}, error.code={err(r)}; A vẫn {st}', 'Pass' if ok else 'Fail')

L = Log('TC-FR05-11')
r = L.call('POST', f'/api/admin/documents/{A}/activate', headers=ADMIN); sa, sb = status_of(L, A), status_of(L, B)
ok = r.status_code == 409 and err(r) == 'INVALID_STATE' and sa == 'replaced' and sb == 'active'
L.save(f'HTTP {r.status_code}, error.code={err(r)}; A={sa}, B={sb}', 'Pass' if ok else 'Fail')

json.dump({'A': A, 'B': B, 'results': results}, open(OUT / 'results.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
