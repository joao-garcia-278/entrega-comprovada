@echo off
chcp 65001 >nul
title Entrega Comprovada
cd /d "%~dp0"

set "PY=python"
where py >nul 2>nul && set "PY=py -3"

if not exist ".venv\Scripts\python.exe" (
  echo Criando ambiente Python na primeira execucao...
  %PY% -m venv .venv || goto :erro
)

echo Instalando dependencias...
".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt || goto :erro

if not exist "dados\entrega_comprovada.db" (
  ".venv\Scripts\python.exe" -m scripts.seed || goto :erro
)

echo.
echo Servidor em http://localhost:8000  (feche esta janela para parar)
echo.
start "" cmd /c "timeout /t 3 >nul & start http://localhost:8000"
".venv\Scripts\python.exe" -m uvicorn app.main:app --port 8000
goto :eof

:erro
echo.
echo Algo deu errado. Confira se o Python 3.10 ou mais novo esta instalado:
echo https://www.python.org/downloads/  (marque "Add python.exe to PATH")
pause
