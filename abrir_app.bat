@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Abrindo o app de retencao da Vitaliza no navegador...
echo (para fechar, feche esta janela)
.venv\Scripts\python -m marimo run src\app_retencao.py
pause
