@echo off
set "ROOT=%~dp0.."
set "PYTHONPATH=%ROOT%\src"
where python >nul 2>nul
if %ERRORLEVEL%==0 (python -m windows_cleanup %* & exit /b %ERRORLEVEL%)
where py >nul 2>nul
if %ERRORLEVEL%==0 (py -3 -m windows_cleanup %* & exit /b %ERRORLEVEL%)
echo Python 3.10 or newer is required. 1>&2
exit /b 1
