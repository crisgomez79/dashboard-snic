@echo off
cd /d "%~dp0"
title Dashboard SNIC - PRODUCCION (waitress)
echo ============================================
echo  Dashboard SNIC - Observatorio Criminal
echo  Modo PRODUCCION (servidor waitress)
echo ============================================
echo.
echo Este script usa waitress (servidor de produccion), NO el server de
echo desarrollo de Dash. Pensado para correr en un servidor interno del
echo Ministerio o una PC siempre prendida en la red.
echo.

REM Verificar / crear entorno virtual e instalar dependencias
if not exist venv\Scripts\activate.bat (
    echo [AVISO] No se encontro entorno virtual. Creandolo...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo Instalando dependencias...
    pip install -r requirements.txt
    echo.
)

REM DASH_DEBUG=false: apaga el modo debug en produccion (sin reloader, sin
REM mensajes de error expuestos al usuario). Lo lee config.py / config_deptos.py.
echo Iniciando Dashboard PROVINCIAL     -^> http://0.0.0.0:8050
echo Iniciando Dashboard DEPARTAMENTAL  -^> http://0.0.0.0:8051
echo.
echo Para acceder desde otra PC de la red, usa la IP de ESTE servidor:
echo   http://IP-DEL-SERVIDOR:8050   y   http://IP-DEL-SERVIDOR:8051
echo (averigua la IP con el comando: ipconfig)
echo.
echo Si los usuarios remotos van a usar el boton "Ver Departamentos", antes de
echo lanzar seteá la URL real del departamental, por ejemplo:
echo   set DASHBOARD_DEPTOS_URL=http://IP-DEL-SERVIDOR:8051
echo.

REM waitress-serve "modulo:objeto_wsgi" -> usa el `server = app.server` ya expuesto.
REM waitress es 1 proceso multi-hilo: la memoria se comparte (importante para el
REM dataset departamental de ~544k filas, que se carga una sola vez).
start "SNIC Provincial PROD (8050)" cmd /k "call venv\Scripts\activate.bat && set DASH_DEBUG=false && waitress-serve --host=0.0.0.0 --port=8050 app:server"
start "SNIC Departamental PROD (8051)" cmd /k "call venv\Scripts\activate.bat && set DASH_DEBUG=false && waitress-serve --host=0.0.0.0 --port=8051 app_departamentos:server"

REM Dejar ver el mensaje unos segundos y cerrar esta ventana lanzadora
timeout /t 6 /nobreak >nul
