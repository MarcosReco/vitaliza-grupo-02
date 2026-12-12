@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo API do modelo em http://127.0.0.1:8000/docs (para fechar, feche esta janela)
start "" http://127.0.0.1:8000/docs
.venv\Scripts\python -m uvicorn src.api_modelo:app --port 8000
pause
