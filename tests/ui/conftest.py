"""Hạ tầng test UI: tự khởi động server uvicorn (LLM_MODE=mock, DB tạm, AUTO_SEED=0) và trình duyệt Playwright.

Biến môi trường:
- UI_BASE_URL : chạy với server có sẵn thay vì tự khởi động (vd. http://127.0.0.1:8000);
                server đó phải đã có tài liệu Đang dùng. API_USERNAME/API_PASSWORD nếu có đăng nhập nhóm.
- PW_EXECUTABLE: đường dẫn Chrome/Chromium nếu không dùng bản `playwright install chromium`.
- PW_HEADED=1 : mở trình duyệt có giao diện để quan sát.
Ảnh chụp cuối mỗi test lưu ở reports/ui/<tên test>.png.
"""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

pw = pytest.importorskip('playwright.sync_api', reason='Chưa cài Playwright: pip install -r requirements-dev.txt')

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / 'reports' / 'ui'
ADMIN = {'X-Admin-Token': 'ui-admin-token'}
DOC = ('Ngành Sư phạm Toán học mã 7140209 tuyển 140 chỉ tiêu năm 2026.\n\n'
       'Ngành Giáo dục Tiểu học mã 7140202, xét tuyển tổ hợp D01.')


def _free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


@pytest.fixture(scope='session')
def ui_server(tmp_path_factory):
    if os.getenv('UI_BASE_URL'):
        yield os.getenv('UI_BASE_URL').rstrip('/')
        return
    port = _free_port()
    env = {**os.environ, 'DB_PATH': str(tmp_path_factory.mktemp('ui') / 'ui.db'), 'LLM_MODE': 'mock',
           'ADMIN_TOKEN': ADMIN['X-Admin-Token'], 'AUTO_SEED': '0', 'TEAM_USERNAME': '', 'TEAM_PASSWORD': ''}
    proc = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', str(port)],
                            cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    url = f'http://127.0.0.1:{port}'
    for _ in range(100):
        try:
            if httpx.get(url + '/health', timeout=1).status_code == 200:
                break
        except httpx.HTTPError:
            time.sleep(0.2)
    else:
        proc.kill()
        pytest.fail('Server UI không khởi động được')
    # Nạp tài liệu nguồn qua đúng luồng FR-05: Nháp -> Đã kiểm tra -> Đang dùng
    vid = httpx.post(url + '/api/admin/documents', headers=ADMIN, data={'source_id': 'SRC-UI-TEST'},
                     files={'file': ('ui.txt', DOC.encode('utf-8'), 'text/plain')}).json()['version_id']
    httpx.post(f'{url}/api/admin/documents/{vid}/verify', headers=ADMIN, json={'confirmed': True}).raise_for_status()
    httpx.post(f'{url}/api/admin/documents/{vid}/activate', headers=ADMIN).raise_for_status()
    yield url
    proc.terminate()
    proc.wait(10)


@pytest.fixture(scope='session')
def browser():
    with pw.sync_playwright() as p:
        b = p.chromium.launch(headless=os.getenv('PW_HEADED') != '1',
                              executable_path=os.getenv('PW_EXECUTABLE') or None)
        yield b
        b.close()


@pytest.fixture
def home(browser, ui_server, request):
    from pages.home_page import HomePage
    creds = None
    if os.getenv('API_USERNAME'):  # đăng nhập nhóm (HTTP Basic) khi chạy với UI_BASE_URL có bật bảo vệ
        creds = {'username': os.getenv('API_USERNAME'), 'password': os.getenv('API_PASSWORD', '')}
    ctx = browser.new_context(viewport={'width': 1366, 'height': 800}, locale='vi-VN', http_credentials=creds)
    page = ctx.new_page()
    yield HomePage(page, ui_server).open()
    SHOTS.mkdir(parents=True, exist_ok=True)
    name = request.node.name.replace('[', '__').replace(']', '')
    page.screenshot(path=str(SHOTS / f'{name}.png'))
    ctx.close()
