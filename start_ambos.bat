@echo off
cd /d "%~dp0"
title Dashboard SNIC - Iniciar ambos dashboards
echo ============================================
echo  Dashboard SNIC - Observatorio Criminal
echo  Iniciando AMBOS dashboards
echo ============================================
echo.

REM Verificar / crear entorno virtual
if not exist venv\Scripts\activate.bat (
    echo [AVISO] No se encontro entorno virtual. Creandolo...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo Instalando dependencias...
    pip install -r requirements.txt
    echo.
)

echo Iniciando Dashboard PROVINCIAL     -^> http://localhost:8050
echo Iniciando Dashboard DEPARTAMENTAL  -^> http://localhost:8051
echo.
echo Cada dashboard abre en su propia ventana y en el navegador del sistema.
echo Cerra cada ventana (o Ctrl+C dentro de ella) para detener ese dashboard.
echo.

start "Dashboard Provincial (8050)" cmd /k "call venv\Scripts\activate.bat && python app.py"
start "Dashboard Departamental (8051)" cmd /k "call venv\Scripts\activate.bat && python app_departamentos.py"

REM Dejar ver el mensaje unos segundos y cerrar esta ventana lanzadora
timeout /t 4 /nobreak >nul
