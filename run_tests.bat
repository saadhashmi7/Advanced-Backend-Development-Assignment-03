@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py run_tests.py) else (python run_tests.py)
pause
