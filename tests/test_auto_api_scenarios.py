"""Kịch bản kiểm thử tự động API (API-01 … API-14) – HCMUE Admissions Chatbot.

Mỗi kịch bản ghi: mã kịch bản, mã yêu cầu, dữ liệu, Expected. Danh sách ánh xạ đầy đủ:
docs/automation/ANH_XA_YEU_CAU.md.

Chế độ chạy
- Mặc định (in-process): FastAPI TestClient, DB SQLite tạm cho từng test, LLM_MODE=mock, AUTO_SEED=0.
  -> Câu trả lời AI là MOCK; chỉ chứng minh luồng API/trích dẫn, KHÔNG phải bằng chứng chất lượng AI thật.
- Live: đặt API_BASE_URL (vd. https://...up.railway.app) [+ API_USERNAME/API_PASSWORD = tài khoản nhóm].
  Câu hỏi AI dùng tài liệu đang Đang dùng của server (thiếu → BLOCKED/skip). API-13 thay tài liệu đang dùng
  nên chỉ chạy khi có QA_ADMIN_TOKEN và QA_ALLOW_ADMIN_WRITE=1 – KHÔNG bật trên server demo của nhóm.
  API-06 cần DB rỗng nên chỉ chạy in-process.
"""
import os
import uuid
from concurrent.futures import ThreadPoolExecutor

import httpx
import pytest

pytestmark = pytest.mark.api

LIVE_URL = os.getenv('API_BASE_URL', '').rstrip('/')
LIVE = bool(LIVE_URL)
ADMIN_TOKEN = os.getenv('QA_ADMIN_TOKEN', '') if LIVE else 'test-admin-token'
# Tài khoản nhóm (HTTP Basic) – dùng biến riêng vì conftest xóa TEAM_USERNAME/TEAM_PASSWORD khỏi môi trường test
API_USER, API_PASSWORD = os.getenv('API_USERNAME', ''), os.getenv('API_PASSWORD', '')
ADMIN = {'X-Admin-Token': ADMIN_TOKEN}
ADMIN_WRITE = (not LIVE) or (bool(ADMIN_TOKEN) and os.getenv('QA_ALLOW_ADMIN_WRITE') == '1')
FAVS = ['7140201', '7140202', '7140203', '7140204', '7140205', '7140206']

needs_admin_write = pytest.mark.skipif(not ADMIN_WRITE, reason='Live: cần QA_ADMIN_TOKEN và QA_ALLOW_ADMIN_WRITE=1')
needs_empty_db = pytest.mark.skipif(LIVE, reason='Cần DB rỗng (chỉ chạy in-process)')


@pytest.fixture
def api(request):
    """Client HTTP: TestClient in-process (mock) hoặc httpx tới server thật."""
    if LIVE:
        auth = (API_USER, API_PASSWORD) if API_USER else None
        with httpx.Client(base_url=LIVE_URL, auth=auth, timeout=60) as c:
            yield c
    else:
        yield request.getfixturevalue('client')


@pytest.fixture
def sid(api):
    r = api.post('/api/sessions')
    assert r.status_code == 201
    return r.json()['session_id']


@pytest.fixture
def llm_mode(api, record_property):
    mode = api.get('/health').json()['llm_mode']
    record_property('llm_mode', mode)  # hiện trong JUnit XML: mock hay gemini
    return mode


def err(r):
    return r.json()['error']['code']


def upload_verify_activate(api, text, source_id):
    r = api.post('/api/admin/documents', headers=ADMIN,
                 files={'file': ('qa_source.txt', text.encode('utf-8'), 'text/plain')}, data={'source_id': source_id})
    assert r.status_code == 201, r.text
    vid = r.json()['version_id']
    assert api.post(f'/api/admin/documents/{vid}/verify', headers=ADMIN, json={'confirmed': True}).status_code == 200
    assert api.post(f'/api/admin/documents/{vid}/activate', headers=ADMIN).status_code == 200
    return vid


def ensure_active_document(api, sid, source_id):
    """In-process: nạp tài liệu test qua đúng luồng FR-05. Live: dùng tài liệu đang Đang dùng của server,
    không thay thế; nếu server chưa có thì ca bị ghi BLOCKED (skip) thay vì Fail."""
    if not LIVE:
        return upload_verify_activate(api, DOC, source_id)
    probe = api.post('/api/chat', json={'session_id': sid, 'question': 'Xin chào', 'history_limit': 0})
    if probe.status_code == 503:
        pytest.skip(f'BLOCKED: server chưa có tài liệu Đang dùng / LLM lỗi ({err(probe)})')
    api.delete(f'/api/sessions/{sid}/messages')
    return None


DOC = 'Ngành Sư phạm Toán học mã 7140209 tuyển 140 chỉ tiêu năm 2026.\n\nNgành Giáo dục Tiểu học mã 7140202.'


# --------------------------------------------------------------------------- FR-02
def test_API01_tra_cuu_ma_nganh_hop_le(api):
    """API-01 | FR-02 | GET /api/majors/7140209?year=2026
    Expected: 200; major_name='Sư phạm Toán học'; admission_year=2026; campus_code='SPS'."""
    r = api.get('/api/majors/7140209', params={'year': '2026'})
    assert r.status_code == 200
    body = r.json()
    assert (body['major_name'], body['admission_year'], body['campus_code']) == ('Sư phạm Toán học', 2026, 'SPS')


@pytest.mark.parametrize('path, status, code', [
    ('/api/majors/714020?year=2026', 422, 'INVALID_MAJOR_CODE'),    # 6 chữ số (biên dưới)
    ('/api/majors/71402099?year=2026', 422, 'INVALID_MAJOR_CODE'),  # 8 chữ số (biên trên)
    ('/api/majors/7140202SN?year=2026', 422, 'INVALID_MAJOR_CODE'), # mã chữ-số
    ('/api/majors/7140209?year=2025', 422, 'INVALID_YEAR'),         # năm ngoài phạm vi
    ('/api/majors/9999999?year=2026', 404, 'MAJOR_NOT_FOUND'),      # đúng định dạng, không có
])
def test_API02_tra_cuu_ma_nganh_khong_hop_le(api, path, status, code):
    """API-02 | FR-02 | Mã sai độ dài/có chữ/năm sai/không tồn tại.
    Expected: đúng HTTP status + error.code; envelope {code,message,field}."""
    r = api.get(path)
    assert r.status_code == status
    assert err(r) == code
    assert set(r.json()['error']) == {'code', 'message', 'field'}


# --------------------------------------------------------------------------- FR-04
def test_API03_tao_phien_moi(api):
    """API-03 | FR-04 | POST /api/sessions
    Expected: 201; session_id là UUID; lịch sử và danh sách ngành của phiên mới đều rỗng."""
    r = api.post('/api/sessions')
    assert r.status_code == 201
    sid = r.json()['session_id']
    uuid.UUID(sid)
    assert api.get(f'/api/sessions/{sid}/messages').json()['messages'] == []
    assert api.get(f'/api/sessions/{sid}/favorites').json()['items'] == []


@pytest.mark.parametrize('method, path, body', [
    ('GET', '/api/sessions/{x}/messages', None),
    ('DELETE', '/api/sessions/{x}/messages', None),
    ('GET', '/api/sessions/{x}/favorites', None),
    ('POST', '/api/sessions/{x}/favorites', {'major_code': '7140209'}),
    ('POST', '/api/chat', {'session_id': '{x}', 'question': 'Xin chào'}),
])
def test_API04_phien_khong_ton_tai(api, method, path, body):
    """API-04 | FR-04 | session_id ngẫu nhiên không tồn tại.
    Expected: 404 SESSION_NOT_FOUND cho mọi endpoint theo phiên."""
    x = str(uuid.uuid4())
    if body and 'session_id' in body:
        body = {**body, 'session_id': x}
    r = api.request(method, path.format(x=x), json=body)
    assert r.status_code == 404
    assert err(r) == 'SESSION_NOT_FOUND'


def test_API05_lich_su_hoi_thoai_va_xoa(api, sid, llm_mode):
    """API-05 | FR-04 | Hỏi 2 câu rồi DELETE /messages.
    Expected: 4 tin nhắn theo thứ tự user/assistant/user/assistant; DELETE 204; lịch sử rỗng; phiên vẫn dùng tiếp được."""
    ensure_active_document(api, sid, 'SRC-AUTO-05')
    for q in ('Sư phạm Toán học mã gì?', 'Giáo dục Tiểu học mã gì?'):
        assert api.post('/api/chat', json={'session_id': sid, 'question': q, 'history_limit': 5}).status_code == 200
    msgs = api.get(f'/api/sessions/{sid}/messages').json()['messages']
    assert [m['role'] for m in msgs] == ['user', 'assistant', 'user', 'assistant']
    assert msgs[0]['content'] == 'Sư phạm Toán học mã gì?'
    assert api.delete(f'/api/sessions/{sid}/messages').status_code == 204
    assert api.get(f'/api/sessions/{sid}/messages').json()['messages'] == []
    assert api.post('/api/chat', json={'session_id': sid, 'question': 'Tiếp tục?'}).status_code == 200


# --------------------------------------------------------------------------- FR-01
@needs_empty_db
def test_API06_chat_khi_chua_co_tai_lieu(api, sid):
    """API-06 | FR-01, FR-05 | DB chưa có tài liệu Đang dùng.
    Expected: 503 NO_ACTIVE_DOCUMENT; không lưu tin nhắn nào."""
    r = api.post('/api/chat', json={'session_id': sid, 'question': 'Học phí bao nhiêu?'})
    assert r.status_code == 503
    assert err(r) == 'NO_ACTIVE_DOCUMENT'
    assert api.get(f'/api/sessions/{sid}/messages').json()['messages'] == []


def test_API07_chat_co_dan_nguon(api, sid, llm_mode):
    """API-07 | FR-01 | Câu hỏi có trong tài liệu: 'Ngành Sư phạm Toán học có bao nhiêu chỉ tiêu?'
    Expected: 200; citations không rỗng; mọi citation có source_id + document_version_id = bản Đang dùng + section.
    Ghi chú: in-process là MOCK – chỉ chứng minh cơ chế trích dẫn, không đánh giá độ đúng của AI."""
    vid = ensure_active_document(api, sid, 'SRC-AUTO-07')
    r = api.post('/api/chat', json={'session_id': sid, 'question': 'Ngành Sư phạm Toán học có bao nhiêu chỉ tiêu?', 'history_limit': 0})
    assert r.status_code == 200
    body = r.json()
    assert body['mode'] == llm_mode
    assert body['citations']
    for c in body['citations']:
        assert c['source_id'] and c['section'].startswith('Đoạn')
        assert c['document_version_id'] == body['document_version_id']
    if vid:
        assert body['document_version_id'] == vid and body['citations'][0]['source_id'] == 'SRC-AUTO-07'


def test_API08_cau_hoi_ngoai_tai_lieu_khong_dan_nguon(api, sid, llm_mode):
    """API-08 | FR-01 | Câu hỏi không liên quan: 'Zyzzyx quux foobar?'
    Expected: 200; câu trả lời fallback 'Chưa tìm thấy thông tin có căn cứ…'; citations = [] (không gán nguồn giả)."""
    ensure_active_document(api, sid, 'SRC-AUTO-08')
    r = api.post('/api/chat', json={'session_id': sid, 'question': 'Zyzzyx quux foobar?', 'history_limit': 0})
    assert r.status_code == 200
    assert r.json()['citations'] == []
    assert 'Chưa tìm thấy' in r.json()['answer']


@pytest.mark.parametrize('question, history_limit, status', [
    ('   ', 5, 422),          # 0 ký tự sau trim
    ('a', 5, None),           # 1 ký tự – hợp lệ
    ('a' * 500, 5, None),     # 500 – hợp lệ (biên)
    ('a' * 501, 5, 422),      # 501 – vượt biên
    ('ok', -1, 422),
    ('ok', 0, None),
    ('ok', 10, None),
    ('ok', 11, 422),
    ('ok', True, 422),        # bool không phải số nguyên
])
def test_API09_bva_cau_hoi_va_history_limit(api, sid, question, history_limit, status):
    """API-09 | FR-01 | BVA độ dài câu hỏi 1–500 (sau trim) và history_limit 0–10.
    Expected: giá trị ngoài miền → 422 (INVALID_QUESTION/INVALID_HISTORY_LIMIT/INVALID_TYPE);
    giá trị trong miền → không bị chặn ở bước kiểm tra đầu vào (khác 422)."""
    r = api.post('/api/chat', json={'session_id': sid, 'question': question, 'history_limit': history_limit})
    if status == 422:
        assert r.status_code == 422
        assert err(r) in {'INVALID_QUESTION', 'INVALID_HISTORY_LIMIT', 'INVALID_TYPE'}
    else:
        assert r.status_code != 422  # 200 nếu có tài liệu, 503 NO_ACTIVE_DOCUMENT nếu chưa


# --------------------------------------------------------------------------- FR-03
def test_API10_them_xoa_nganh_quan_tam(api, sid):
    """API-10 | FR-03 | Lưu 7140201–7140205, lưu 7140206, xóa 7140201 hai lần, lưu lại 7140206.
    Expected: 5 lần 200; ngành thứ 6 → 409 FAVORITES_FULL; xóa → 204; xóa lại → 404 FAVORITE_NOT_FOUND;
    lưu 7140206 → 200; danh sách cuối = 7140202–7140206."""
    path = f'/api/sessions/{sid}/favorites'
    for i, code in enumerate(FAVS[:5], 1):
        r = api.post(path, json={'major_code': code})
        assert (r.status_code, r.json()['count']) == (200, i)
    assert err(api.post(path, json={'major_code': FAVS[5]})) == 'FAVORITES_FULL'
    assert api.delete(f'{path}/7140201').status_code == 204
    r = api.delete(f'{path}/7140201')
    assert (r.status_code, err(r)) == (404, 'FAVORITE_NOT_FOUND')
    assert api.post(path, json={'major_code': FAVS[5]}).status_code == 200
    assert [x['major_code'] for x in api.get(path).json()['items']] == FAVS[1:]


def test_API11_nganh_quan_tam_tach_biet_theo_phien(api):
    """API-11 | FR-03, FR-04 | Phiên A lưu 7140209; phiên B lưu 7140209.
    Expected: B không thấy ngành của A; B lưu cùng mã vẫn 200 (không bị coi là trùng)."""
    a = api.post('/api/sessions').json()['session_id']
    b = api.post('/api/sessions').json()['session_id']
    assert api.post(f'/api/sessions/{a}/favorites', json={'major_code': '7140209'}).status_code == 200
    assert api.get(f'/api/sessions/{b}/favorites').json()['items'] == []
    assert api.post(f'/api/sessions/{b}/favorites', json={'major_code': '7140209'}).status_code == 200


@pytest.mark.xfail(reason='BUG-01 (issue #28): lưu đồng thời vượt giới hạn 5 ngành (check-then-act trong add_favorite). '
                          'Giữ ca để kiểm thử hồi quy khi lỗi được sửa.', strict=False)
def test_API12_gioi_han_5_nganh_khi_luu_dong_thoi(api, sid):
    """API-12 | FR-03 | 12 yêu cầu lưu 12 mã khác nhau gửi đồng thời (12 luồng), lặp 10 phiên.
    Expected: mỗi phiên có tối đa 5 ngành; đúng 5 yêu cầu 200, còn lại 409 FAVORITES_FULL."""
    codes = ['7140201', '7140202', '7140203', '7140204', '7140205', '7140206',
             '7140208', '7140209', '7140210', '7140211', '7140212', '7140213']
    worst = 0
    for _ in range(10):
        s = api.post('/api/sessions').json()['session_id']
        with ThreadPoolExecutor(max_workers=12) as pool:
            list(pool.map(lambda c: api.post(f'/api/sessions/{s}/favorites', json={'major_code': c}), codes))
        worst = max(worst, len(api.get(f'/api/sessions/{s}/favorites').json()['items']))
    assert worst <= 5, f'Có phiên lưu được {worst} ngành (> 5)'


# --------------------------------------------------------------------------- FR-05 / bảo mật quản trị
@needs_admin_write
def test_API13_vong_doi_tai_lieu_thay_the_phien_ban(api, sid):
    """API-13 | FR-05 | Upload A → verify → activate; upload B → activate trước verify; verify B → activate B.
    Expected: B activate khi Nháp → 409 INVALID_STATE; sau khi B Đang dùng: chat dùng B; activate lại A → 409 (A Đã thay thế)."""
    a = upload_verify_activate(api, DOC, 'SRC-AUTO-13A')
    r = api.post('/api/admin/documents', headers=ADMIN,
                 files={'file': ('b.txt', 'Phiên bản B: Sư phạm Tin học mã 7140210.'.encode(), 'text/plain')}, data={'source_id': 'SRC-AUTO-13B'})
    b = r.json()['version_id']
    r = api.post(f'/api/admin/documents/{b}/activate', headers=ADMIN)
    assert (r.status_code, err(r)) == (409, 'INVALID_STATE')
    assert api.post(f'/api/admin/documents/{b}/verify', headers=ADMIN, json={'confirmed': True}).status_code == 200
    assert api.post(f'/api/admin/documents/{b}/activate', headers=ADMIN).status_code == 200
    chat = api.post('/api/chat', json={'session_id': sid, 'question': 'Sư phạm Tin học?', 'history_limit': 0}).json()
    assert chat['document_version_id'] == b
    r = api.post(f'/api/admin/documents/{a}/activate', headers=ADMIN)
    assert (r.status_code, err(r)) == (409, 'INVALID_STATE')


@pytest.mark.parametrize('headers', [{}, {'X-Admin-Token': 'sai-token'}], ids=['thieu-token', 'sai-token'])
def test_API14_api_quan_tri_tu_choi_token_sai(api, headers):
    """API-14 | NFR-SEC (FR-05) | Gọi upload/verify/activate không có hoặc sai X-Admin-Token.
    Expected: cả 3 endpoint → 401 UNAUTHORIZED (lỗi xác thực được kiểm tra trước mọi xử lý khác)."""
    r = api.post('/api/admin/documents', headers=headers,
                 files={'file': ('x.txt', b'hello', 'text/plain')}, data={'source_id': 'SRC-AUTO-14'})
    assert (r.status_code, err(r)) == (401, 'UNAUTHORIZED')
    for action, body in (('verify', {'confirmed': True}), ('activate', None)):
        r = api.post(f'/api/admin/documents/DV-ANY/{action}', headers=headers, json=body)
        assert (r.status_code, err(r)) == (401, 'UNAUTHORIZED')
