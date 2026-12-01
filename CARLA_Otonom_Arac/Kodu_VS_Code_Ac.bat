@echo off
setlocal
set "VSCODE=%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"
if not exist "%VSCODE%" (
    echo VS Code bulunamadi: %VSCODE%
    pause
    exit /b 1
)
start "" "%VSCODE%" "%~dp0"
