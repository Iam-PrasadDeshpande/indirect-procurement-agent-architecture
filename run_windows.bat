@echo off
setlocal
cd /d "%~dp0"
title Agent architecture app
if "%PORT%"=="" set PORT=8501
rem Environment lives in a short fixed path: Windows limits paths to 260 characters
rem and the packages contain deep folders, so installing next to a long unzip path can fail.
set VENV=%LOCALAPPDATA%\arch_flow_venv

rem Find Python 3.10+ (py launcher first, then python on PATH)
set PY=
where py >nul 2>nul && py -3 -c "import sys;sys.exit(sys.version_info<(3,10))" >nul 2>nul && set PY=py -3
if not defined PY (where python >nul 2>nul && python -c "import sys;sys.exit(sys.version_info<(3,10))" >nul 2>nul && set PY=python)
if not defined PY (
  echo Python 3.10 or newer is required. Install it from https://www.python.org/downloads/ and tick "Add python.exe to PATH", then run this file again.
  pause
  exit /b 1
)

if not exist "%VENV%\Scripts\python.exe" (
  echo First run: creating environment in %VENV% and installing packages ^(about a minute^)...
  %PY% -m venv "%VENV%" || goto :fail
)
"%VENV%\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt || goto :fail

echo Starting on http://localhost:%PORT%  ^(close this window to stop^)
"%VENV%\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.port %PORT% --browser.gatherUsageStats false
goto :eof

:fail
echo Setup failed. Check your internet connection and try again. Delete %VENV% to reset.
pause
exit /b 1