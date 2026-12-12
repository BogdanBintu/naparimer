@echo off
setlocal
rem ------------------------------------------------------------
rem  Installs naparimer (this repository) into a conda environment.
rem  Usage:  install_naparimer.bat            (environment "naparimer")
rem          install_naparimer.bat cellpose   (another environment)
rem  Safe to run again, e.g. after pulling new changes.
rem ------------------------------------------------------------

set "ENV_NAME=naparimer"
if not "%~1"=="" set "ENV_NAME=%~1"
rem Repository folder = the folder above this script.
for %%I in ("%~dp0..") do set "REPO=%%~fI"

rem If Anaconda is installed somewhere unusual, put its folder here.
set "CONDA_ROOT="
if defined CONDA_ROOT goto :found
for %%D in (
  "%ProgramData%\anaconda3"
  "%USERPROFILE%\anaconda3"
  "%USERPROFILE%\miniconda3"
  "%USERPROFILE%\miniforge3"
  "%LOCALAPPDATA%\anaconda3"
  "%ProgramData%\miniconda3"
  "C:\anaconda3"
) do (
  if not defined CONDA_ROOT if exist "%%~D\Scripts\activate.bat" set "CONDA_ROOT=%%~D"
)
if not defined CONDA_ROOT (
  echo Could not find Anaconda. Edit this file and set CONDA_ROOT.
  pause & exit /b 1
)

:found
call "%CONDA_ROOT%\Scripts\activate.bat" %ENV_NAME%
if /i not "%CONDA_DEFAULT_ENV%"=="%ENV_NAME%" (
  echo Could not activate the "%ENV_NAME%" environment.
  pause & exit /b 1
)

echo.
echo [1/3] Removing the older napari-zarr-channels plugin, if installed ...
python -m pip uninstall -y napari-zarr-channels >nul 2>&1

echo [2/3] Installing naparimer from %REPO% into %ENV_NAME% ...
python -m pip install --no-build-isolation -e "%REPO%"
if errorlevel 1 (
  echo Retrying with a normal pip install ...
  python -m pip install -e "%REPO%"
  if errorlevel 1 (
    echo.
    echo Install FAILED. Scroll up for the error.
    pause & exit /b 1
  )
)

echo [3/3] Setting napari reader preferences and making a Desktop launcher ...
naparimer --setup

echo.
naparimer --shortcut
echo.
echo Done. Start napari with the naparimer launcher on your Desktop
echo (or open_naparimer.bat %ENV_NAME%, or run: naparimer).
pause
