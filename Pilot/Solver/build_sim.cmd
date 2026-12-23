@echo off
setlocal
if not exist "%~dp0..\Work" mkdir "%~dp0..\Work"
cd /d "%~dp0..\Work"
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 exit /b 1
cl /nologo /O2 /EHsc /std:c++17 /fp:precise /LD ..\Solver\physics.cpp /Fe:sim.dll
exit /b %errorlevel%
