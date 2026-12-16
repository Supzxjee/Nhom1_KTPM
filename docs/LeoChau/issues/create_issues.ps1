# Tạo 2 issue trên GitHub (cần GitHub CLI đã đăng nhập: gh auth login). Chạy từ thư mục gốc repo SAU khi đã push nhánh LeoChau
# (để ảnh minh chứng trong issue hiển thị được).
gh issue create --repo Supzxjee/Nhom1_KTPM --label bug --label needs-triage `
  --title "[BUG] BUG-01 Lưu ngành đồng thời vượt giới hạn 5 ngành (FR-03)" --body-file docs/LeoChau/issues/BUG-01.md
gh issue create --repo Supzxjee/Nhom1_KTPM --label bug --label needs-triage `
  --title "[BUG] BUG-02 Auto-seed kích hoạt tài liệu bỏ qua Nháp → Đã kiểm tra (FR-05)" --body-file docs/LeoChau/issues/BUG-02.md
