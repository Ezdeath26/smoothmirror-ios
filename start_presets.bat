@echo off
setlocal enabledelayedexpansion
title SmoothMirror iOS - Quick Launch Presets

set "SCRIPT_DIR=%~dp0"
set "UXPLAY_BIN=%SCRIPT_DIR%bin\uxplay.exe"

if not exist "%UXPLAY_BIN%" (
    where uxplay >nul 2>&1
    if %errorlevel%==0 (
        set "UXPLAY_BIN=uxplay"
    ) else (
        set "UXPLAY_BIN="
    )
)

:menu
cls
echo ====================================================
echo   SmoothMirror iOS v1.0.0 - Quick Launch Menu
echo   Author: https://github.com/Ezdeath26
echo   Engine: UxPlay / GStreamer
echo ====================================================
echo.
echo   [1] 360p  (640x360)   @ 60 FPS
echo   [2] 720p  (1280x720)  @ 60 FPS  [Recommended]
echo   [3] 1080p (1920x1080) @ 60 FPS
echo   [4] Launch SmoothMirror iOS GUI
echo   [5] Exit
echo.
set /p "choice=Select an option (1-5): "

if "%choice%"=="1" goto preset_360
if "%choice%"=="2" goto preset_720
if "%choice%"=="3" goto preset_1080
if "%choice%"=="4" goto launch_gui
if "%choice%"=="5" goto end
echo Invalid choice. Please enter 1-5.
pause
goto menu

:preset_360
call :check_uxplay || goto menu
echo Starting AirPlay receiver at 360p 60 FPS...
"%UXPLAY_BIN%" -n "SmoothMirror iOS" -s 640x360 -fps 60
pause
goto menu

:preset_720
call :check_uxplay || goto menu
echo Starting AirPlay receiver at 720p 60 FPS...
"%UXPLAY_BIN%" -n "SmoothMirror iOS" -s 1280x720 -fps 60
pause
goto menu

:preset_1080
call :check_uxplay || goto menu
echo Starting AirPlay receiver at 1080p 60 FPS...
"%UXPLAY_BIN%" -n "SmoothMirror iOS" -s 1920x1080 -fps 60
pause
goto menu

:launch_gui
if exist "%SCRIPT_DIR%smoothmirror_ios.exe" (
    start "" "%SCRIPT_DIR%smoothmirror_ios.exe"
) else (
    python "%SCRIPT_DIR%smoothmirror_ios.py"
)
goto end

:check_uxplay
if "%UXPLAY_BIN%"=="" (
    echo.
    echo [ERROR] uxplay.exe not found in "%SCRIPT_DIR%bin\" or on PATH.
    echo Please place uxplay.exe + GStreamer DLLs in bin\ or install UxPlay.
    echo.
    pause
    exit /b 1
)
exit /b 0

:end
endlocal
