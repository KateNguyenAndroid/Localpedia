@echo off
setlocal
echo Building Localpedia.exe ...

REM Clean previous build
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__

set NAME=Localpedia
set ICONOPT=
if exist assets\icon.ico (
    set ICONOPT=--icon assets\icon.ico
) else (
    echo [Info] assets\icon.ico not found. Building without custom icon.
)

pyinstaller ^
 --noconfirm ^
 --onefile ^
 --noconsole ^
 --name %NAME% ^
 %ICONOPT% ^
 --add-data "assets;assets" ^
 --add-data "sample_data;sample_data" ^
 --add-data "LICENSE;." ^
 --add-data "README.md;." ^
 main.py

if %errorlevel% neq 0 (
    echo Build failed.
    exit /b %errorlevel%
)
echo Build finished. Output: dist\Localpedia.exe
endlocal