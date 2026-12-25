@echo off
chcp 65001 >nul
cd /d %~dp0
python -X utf8 src\build_report.py
python -X utf8 src\ai_interpret.py
pause
