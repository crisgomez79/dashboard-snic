@echo off
title Dashboard SNIC - Observatorio Criminal
echo ============================================
echo  Dashboard SNIC - Observatorio Criminal
echo  Estadisticas Criminales Provinciales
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
echo Iniciando dashboard...
echo El navegador se abre solo: http://localhost:8050
echo.

REM El navegador lo abre app.py automaticamente (evita pestanas duplicadas)
python app.py

pause
