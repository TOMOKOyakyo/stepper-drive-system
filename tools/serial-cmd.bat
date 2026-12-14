@echo off
rem serial-cmd.bat - thin wrapper around serial-cmd.ps1 (bypass execution policy)
rem   serial-cmd.bat -List
rem   serial-cmd.bat -Port COM5 -Cmd "H"
rem   serial-cmd.bat -Port COM5 -Monitor 10
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0serial-cmd.ps1" %*
