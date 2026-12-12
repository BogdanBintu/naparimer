@echo off
setlocal
rem Opens napari (with the Mosaic menu) from a conda environment.
rem Usage: open_naparimer.bat [environment]   (default "naparimer")

set "ENV_NAME=naparimer"
if not "%~1"=="" set "ENV_NAME=%~1"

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
echo Starting napari (naparimer) ...
naparimer
if errorlevel 1 (
  echo napari exited with an error.
  pause
)
