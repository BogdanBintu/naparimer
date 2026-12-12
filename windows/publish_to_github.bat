@echo off
setlocal EnableDelayedExpansion
rem ------------------------------------------------------------
rem  Makes this folder a git repository (first time only), commits
rem  any changes, and pushes to GitHub.
rem
rem  Usage:  publish_to_github.bat https://github.com/OWNER/naparimer.git
rem          publish_to_github.bat            (commit only, or push to the
rem                                            remote already set up)
rem ------------------------------------------------------------
for %%I in ("%~dp0..") do set "REPO=%%~fI"
cd /d "%REPO%"

where git >nul 2>&1
if errorlevel 1 (
  echo git was not found. Install Git for Windows ^(https://git-scm.com^)
  echo or run:  conda install git   and try again.
  pause & exit /b 1
)

for /f "delims=" %%N in ('git config user.name 2^>nul') do set "GIT_NAME=%%N"
if not defined GIT_NAME (
  set /p "GIT_NAME=Your name for git commits: "
  git config --global user.name "!GIT_NAME!"
)
for /f "delims=" %%E in ('git config user.email 2^>nul') do set "GIT_EMAIL=%%E"
if not defined GIT_EMAIL (
  set /p "GIT_EMAIL=Your email for git commits: "
  git config --global user.email "!GIT_EMAIL!"
)

if not exist ".git" (
  echo Creating the git repository in %REPO% ...
  git init -b main || (pause & exit /b 1)
)

git add -A
git diff --cached --quiet
if errorlevel 1 (
  git rev-parse --verify HEAD >nul 2>&1
  if errorlevel 1 (
    git commit -q -m "naparimer: napari reader and mosaic tools for lab zarr data"
  ) else (
    set /p "MSG=Describe your changes (commit message): "
    git commit -q -m "!MSG!"
  )
  echo Committed.
) else (
  echo Nothing new to commit.
)

if not "%~1"=="" (
  git remote get-url origin >nul 2>&1
  if errorlevel 1 (git remote add origin "%~1") else (git remote set-url origin "%~1")
)
git remote get-url origin >nul 2>&1
if errorlevel 1 (
  echo.
  echo No GitHub address yet. Create an empty repository named naparimer on
  echo github.com, then run:  publish_to_github.bat https://github.com/OWNER/naparimer.git
  pause & exit /b 0
)

echo Pushing to GitHub ...
git push -u origin main
if errorlevel 1 (
  echo Push failed. Scroll up for the reason ^(sign-in, or the GitHub repository is not empty^).
  pause & exit /b 1
)
echo.
echo Done. On another computer:
for /f "delims=" %%U in ('git remote get-url origin') do echo   pip install "git+%%U"
pause
