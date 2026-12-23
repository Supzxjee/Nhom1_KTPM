"""Kiểm thử xác nhận cho #28 (lưu ngành đồng thời) và #38 (câu fallback vẫn gắn nguồn)."""
from concurrent.futures import ThreadPoolExecutor

import pytest

import app.main as main
from app.llm import FALLBACK

CODES = ['7140201', '7140202', '7140203', '7140204', '7140205', '7140206',
         '7140208', '7140209', '7140210', '7140211', '7140212', '7140213']


def test_28_luu_dong_thoi_khong_vuot_5_nganh(client):
    """FR-03.01/03.02: 12 yêu cầu song song, đúng 5 yêu cầu 200, còn lại 409 FAVORITES_FULL."""
    for _ in range(20):
        sid = client.post('/api/sessions').json()['session_id']
        with ThreadPoolExecutor(max_workers=12) as pool:
            rs = list(pool.map(lambda c: client.post(f'/api/sessions/{sid}/favorites', json={'major_code': c}), CODES))
        items = client.get(f'/api/sessions/{sid}/favorites').json()['items']
        assert len(items) == 5
        assert sorted(r.status_code for r in rs) == [200] * 5 + [409] * 7
        assert {r.json()['error']['code'] for r in rs if r.status_code == 409} == {'FAVORITES_FULL'}


@pytest.mark.parametrize('text', [
    FALLBACK,
    FALLBACK.replace('Chưa ', 'Chưa\n', 1),
    '  ' + FALLBACK + '\n',
    FALLBACK.replace(' ', '  '),
], ids=['nguyen-van', 'xuong-dong', 'khoang-trang-dau-cuoi', 'khoang-trang-kep'])
def test_38_cau_fallback_khong_gan_nguon(client, session_id, activated_document, monkeypatch, text):
    """FR-01.03/01.05: không có căn cứ thì citations rỗng, dù mô hình đổi khoảng trắng."""
    monkeypatch.setattr(main, 'answer', lambda *a, **k: text)
    r = client.post('/api/chat', json={'session_id': session_id, 'question': 'Sư phạm Toán học', 'history_limit': 0})
    assert r.status_code == 200
    assert r.json()['citations'] == []
    assert client.get(f'/api/sessions/{session_id}/messages').json()['messages'][1]['citations'] == []


def test_38_cau_tra_loi_co_can_cu_van_giu_nguon(client, session_id, activated_document, monkeypatch):
    """Đối chứng: câu trả lời bình thường vẫn giữ nguồn."""
    monkeypatch.setattr(main, 'answer', lambda *a, **k: 'Mã ngành là 7140209.')
    r = client.post('/api/chat', json={'session_id': session_id, 'question': 'Sư phạm Toán học', 'history_limit': 0})
    assert r.status_code == 200 and r.json()['citations']
