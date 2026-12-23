@echo off
cd /d "%~dp0"
where pythonw >nul 2>nul && (start "" pythonw app.py & exit /b)
where pyw >nul 2>nul && (start "" pyw app.py & exit /b)
echo Python is not installed, or "Add python.exe to PATH" was not checked.
echo Install it from https://www.python.org/downloads/ then open this file again.
pause
