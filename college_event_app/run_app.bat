@echo off
echo Starting College Event App...
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo [!] Virtual environment not found.
    echo     Please run setup.bat first.
    pause
    exit /b 1
)
python main.py
pause
