@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PATH=%LocalAppData%\Microsoft\WinGet\Links;%PATH%"
call :findpy
if defined PY311 goto ready
winget install --exact --id Python.Python.3.11 --source winget --scope user --silent || exit /b 1
call :findpy
if not defined PY311 exit /b 1
:ready
"%PY311%" setup.py %*
exit /b %errorlevel%
:findpy
set "PY311="
for /f "delims=" %%i in ('py -3.11 -c "import sys; print(sys.executable)" 2^>nul') do set "PY311=%%i"
if defined PY311 exit /b 0
if exist "%LocalAppData%\Programs\Python\Python311\python.exe" set "PY311=%LocalAppData%\Programs\Python\Python311\python.exe"
if defined PY311 exit /b 0
for /f "delims=" %%i in ('python -c "import sys; assert sys.version_info[:2]==(3,11); print(sys.executable)" 2^>nul') do set "PY311=%%i"
exit /b 0
