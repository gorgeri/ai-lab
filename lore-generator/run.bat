@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m lore run %*
echo.
pause
