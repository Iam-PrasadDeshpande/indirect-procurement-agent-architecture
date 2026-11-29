@echo off
setlocal
cd /d "%~dp0"
title Agent architecture app
if "%PORT%"=="" set PORT=8501

rem ---- Offline bundle: runtime\python.exe ships inside the zip. No Python install, no internet, no pip. ----
if exist "%~dp0runtime\python.exe" (
  set PYEXE=%~dp0runtime\python.exe
  goto :pickport
)

rem ---- Source checkout (no runtime folder): fall back to a system Python and install packages once. ----
set VENV=%LOCALAPPDATA%\arch_flow_venv
set PY=
where py >nul 2>nul && py -3 -c "import sys;sys.exit(sys.version_info<(3,10))" >nul 2>nul && set PY=py -3
if not defined PY (where python >nul 2>nul && python -c "import sys;sys.exit(sys.version_info<(3,10))" >nul 2>nul && set PY=python)
if not defined PY (
  echo This copy has no bundled runtime and Python 3.10 or newer was not found.
  echo Use the full offline zip, or install Python from https://www.python.org/downloads/ and run this file again.
  pause
  exit /b 1
)
if not exist "%VENV%\Scripts\python.exe" (
  echo First run: creating environment in %VENV% and installing packages...
  %PY% -m venv "%VENV%" || goto :fail
)
"%VENV%\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt || goto :fail
set PYEXE=%VENV%\Scripts\python.exe

:pickport
rem Use the first free port from %PORT% upwards (so another local service on 8501 does not block this).
set /a LAST=%PORT%+9
:portloop
netstat -ano | findstr /R /C:"^ *TCP *[^ ]*:%PORT% .*LISTENING" >nul 2>nul
if not errorlevel 1 (
  set /a PORT+=1
  if %PORT% LEQ %LAST% goto :portloop
  echo No free port found between 8501 and %LAST%. Close other local servers and try again.
  pause
  exit /b 1
)

echo Starting on http://localhost:%PORT%  (close this window to stop)
start "" /min cmd /c "ping -n 6 127.0.0.1 >nul & start "" http://localhost:%PORT%"
"%PYEXE%" -m streamlit run app.py --server.address 127.0.0.1 --server.port %PORT% --server.headless true --browser.gatherUsageStats false
if errorlevel 1 (
  echo The app stopped with an error. See the messages above.
  pause
)
goto :eof

:fail
echo Setup failed. Check your internet connection and try again. Delete %VENV% to reset.
pause
exit /b 1
