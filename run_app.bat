@echo off
setlocal
cd /d "%~dp0"
title Air Quality Monitor

echo ========================================
echo   QUAN TRAC CHAT LUONG KHONG KHI
echo ========================================
echo.
echo Dang khoi dong ung dung...
echo (Nhan Ctrl+C de dung)
echo.

if not exist "venv\Scripts\python.exe" (
    echo [LOI] Khong tim thay moi truong venv tai: %~dp0venv
    echo Vui long kiem tra lai duong dan.
    pause
    exit /b
)

"venv\Scripts\python.exe" "main.py"

if errorlevel 1 (
    echo.
    echo [LOI] Ung dung gap su co. Kiem tra lai cai dat.
    pause
)
