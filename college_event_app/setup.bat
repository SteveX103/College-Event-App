@echo off
echo ============================================================
echo  College Event App - Setup Script
echo  Techno India Group
echo ============================================================
echo.

:: Check if Python 3.12 or 3.13 is available
py -3.13 --version >nul 2>&1
if %ERRORLEVEL% == 0 (
    set PYTHON_CMD=py -3.13
    echo [OK] Found Python 3.13
    goto :setup
)

py -3.12 --version >nul 2>&1
if %ERRORLEVEL% == 0 (
    set PYTHON_CMD=py -3.12
    echo [OK] Found Python 3.12
    goto :setup
)

py -3.11 --version >nul 2>&1
if %ERRORLEVEL% == 0 (
    set PYTHON_CMD=py -3.11
    echo [OK] Found Python 3.11
    goto :setup
)

echo [ERROR] Kivy requires Python 3.11, 3.12, or 3.13.
echo         Python 3.14 is NOT yet supported by Kivy.
echo.
echo  Please install Python 3.12 from: https://www.python.org/downloads/
echo  (Use the Windows installer, check "Add to PATH")
echo.
pause
exit /b 1

:setup
echo.
echo [1/3] Creating virtual environment...
%PYTHON_CMD% -m venv venv
if %ERRORLEVEL% neq 0 ( echo Failed to create venv. & pause & exit /b 1 )

echo [2/3] Installing Kivy + KivyMD + Pillow...
call venv\Scripts\activate.bat
pip install kivy[base] kivymd Pillow --quiet
if %ERRORLEVEL% neq 0 ( echo Failed to install dependencies. & pause & exit /b 1 )

echo [3/3] Done!
echo.
echo ============================================================
echo  Setup complete! Run the app with:
echo    run_app.bat
echo ============================================================
pause
