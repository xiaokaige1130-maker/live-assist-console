@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

set "APP_TITLE=Live Assist Console"
set "APP_ENTRY=%~dp0run.py"
set "CONFIG_PATH=%~dp0config\demo_config.json"
set "PYTHON_CMD="
set "DETACHED=0"

if exist "%~dp0.venv\Scripts\pythonw.exe" (
    set "PYTHON_CMD=%~dp0.venv\Scripts\pythonw.exe"
    set "DETACHED=1"
) else if exist "%~dp0.venv\Scripts\python.exe" (
    set "PYTHON_CMD=%~dp0.venv\Scripts\python.exe"
) else (
    where py >nul 2>nul && set "PYTHON_CMD=py -3"
)

if not defined PYTHON_CMD (
    where pythonw >nul 2>nul && set "PYTHON_CMD=pythonw" && set "DETACHED=1"
)

if not defined PYTHON_CMD (
    where python >nul 2>nul && set "PYTHON_CMD=python"
)

if not defined PYTHON_CMD (
    echo [ERROR] 未找到可用的 Python 启动命令。
    echo 请先安装 Python 3，并建议在项目目录执行：
    echo   python -m venv .venv
    echo   .venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

if not exist "%APP_ENTRY%" (
    echo [ERROR] 未找到 run.py：%APP_ENTRY%
    pause
    exit /b 1
)

if not exist "%CONFIG_PATH%" (
    echo [ERROR] 未找到配置文件：%CONFIG_PATH%
    pause
    exit /b 1
)

if "%DETACHED%"=="1" (
    start "%APP_TITLE%" /d "%~dp0" %PYTHON_CMD% "%APP_ENTRY%" --config "%CONFIG_PATH%"
    exit /b 0
)

title %APP_TITLE%
%PYTHON_CMD% "%APP_ENTRY%" --config "%CONFIG_PATH%"
if errorlevel 1 (
    echo.
    echo [ERROR] 启动失败，请检查依赖是否已安装：
    echo   pip install -r requirements.txt
    pause
    exit /b 1
)

exit /b 0
