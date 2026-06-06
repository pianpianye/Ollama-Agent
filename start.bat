@echo off
chcp 65001 >nul
title 本地AI Agent
color 0A

echo ========================================
echo    启动本地AI Agent
echo ========================================
echo.

REM 设置工作目录为脚本所在目录
cd /d "%~dp0"

echo 工作目录: %CD%
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python
    pause
    exit /b 1
)

echo Python版本:
python --version
echo.

REM 快速检查依赖（静默模式）
python -c "import requests, colorama" >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖...
    pip install requests colorama -q -i https://pypi.tuna.tsinghua.edu.cn/simple
    echo.
)

echo 启动Agent...
echo.

REM 直接运行Python脚本，不等待
python agent.py