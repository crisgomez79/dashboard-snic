@echo off
title Dashboard SNIC - Departamentos
echo ============================================
echo  Dashboard SNIC - Departamentos
echo  Estadisticas Criminales Departamentales
echo ============================================
echo.

REM Verificar si existe entorno virtual
if exist venv\Scripts\activate.bat (
    echo Activando entorno virtual...
    call venv\Scripts\activate.bat
) else (
    echo [AVISO] No se encontro entorno virtual.
    echo Creando entorno virtual...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo Instalando dependencias...
    pip install -r requirements.txt
)

echo.
echo Iniciando dashboard departamental...
echo Abrir en el navegador: http://localhost:8051
echo Dashboard provincial en: http://localhost:8050
echo.

REM Abrir navegador despues de 3 segundos
start /b cmd /c "timeout /t 3 /nobreak >nul && start http://localhost:8051"

python app_departamentos.py

pause
