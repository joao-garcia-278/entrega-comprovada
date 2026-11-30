@echo off
chcp 65001 >nul
title Resetar demonstracao
cd /d "%~dp0"
echo Feche antes a janela do servidor (rodar.bat), se estiver aberta.
pause
if exist "dados" rmdir /s /q "dados"
if exist "dados" (
  echo Nao consegui apagar a pasta dados: o servidor ainda esta aberto. Feche a janela dele e tente de novo.
  pause
  goto :eof
)
echo Dados apagados. Iniciando do zero...
call rodar.bat
