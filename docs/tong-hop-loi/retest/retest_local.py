"""Kiểm thử xác nhận (retest) các lỗi đang mở trên mã ứng dụng hiện tại – issue #26.

Không sửa mã ứng dụng. Chạy từ thư mục gốc repo:
    python docs/tong-hop-loi/retest/retest_local.py --out docs/tong-hop-loi/retest/ket-qua

Các ca chạy được không cần AI thật:
  RT-28  BUG-01 / #28  lưu đồng thời vượt giới hạn 5 ngành (uvicorn thật, 20 phiên × 12 yêu cầu song song)
  RT-29  BUG-02 / #29  tự nạp tài liệu ở trạng thái active, bỏ qua Nháp → Đã kiểm tra
  RT-B03 BUG-03        câu fallback có ký tự xuống dòng vẫn gắn nguồn (LLM được thay bằng hàm trả cố định)
  RT-31/32/37          đoạn cần cho đáp án không nằm trong 5 đoạn truy xuất (tầng retrieval, xác định)
#33 và #34 cần Gemini thật nên không retest ở đây.
"""
import unicodedata, argparse, asyncio, datetime as dt, json, os, socket, sqlite3, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
FALLBACK_NL = 'Chưa\ntìm thấy thông tin có căn cứ trong tài liệu tuyển sinh đang kích hoạt.'


def git_rev():
    try:
        return subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    except Exception:
        return 'unknown'


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


# ---------------------------------------------------------------- RT-28
def rt28(trials=20):
    import httpx
    tmp = Path(tempfile.mkdtemp())
    port = free_port()
    env = dict(os.environ, DB_PATH=str(tmp / 'qa.db'), LLM_MODE='mock', AUTO_SEED='0',
               ADMIN_TOKEN='test-admin-token', TEAM_USERNAME='', TEAM_PASSWORD='')
    srv = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'app.main:app', '--port', str(port), '--workers', '1'],
                           cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        base = f'http://127.0.0.1:{port}'
        for _ in range(100):
            try:
                if httpx.get(base + '/health', timeout=1).status_code == 200: break
            except Exception: time.sleep(0.1)
        codes = ['7140201', '7140202', '7140203', '7140204', '7140205', '7140206',
                 '7140208', '7140209', '7140210', '7140211', '7140212', '7140213']

        async def run():
            out = []
            async with httpx.AsyncClient(base_url=base, timeout=30) as c:
                for t in range(trials):
                    sid = (await c.post('/api/sessions')).json()['session_id']
                    rs = await asyncio.gather(*[c.post(f'/api/sessions/{sid}/favorites', json={'major_code': x}) for x in codes])
                    n = len((await c.get(f'/api/sessions/{sid}/favorites')).json()['items'])
                    out.append({'trial': t + 1, 'session_id': sid, 'status_codes': [r.status_code for r in rs], 'saved': n})
            return out
        res = asyncio.run(run())
    finally:
        srv.terminate(); srv.wait(timeout=10)
    over = [r for r in res if r['saved'] > 5]
    return {'id': 'RT-28', 'issue': '#28', 'bug': 'BUG-01', 'expected': 'Mỗi phiên lưu tối đa 5 ngành; yêu cầu thứ 6 trở đi nhận 409 FAVORITES_FULL',
            'actual': f'{len(over)}/{trials} phiên lưu quá 5 ngành; số ngành lưu được: {sorted({r["saved"] for r in res})}',
            'still_reproduces': bool(over), 'frequency': f'{len(over)}/{trials}', 'trials': res}


# ---------------------------------------------------------------- RT-29
def rt29():
    from fastapi.testclient import TestClient
    tmp = Path(tempfile.mkdtemp())
    os.environ.update(DB_PATH=str(tmp / 'fresh.db'), LLM_MODE='mock', ADMIN_TOKEN='test-admin-token',
                      TEAM_USERNAME='', TEAM_PASSWORD='')
    os.environ.pop('AUTO_SEED', None)            # cấu hình mặc định như khi deploy
    import importlib, app.main as m
    importlib.reload(m)
    with TestClient(m.create_app()) as c:
        con = sqlite3.connect(tmp / 'fresh.db'); con.row_factory = sqlite3.Row
        rows = [dict(r) for r in con.execute('SELECT version_id, source_id, status FROM document_versions')]
        con.close()
        sid = c.post('/api/sessions').json()['session_id']
        r = c.post('/api/chat', json={'session_id': sid, 'question': 'Ngành Sư phạm Toán học có bao nhiêu chỉ tiêu?', 'history_limit': 0})
    active = [x for x in rows if x['status'] == 'active']
    return {'id': 'RT-29', 'issue': '#29', 'bug': 'BUG-02',
            'expected': 'DB mới chưa có bản được quản trị viên xác minh: không có tài liệu active; chat trả 503 NO_ACTIVE_DOCUMENT',
            'actual': f'document_versions={rows}; POST /api/chat → HTTP {r.status_code}',
            'still_reproduces': bool(active) and r.status_code == 200, 'frequency': '1/1 (xác định)',
            'chat_status': r.status_code, 'chat_body': r.json()}


# ---------------------------------------------------------------- RT-B03
def rtb03():
    from fastapi.testclient import TestClient
    import importlib, app.main as m
    out = []
    for label, reply in [('fallback có xuống dòng (giống Gemini ở GQ-38 lượt 1)', FALLBACK_NL),
                         ('fallback nguyên văn (đối chứng)', m.FALLBACK)]:
        tmp = Path(tempfile.mkdtemp())
        os.environ.update(DB_PATH=str(tmp / 'b03.db'), LLM_MODE='mock', ADMIN_TOKEN='test-admin-token',
                          TEAM_USERNAME='', TEAM_PASSWORD='')
        os.environ.pop('AUTO_SEED', None)
        importlib.reload(m)
        m.answer = (lambda q, matches, settings, history=None, _r=reply: _r)   # thay mô hình bằng phản hồi cố định
        with TestClient(m.create_app()) as c:
            sid = c.post('/api/sessions').json()['session_id']
            r = c.post('/api/chat', json={'session_id': sid, 'question': 'Trường có đào tạo chương trình thạc sĩ không?', 'history_limit': 0})
        body = r.json()
        out.append({'variant': label, 'http': r.status_code, 'answer': body.get('answer'),
                    'citations': [x['section'] for x in body.get('citations', [])]})
    bug = out[0]['citations'] != [] and out[1]['citations'] == []
    return {'id': 'RT-B03', 'issue': '(chưa tạo)', 'bug': 'BUG-03',
            'expected': 'Câu trả lời "chưa tìm thấy" (dù có xuống dòng) không kèm nguồn – citations rỗng',
            'actual': f'Có xuống dòng → citations {out[0]["citations"]}; nguyên văn → citations {out[1]["citations"]}',
            'still_reproduces': bug, 'frequency': '1/1 (xác định khi mô hình chèn xuống dòng; 1/60 lượt Gemini thật)',
            'variants': out}


# ---------------------------------------------------------------- RT-31/32/37
def rt_retrieval():
    from app.retrieval import text_from_upload, retrieve, expand_query_with_catalog
    from app.database import initialize, db_connect
    p = ROOT / 'data' / 'HCMUE_SPS_2026.txt'
    text = text_from_upload(p.name, p.read_bytes())
    db = Path(tempfile.mkdtemp()) / 'cat.db'
    initialize(db, ROOT / 'data' / 'majors_2026_HCMUE_SPS_DU_THAO.csv')
    with db_connect(db) as c:
        cat = [(r['major_name'], r['major_code_7']) for r in c.execute(
            "SELECT major_name, major_code_7 FROM majors WHERE admission_year=2026 AND campus_code='SPS'")]
    cases = [
        ('RT-31a', '#31', 'GQ-01', 'Mã tuyển sinh của Trường Đại học Sư Phạm Thành phố Hồ Chí Minh năm 2026 là gì?', 'Mã tuyển sinh: SPS'),
        ('RT-31b', '#31', 'GQ-02', 'Tên trường đại học được nêu trong tài liệu tuyển sinh 2026 là gì?', 'TRƯỜNG ĐẠI HỌC SƯ PHẠM'),
        ('RT-37', '#37', 'GQ-24', 'Theo PDF tuyển sinh SPS năm 2026, hãy liệt kê đầy đủ các ngành có mã bắt đầu bằng 71402 và số lượng tuyển sinh là 50, kèm mã ngành.', '7140246'),
    ]
    from app.retrieval import chunks
    all_chunks = chunks(text)
    out = []
    for rid, iss, gq, q, needle in cases:
        m = retrieve(expand_query_with_catalog(q, cat), text, catalog=cat)
        got = [x['section'] for x in m]
        nf = lambda s: unicodedata.normalize('NFC', s).lower()
        need = [f'Đoạn {i}' for i, ch in enumerate(all_chunks, 1) if nf(needle) in nf(ch)]
        assert need, f'không tìm thấy "{needle}" trong tài liệu – sửa chuỗi kiểm tra'
        miss = not any(s in got for s in need)
        out.append({'id': rid, 'issue': iss, 'case': gq, 'retrieved': got, 'chunks_containing_answer': need[:6],
                    'still_reproduces': miss,
                    'actual': f'5 đoạn truy xuất {got}; đoạn chứa "{needle}": {need[:6]}'})
    q4 = 'Theo các dòng đánh số TT trong PDF tuyển sinh SPS năm 2026 tại trụ sở chính, có bao nhiêu mục chương trình/ngành được liệt kê?'
    m = retrieve(expand_query_with_catalog(q4, cat), text, catalog=cat)
    got = [x['section'] for x in m]
    out.append({'id': 'RT-32', 'issue': '#32', 'case': 'GQ-04', 'retrieved': got, 'total_chunks': len(all_chunks),
                'still_reproduces': len(got) <= 5,
                'actual': f'Chỉ {len(got)}/{len(all_chunks)} đoạn được đưa vào mô hình ({got}); danh mục TT 1–48 trải trên nhiều đoạn nên không thể đếm đủ'})
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    meta = {'run_at': dt.datetime.now().astimezone().isoformat(), 'commit': git_rev(), 'python': sys.version.split()[0],
            'note': 'Retest trên mã ứng dụng chưa sửa; LLM mock hoặc hàm trả cố định, không gọi Gemini.'}
    results = [rt28(), rt29(), rtb03(), *rt_retrieval()]
    (out / 'retest_results.json').write_text(json.dumps({'meta': meta, 'results': results}, ensure_ascii=False, indent=2), encoding='utf-8')
    for r in results:
        print(r['id'], r['issue'], 'VẪN TÁI HIỆN' if r['still_reproduces'] else 'KHÔNG TÁI HIỆN', '|', r['actual'][:200])
    print('commit', meta['commit'])
