@echo off
setlocal ENABLEEXTENSIONS

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"
set "VENV=%ROOT%\.venv"
set "FORCE_UPGRADE=0"
if /I "%~1"=="--upgrade" set "FORCE_UPGRADE=1"
if /I "%~1"=="/upgrade" set "FORCE_UPGRADE=1"
if /I "%~1"=="upgrade" set "FORCE_UPGRADE=1"

set "VENV_NEW=0"
if exist "%VENV%\Scripts\python.exe" goto :venv_ready

echo Creating virtual environment...
call :create_venv
if exist "%VENV%\Scripts\python.exe" (
	set "VENV_NEW=1"
	goto :venv_ready
)

echo Failed to create a Python virtual environment. Please ensure Python 3.13 (or newer) is installed.
exit /b 1

:venv_ready
set "PYTHON=%VENV%\Scripts\python.exe"
echo Using virtual environment at %VENV%.

if "%VENV_NEW%"=="1" (
	echo First run detected; preparing tools...
	call :upgrade_pip || goto :pip_error
	call :install_gallery_dl --upgrade || goto :pip_error
) else (
	if "%FORCE_UPGRADE%"=="1" (
		echo Forcing dependency upgrades...
		call :upgrade_pip || goto :pip_error
		call :install_gallery_dl --upgrade || goto :pip_error
	) else (
		echo Reusing existing environment ^(pass --upgrade to refresh pip and gallery-dl^).
		call :ensure_gallery_dl || goto :pip_error
	)
)

set "PYTHONPATH=%ROOT%;%PYTHONPATH%"

echo Launching gallery-dl GUI...
pushd "%ROOT%"
call "%PYTHON%" -m gui
set "EXIT_CODE=%ERRORLEVEL%"
popd
exit /b %EXIT_CODE%

:pip_error
echo Failed to install required Python packages.
exit /b 1

:create_venv
py -3.13 -m venv "%VENV%" 2>nul
if exist "%VENV%\Scripts\python.exe" exit /b 0

py -3 -m venv "%VENV%" 2>nul
if exist "%VENV%\Scripts\python.exe" exit /b 0

python -m venv "%VENV%"
exit /b 0

:upgrade_pip
call "%PYTHON%" -m pip install --upgrade pip
exit /b %ERRORLEVEL%

:install_gallery_dl
set "_MODE=%~1"
if "%_MODE%"=="--upgrade" (
	call "%PYTHON%" -m pip install --upgrade gallery-dl
) else (
	call "%PYTHON%" -m pip install gallery-dl
)
set "RC=%ERRORLEVEL%"
set "_MODE="
exit /b %RC%

:ensure_gallery_dl
"%PYTHON%" -m pip show gallery-dl >nul 2>&1
if errorlevel 1 (
	echo gallery-dl not found in this environment. Installing now...
	call :install_gallery_dl || exit /b 1
) else (
	echo gallery-dl already installed.
)
exit /b 0
