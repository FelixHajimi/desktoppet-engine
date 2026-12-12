@echo off
setlocal
cd /d "%~dp0"
cls

if exist ".venv\Scripts\python.exe" (
    set "PYTHON=%~dp0.venv\Scripts\python.exe"
) else (
    set "PYTHON=python"
)

"%PYTHON%" -m nuitka --version >nul 2>nul
if errorlevel 1 (
    echo Nuitka is not installed in the selected Python environment.
    echo Install it with: "%PYTHON%" -m pip install nuitka
    pause
    exit /b 1
)

set "BUILD_DIR=%~dp0build"

if /I "%DEBUG_CONSOLE%"=="1" (
    set "CONSOLE_MODE=force"
    set "BUILD_DIR=%~dp0build-debug"
) else (
    set "CONSOLE_MODE=disable"
)

if not exist "%BUILD_DIR%" mkdir "%BUILD_DIR%"

"%PYTHON%" -m nuitka ^
    ".src/main.py" ^
    --standalone ^
    --enable-plugin=upx ^
    --upx-binary=--best ^
    --windows-console-mode=%CONSOLE_MODE% ^
    --windows-icon-from-ico="%~dp0icon.ico" ^
    --include-data-files="%~dp0icon.ico=icon.ico" ^
    --output-dir="%BUILD_DIR%" ^
    --output-filename="DesktopPet.exe" ^
    --windows-company-name="Felix" ^
    --windows-product-name="DesktopPet" ^
    --windows-file-version=0.0.0.189 ^
    --windows-product-version=0.0.0.189 ^
    --windows-file-description="DesktopPet - A lightweight desktop pet engine that supports physics simulation, plugin extensions, internationalization, and logging. Bring any character to life on your desktop." ^
    --jobs=12 ^
    --zig

if errorlevel 1 (
    echo Build failed.
    pause
    exit /b 1
)

echo Build complete. See the %BUILD_DIR% folder under build.
pause
