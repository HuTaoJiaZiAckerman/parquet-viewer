@echo off
chcp 65001 >nul
title Parquet Viewer
echo ============================================
echo   Parquet Viewer - Starting...
echo ============================================
echo.

set PYTHON=C:\Users\mingh\Python_env\polars_py312_venv\Scripts\python.exe
set SERVER=%~dp0server.py
set URL=http://localhost:8765

echo Python: %PYTHON%
echo Server: %SERVER%
echo.

start "" "%URL%"

echo Starting server at %URL%
echo Press Ctrl+C to stop.
echo.

"%PYTHON%" "%SERVER%"
