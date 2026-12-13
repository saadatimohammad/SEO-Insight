@echo off
setlocal
cd /d "%~dp0"

set "RUNTIME=%SystemRoot%\System32"

echo SEO Insight - Windows Launcher
echo ========================================

for %%F in (msvcp140.dll vcomp140.dll vcruntime140.dll vcruntime140_1.dll) do (
    if not exist "%RUNTIME%\%%F" goto missing_runtime
)

if not exist "_internal\python313.dll" goto setup_error

for %%F in (msvcp140.dll vcomp140.dll vcruntime140.dll vcruntime140_1.dll) do (
    copy /Y "%RUNTIME%\%%F" "_internal\%%F" >nul || goto setup_error
)

copy /Y "%RUNTIME%\msvcp140.dll" "_internal\numpy.libs\msvcp140-a4c2229bdc2a2a630acdc095b4d86008.dll" >nul || goto setup_error

copy /Y "%RUNTIME%\msvcp140.dll" "_internal\pandas.libs\msvcp140-a4c2229bdc2a2a630acdc095b4d86008.dll" >nul || goto setup_error

copy /Y "%RUNTIME%\msvcp140.dll" "_internal\sklearn\.libs\msvcp140.dll" >nul || goto setup_error

copy /Y "%RUNTIME%\vcomp140.dll" "_internal\sklearn\.libs\vcomp140.dll" >nul || goto setup_error

echo Runtime preparation completed.
echo.

"SEO Insight.exe"
set "RESULT=%ERRORLEVEL%"

echo.
echo Exit code: %RESULT%
pause
exit /b %RESULT%

:missing_runtime
echo Microsoft Visual C++ Redistributable x64 is required.
echo Download: https://aka.ms/vc14/vc_redist.x64.exe
pause
exit /b 1

:setup_error
echo Runtime preparation failed.
echo Extract the complete archive to a writable folder.
pause
exit /b 1