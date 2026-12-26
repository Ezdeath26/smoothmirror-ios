@echo off
setlocal enabledelayedexpansion
title SmoothMirror iOS — Uninstaller

echo ============================================================
echo   SmoothMirror iOS v1.0.0 — Uninstaller
echo   Author: Ezdeath26 (https://github.com/Ezdeath26)
echo ============================================================
echo.
set /p "confirm=Are you sure you want to uninstall SmoothMirror iOS? (Y/N): "
if /i not "%confirm%"=="Y" (
    echo Uninstall cancelled.
    pause
    exit /b 0
)

echo.
echo Stopping any running SmoothMirror iOS or UxPlay processes...
taskkill /f /im "SmoothMirror iOS.exe" >nul 2>&1
taskkill /f /im "uxplay.exe" >nul 2>&1
taskkill /f /im "uxplay-windows.exe" >nul 2>&1

echo Checking Windows Installer registry for SmoothMirror iOS MSI...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$paths = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*', 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*', 'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*'; ^
   $app = Get-ItemProperty $paths -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName -like 'SmoothMirror iOS*' } | Select-Object -First 1; ^
   if ($app -and $app.PSChildName -match '^\{[0-9A-Fa-f-]+\}$') { ^
       Write-Host ('Running msiexec /x ' + $app.PSChildName + ' ...'); ^
       Start-Process 'msiexec.exe' -ArgumentList ('/x ' + $app.PSChildName + ' /qb!') -Wait ^
   }"

set "INSTALL_DIR=%ProgramFiles%\SmoothMirror iOS"
if exist "%INSTALL_DIR%" (
    echo Removing remaining files in "%INSTALL_DIR%"...
    rmdir /s /q "%INSTALL_DIR%" >nul 2>&1
)

del /f /q "%USERPROFILE%\Desktop\SmoothMirror iOS.lnk" >nul 2>&1
del /f /q "%PUBLIC%\Desktop\SmoothMirror iOS.lnk" >nul 2>&1
del /f /q "%USERPROFILE%\Desktop\Uninstall SmoothMirror iOS.lnk" >nul 2>&1

echo.
echo SmoothMirror iOS has been uninstalled.
pause
endlocal
