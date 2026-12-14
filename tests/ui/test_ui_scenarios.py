"""Kịch bản kiểm thử tự động UI (UI-01 … UI-05) bằng Playwright + Page Object (pages/home_page.py).

Server UI chạy LLM_MODE=mock: câu trả lời hiển thị là MOCK, chỉ kiểm tra luồng giao diện và
cách hiển thị trích dẫn – không phải bằng chứng chất lượng AI thật.
"""
import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui


def test_UI01_tra_cuu_ma_nganh_hop_le(home):
    """UI-01 | FR-02 | Nhập 7140209 → Tra cứu.
    Expected: thẻ kết quả hiện tiêu đề 'Sư phạm Toán học' và dòng 'Mã ngành: 7140209 · SPS · 2026'."""
    home.lookup('7140209')
    expect(home.result_title()).to_have_text('Sư phạm Toán học')
    expect(home.lookup_result).to_contain_text('Mã ngành: 7140209 · SPS · 2026')


@pytest.mark.parametrize('code, message', [
    ('71402', 'Mã ngành phải gồm đúng 7 chữ số.'),   # chặn ở client
    ('9999999', 'Không tìm thấy mã ngành'),          # lỗi 404 từ API
], ids=['sai-dinh-dang', 'khong-ton-tai'])
def test_UI02_tra_cuu_ma_nganh_khong_hop_le(home, code, message):
    """UI-02 | FR-02 | Nhập mã sai định dạng / không tồn tại.
    Expected: hiện thông báo lỗi tương ứng, không hiện thẻ kết quả hay nút Lưu."""
    home.lookup(code)
    expect(home.error_notice()).to_contain_text(message)
    expect(home.result_title()).to_have_count(0)


def test_UI03_luu_nganh_quan_tam_tu_ket_qua_tra_cuu(home):
    """UI-03 | FR-03 | Tra cứu 7140209 → 'Lưu vào danh sách quan tâm'; tra cứu 7140202 → Lưu.
    Expected: tab chuyển 'Đã lưu (1/5)' rồi 'Đã lưu (2/5)'; danh sách có 2 thẻ đúng tên ngành."""
    home.lookup('7140209').save_viewed_major()
    expect(home.saved_tab).to_have_text('Đã lưu (1/5)')
    home.lookup('7140202').save_viewed_major()
    expect(home.saved_tab).to_have_text('Đã lưu (2/5)')
    expect(home.saved_items()).to_have_count(2)
    expect(home.saved_panel).to_contain_text('Sư phạm Toán học')
    expect(home.saved_panel).to_contain_text('Giáo dục Tiểu học')


def test_UI04_hoi_dap_hien_thi_nguon(home):
    """UI-04 | FR-01 | Gửi 'Ngành Sư phạm Toán học có bao nhiêu chỉ tiêu?'.
    Expected: xuất hiện tin nhắn người dùng + trả lời; mục 'Nguồn tham khảo' có chip 'Đoạn … · SRC-UI-TEST'.
    (MOCK – không đánh giá độ đúng AI.)"""
    reply = home.ask('Ngành Sư phạm Toán học có bao nhiêu chỉ tiêu?')
    expect(home.user_msgs.last).to_contain_text('Sư phạm Toán học có bao nhiêu chỉ tiêu')
    expect(reply).to_contain_text('Nguồn tham khảo')
    expect(home.citations_of(reply).first).to_have_text(re.compile(r'Đoạn \d+ · SRC-UI-TEST'))


def test_UI05_xoa_lich_su_giu_phien(home):
    """UI-05 | FR-04 | Hỏi 1 câu → bấm Xóa chat → xác nhận.
    Expected: không còn tin nhắn trong khung chat; phiên vẫn còn trong danh sách bên trái và hỏi tiếp được."""
    home.ask('Giáo dục Tiểu học xét tổ hợp nào?')
    home.clear_history()
    expect(home.user_msgs).to_have_count(0)
    expect(home.assistant_msgs).to_have_count(0)
    expect(home.page.locator('#sessionList')).to_contain_text('Giáo dục Tiểu học')
    home.ask('Hỏi tiếp sau khi xóa?')
    expect(home.user_msgs).to_have_count(1)
