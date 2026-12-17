@echo off
rem Vitaliza - Grupo 2: prepara tudo e abre o app de retencao.
rem Dois cliques. Na primeira vez leva alguns minutos; depois abre direto.
rem Precisa: Python 3.12 ou mais novo e os arquivos do case em dados\brutos\.
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set "LOG=%~dp0rodar_app_log.txt"
echo Log - %date% %time% > "%LOG%"
set "VPY=.venv\Scripts\python.exe"
set "PROC=dados\processados"

echo.
echo === Vitaliza - app de retencao (Grupo 2) ===
echo.

rem ---------- 1. Python ----------
if exist "%VPY%" goto ambiente_ok
echo [1/5] Procurando o Python...
set "PY="
py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY python --version >nul 2>&1 && set "PY=python"
if not defined PY goto sem_python
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>&1
if errorlevel 1 goto python_velho
%PY% --version

rem ---------- 2. Ambiente ----------
echo [2/5] Criando o ambiente e instalando as bibliotecas (5 a 10 minutos, so na primeira vez)...
%PY% -m venv .venv >> "%LOG%" 2>&1
if not exist "%VPY%" goto erro
"%VPY%" -m pip install --upgrade pip >> "%LOG%" 2>&1
"%VPY%" -m pip install -r requirements.txt >> "%LOG%" 2>&1
if errorlevel 1 goto erro
:ambiente_ok
echo [2/5] Ambiente pronto.

rem ---------- 3. Dados do case ----------
if exist "%PROC%\base_app_30set.csv" goto dados_ok
if not exist "dados\brutos\usuarios.csv" goto sem_dados
if not exist "%PROC%" mkdir "%PROC%"
echo [3/5] Preparando os dados (uns minutos, so na primeira vez)...
if not exist "%PROC%\eventos_assinatura.csv" (
    echo       limpeza das tabelas...
    "%VPY%" src\normaliza_datas.py >> "%LOG%" 2>&1 || goto erro
)
set "NBTMP=%TEMP%\vitaliza_notebooks"
if not exist "%PROC%\segmentos_31jul.csv" (
    echo       segmentacao de 31/07 ^(notebook 03^)...
    "%VPY%" -m jupyter nbconvert --to notebook --execute notebooks\03_segmentacao.ipynb --output-dir "%NBTMP%" >> "%LOG%" 2>&1 || goto erro
)
if not exist "%PROC%\segmentos_30set.csv" (
    echo       segmentos de 30/09 ^(notebook 05^)...
    "%VPY%" -m jupyter nbconvert --to notebook --execute notebooks\05_revisao_pos_devolutiva.ipynb --output-dir "%NBTMP%" >> "%LOG%" 2>&1 || goto erro
)
echo       base do app...
"%VPY%" src\prepara_base_app.py >> "%LOG%" 2>&1 || goto erro
if not exist "%PROC%\base_app_30set.csv" goto erro
:dados_ok
echo [3/5] Dados prontos.

rem ---------- 4. Chave da OpenRouter (opcional) ----------
if exist ".env" (
    echo [4/5] Arquivo .env encontrado: o Jev e a geracao ao vivo vao usar a sua chave.
) else (
    echo [4/5] Sem .env: o app funciona, a mensagem sai pela regra por chave e a geracao ao vivo fica desligada.
    echo       Para ligar, crie um arquivo .env nesta pasta com a linha OPENROUTER_API_KEY=sua-chave
)

if "%SO_PREPARAR%"=="1" (
    echo Tudo pronto. ^(SO_PREPARAR=1: o app nao foi aberto.^)
    exit /b 0
)

rem ---------- 5. App ----------
echo [5/5] Abrindo o app no navegador. Para fechar o app, feche esta janela.
echo.
"%VPY%" -m marimo run src\app_retencao.py
pause
exit /b 0

:sem_python
echo.
echo Nao achei o Python neste computador.
echo 1. Baixe em https://www.python.org/downloads/ (versao 3.12 ou mais nova).
echo 2. Na instalacao, marque "Add python.exe to PATH".
echo 3. Rode este arquivo de novo.
start "" "https://www.python.org/downloads/"
pause
exit /b 1

:python_velho
echo.
echo O Python deste computador e anterior ao 3.12:
%PY% --version
echo Instale uma versao nova em https://www.python.org/downloads/ e rode este arquivo de novo.
pause
exit /b 1

:sem_dados
echo.
echo Faltam os arquivos do case.
echo Copie os CSVs do data room da Vitaliza para a pasta:
echo   %~dp0dados\brutos\
echo (usuarios.csv, assinaturas.csv, eventos_assinatura.csv, uso_mensal.csv, onboarding.csv, tickets_suporte.csv ...)
echo e rode este arquivo de novo.
if not exist "dados\brutos" mkdir "dados\brutos"
start "" "%~dp0dados\brutos"
pause
exit /b 1

:erro
echo.
echo Algo deu errado. O detalhe esta em rodar_app_log.txt, nesta pasta.
echo Mande esse arquivo para o Rogerio.
pause
exit /b 1
