@echo off
REM Double-click on Windows: runs the PowerShell setup.
powershell -ExecutionPolicy Bypass -File "%~dp0setup_windows.ps1"
pause
