"""Page Object cho trang chủ HCMUE Hub (app/index.html).

Locator ổn định: ưu tiên id cố định trong HTML (#majorCode, #lookupBtn, #question …) và
role/tên nút người dùng nhìn thấy; tránh XPath theo vị trí hay class sinh tự động.
"""
import re

from playwright.sync_api import Page, expect


class HomePage:
    def __init__(self, page: Page, base_url: str):
        self.page, self.base_url = page, base_url
        # Thanh trên / hội thoại
        self.new_chat = page.locator('#newBtn')
        self.status_text = page.locator('#statusText')
        self.question = page.locator('#question')
        self.send = page.locator('#sendBtn')
        self.messages = page.locator('#messages')
        self.assistant_msgs = page.locator('#messages article.message.assistant')
        self.user_msgs = page.locator('#messages article.message.user')
        self.clear_chat = page.locator('#clearBtn')
        # Ngăn kéo tra cứu / đã lưu
        self.open_lookup = page.locator('#majorBtn')
        self.open_saved = page.locator('#favoritesBtn')
        self.major_code = page.locator('#majorCode')
        self.lookup_btn = page.locator('#lookupBtn')
        self.lookup_result = page.locator('#lookupResult')
        self.drawer = page.locator('#drawer')
        self.lookup_tab = page.locator('#tabLookup')
        self.saved_tab = page.locator('#tabSaved')
        self.saved_panel = page.locator('#savedPanel')

    # ---------- hành động ----------
    def open(self):
        self.page.goto(self.base_url + '/')
        expect(self.status_text).not_to_have_text(re.compile('Đang|^$'), timeout=10_000)
        return self

    def lookup(self, code: str):
        # Ngăn kéo đang mở (vd. sau khi Lưu) che nút trên thanh → chuyển tab thay vì bấm #majorBtn
        if 'show' in (self.drawer.get_attribute('class') or '').split():
            self.lookup_tab.click()
        else:
            self.open_lookup.click()
        self.major_code.fill(code)
        self.lookup_btn.click()
        return self

    def save_viewed_major(self):
        self.lookup_result.get_by_role('button', name=re.compile('Lưu vào danh sách quan tâm')).click()
        return self

    def ask(self, text: str):
        before = self.assistant_msgs.count()
        self.question.fill(text)
        self.send.click()
        # chờ tin nhắn trả lời thật (không phải bong bóng "đang tải")
        expect(self.assistant_msgs).to_have_count(before + 1, timeout=20_000)
        expect(self.assistant_msgs.last.locator('.bubble')).not_to_be_empty(timeout=20_000)
        return self.assistant_msgs.last

    def clear_history(self):
        self.page.once('dialog', lambda d: d.accept())
        self.clear_chat.click()
        return self

    # ---------- truy vấn ----------
    def result_title(self):
        return self.lookup_result.locator('.resultCard h3')

    def error_notice(self):
        return self.lookup_result.locator('.errorNotice')

    def saved_items(self):
        return self.saved_panel.locator('.favoriteCard')

    def citations_of(self, message):
        return message.locator('.sourceChip')
