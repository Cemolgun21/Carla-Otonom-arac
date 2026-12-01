@echo off
setlocal
set "CARLA_HOME=C:\CARLA_0.9.16"
set "PYTHON=%CARLA_HOME%\venv\Scripts\python.exe"

if not exist "%CARLA_HOME%\CarlaUE4.exe" (
    echo CARLA bulunamadi: %CARLA_HOME%
    pause
    exit /b 1
)
if not exist "%PYTHON%" (
    echo CARLA Python ortami bulunamadi: %PYTHON%
    pause
    exit /b 1
)

"%PYTHON%" -c "import socket,sys; s=socket.socket(); s.settimeout(1); sys.exit(s.connect_ex(('127.0.0.1',2000)))" >nul 2>&1
if errorlevel 1 (
    echo CARLA baslatiliyor. Haritanin yuklenmesi biraz surebilir...
    start "CARLA" "%CARLA_HOME%\CarlaUE4.exe" -windowed -ResX=1280 -ResY=720 -quality-level=Low
)

echo CARLA baglantisi bekleniyor...
for /l %%i in (1,1,120) do (
    "%PYTHON%" -c "import socket,sys; s=socket.socket(); s.settimeout(1); sys.exit(s.connect_ex(('127.0.0.1',2000)))" >nul 2>&1
    if not errorlevel 1 goto :simulator_ready
    timeout /t 1 /nobreak >nul
)

echo CARLA 120 saniye icinde hazir olmadi. Haritanin yuklenmesini kontrol et.
pause
exit /b 1

:simulator_ready
echo Otonom surus baslatiliyor. Durdurmak icin Ctrl+C kullan.
"%PYTHON%" "%~dp0otonom_surucu.py"
pause
