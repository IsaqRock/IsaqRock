@echo off
cd /d "%~dp0"
py gerar_stack.py || python gerar_stack.py
py gerar.py || python gerar.py
echo.
echo Pronto! Os arquivos para o GitHub estao na pasta upload-github.
pause
