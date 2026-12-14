@echo off
rem =====================================================================
rem  flash.bat  -  compile + upload + verify, one command
rem
rem    flash.bat COM14
rem
rem  Requires tools\arduino-cli\arduino-cli.exe (already in the project).
rem =====================================================================
setlocal
set PORT=%~1
if "%PORT%"=="" set PORT=COM14
set ROOT=%~dp0..
set CLI=%ROOT%\tools\arduino-cli\arduino-cli.exe
set SKETCH=%ROOT%\firmware\StepperDrive

echo [1/3] compile ...
"%CLI%" compile --fqbn arduino:avr:uno "%SKETCH%"
if errorlevel 1 goto fail

echo [2/3] upload to %PORT% ...
"%CLI%" upload -p %PORT% --fqbn arduino:avr:uno "%SKETCH%"
if errorlevel 1 goto fail

echo [3/3] verify ...
timeout /t 3 /nobreak >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%\tools\serial-cmd.ps1" -Port %PORT% -Cmd "?" -Wait 3
goto done

:fail
echo.
echo *** FAILED - check the message above ***
echo If it says "Access is denied", the COM port is held by another app
echo (antivirus device control, serial monitor, or a stale driver handle).
echo Try: unplug/replug the USB cable, or reboot Windows.

:done
endlocal
