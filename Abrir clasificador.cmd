@echo off
cd /d "%~dp0"
if exist "motor\pythonw.exe" (
    start "" "motor\pythonw.exe" -E -s -B "iniciar.py"
    exit /b
)
if exist ".venv\Scripts\pythonw.exe" (
    start "" ".venv\Scripts\pythonw.exe" -E -s -B "iniciar.py"
    exit /b
)
echo Extrae toda la carpeta del ZIP antes de abrir el clasificador.
pause
