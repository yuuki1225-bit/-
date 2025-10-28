@echo off
setlocal

REM Python installer URL (official)
set PYTHON_URL=https://www.python.org/ftp/python/3.11.6/python-3.11.6-amd64.exe
set PYTHON_EXE=python-installer.exe

REM Check if Python is already installed
where python >nul 2>nul
if %errorlevel%==0 (
    echo Python is already installed.
    goto install_libs
)

echo Downloading Python installer...
powershell -Command "Invoke-WebRequest -Uri %PYTHON_URL% -OutFile %PYTHON_EXE%"

echo Installing Python silently (user mode)...
start /wait %PYTHON_EXE% /quiet InstallAllUsers=0 PrependPath=1 Include_test=0

:install_libs
echo Installing required Python libraries...
python -m pip install --upgrade pip
python -m pip install mutagen
python -m pip install pygame
python -m pip install pillow

echo Launching the music player...
start "" /min pythonw onngakusaisei.py
endlocal
