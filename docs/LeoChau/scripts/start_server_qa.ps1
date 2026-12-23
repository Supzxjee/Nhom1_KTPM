# Khởi động server kiểm thử sạch (Windows PowerShell), chạy từ thư mục gốc repo.
# Server 1 (TC-FR03-*, TC-FR05-01..11): DB rỗng, AUTO_SEED=0
$env:DB_PATH="qa_run.db"; $env:LLM_MODE="mock"; $env:ADMIN_TOKEN="qa-admin-token"; $env:AUTO_SEED="0"
$env:TEAM_USERNAME=""; $env:TEAM_PASSWORD=""
Remove-Item qa_run.db -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8765
# Server 2 (TC-FR05-12): mở terminal khác, DB rỗng khác, KHÔNG đặt AUTO_SEED:
#   $env:DB_PATH="qa_seed.db"; $env:LLM_MODE="mock"; Remove-Item Env:AUTO_SEED; .\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8766
