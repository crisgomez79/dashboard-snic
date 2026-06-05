"""Dashboard SNIC - Aplicacion principal Dash (nivel departamental).

Observatorio Provincial de Seguridad Ciudadana
Analisis Departamental

Ejecutar:
    python app_departamentos.py

Acceder en:
    http://localhost:8051
"""

import os
import webbrowser
from threading import Timer

import dash
import dash_bootstrap_components as dbc
from dash import html, dcc

from config_deptos import HOST, PORT, DEBUG, DEFAULTS
from data.data_processor_deptos import (
    load_dataframe_deptos, get_anios_disponibles, get_codigos_delitos,
    get_provincias_disponibles, get_departamentos_provincia, get_ultima_actualizacion,
)
from layouts_deptos.header import crear_header_deptos
from layouts_deptos.filtros import crear_filtros_deptos
from layouts_deptos.kpis import crear_kpis_deptos
from layouts_deptos.graficos import crear_graficos_deptos
from layouts_deptos.tabla import crear_tabla_deptos

# =============================================================================
# TIPOGRAFÍA INSTITUCIONAL EN LOS GRÁFICOS (Roboto - Manual OPSC)
# =============================================================================
import plotly.io as pio
import plotly.graph_objects as go

pio.templates["opsc"] = go.layout.Template(
    layout=dict(font=dict(family="Roboto, 'Segoe UI', Tahoma, sans-serif"))
)
# Se compone con la plantilla base "plotly" para no perder grillas/estilos
pio.templates.default = "plotly+opsc"

# =============================================================================
# CARGA DE DATOS (una sola vez al inicio)
# =============================================================================
print("Cargando datos SNIC departamentales...")
DF_DEPTOS = load_dataframe_deptos()
print(f"  Datos cargados: {len(DF_DEPTOS):,} registros, "
      f"{DF_DEPTOS['provincia'].nunique()} provincias, "
      f"{DF_DEPTOS['departamento'].nunique()} departamentos, "
      f"{DF_DEPTOS['anio'].nunique()} anios, "
      f"{DF_DEPTOS['delito'].nunique()} delitos")

ANIOS = get_anios_disponibles(DF_DEPTOS)
PROVINCIAS_DISPONIBLES = get_provincias_disponibles(DF_DEPTOS)
DELITOS_DISPONIBLES = sorted(DF_DEPTOS["delito"].unique().tolist())
CODIGOS_DELITOS = get_codigos_delitos(DF_DEPTOS)
FECHA_ACTUALIZACION = get_ultima_actualizacion()

# =============================================================================
# INICIALIZAR APP
# =============================================================================
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.FLATLY],
    title="Dashboard SNIC - Departamentos",
    update_title="Actualizando...",
    suppress_callback_exceptions=True,
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"},
    ],
)

server = app.server

# =============================================================================
# LAYOUT
# =============================================================================
app.layout = dbc.Container(
    [
        # Componente para leer parametros de URL (?provincia=Mendoza)
        dcc.Location(id="dep-url", refresh=False),

        # Header (incluye link de volver al dashboard provincial)
        crear_header_deptos(FECHA_ACTUALIZACION),

        # Filtros
        crear_filtros_deptos(ANIOS, DELITOS_DISPONIBLES, PROVINCIAS_DISPONIBLES,
                             CODIGOS_DELITOS),

        # KPIs
        crear_kpis_deptos(),

        # Graficos
        crear_graficos_deptos(),

        # Tabla
        crear_tabla_deptos(),

        # Footer
        html.Footer(
            html.Div(
                [
                    html.Hr(),
                    html.P(
                        "Dashboard SNIC - Observatorio Provincial de Seguridad Ciudadana | "
                        f"Ministerio de Seguridad y Justicia - Analisis Departamental",
                        className="text-center text-muted",
                    ),
                ],
            ),
            className="mt-4 mb-3",
        ),
    ],
    fluid=True,
    className="dashboard-container",
)

# =============================================================================
# REGISTRAR CALLBACKS
# =============================================================================
# Los callbacks se registraran desde callbacks_deptos/ cuando se creen
try:
    from callbacks_deptos.filtros_cb import registrar_callbacks_filtros_deptos
    registrar_callbacks_filtros_deptos(app, DF_DEPTOS, CODIGOS_DELITOS)
except ImportError:
    print("  [AVISO] callbacks_deptos.filtros_cb no encontrado, se omite.")

try:
    from callbacks_deptos.kpis_cb import registrar_callbacks_kpis_deptos
    registrar_callbacks_kpis_deptos(app, DF_DEPTOS)
except ImportError:
    print("  [AVISO] callbacks_deptos.kpis_cb no encontrado, se omite.")

try:
    from callbacks_deptos.graficos_cb import registrar_callbacks_graficos_deptos
    registrar_callbacks_graficos_deptos(app, DF_DEPTOS, CODIGOS_DELITOS)
except ImportError:
    print("  [AVISO] callbacks_deptos.graficos_cb no encontrado, se omite.")

try:
    from callbacks_deptos.tabla_cb import registrar_callbacks_tabla_deptos
    registrar_callbacks_tabla_deptos(app, DF_DEPTOS, CODIGOS_DELITOS)
except ImportError:
    print("  [AVISO] callbacks_deptos.tabla_cb no encontrado, se omite.")

try:
    from callbacks_deptos.export_html_cb import registrar_callback_export_html_deptos
    registrar_callback_export_html_deptos(app)
except ImportError:
    print("  [AVISO] callbacks_deptos.export_html_cb no encontrado, se omite.")

# Callback: leer parametro ?provincia= de la URL y preseleccionar en el filtro
from dash import Input, Output
from urllib.parse import parse_qs, urlparse

@app.callback(
    Output("dep-filtro-provincia", "value"),
    Input("dep-url", "search"),
    prevent_initial_call=False,
)
def preseleccionar_provincia_desde_url(search):
    """Lee ?provincia=Mendoza de la URL y preselecciona en el filtro."""
    if search:
        params = parse_qs(search.lstrip("?"))
        provincia = params.get("provincia", [None])[0]
        if provincia and provincia in PROVINCIAS_DISPONIBLES:
            return provincia
    return DEFAULTS["provincia"]

# =============================================================================
# EJECUTAR
# =============================================================================
def _abrir_navegador():
    """Abre el dashboard en el navegador del sistema (Chrome/Edge), no en el
    navegador interno de VS Code."""
    webbrowser.open(f"http://localhost:{PORT}")


if __name__ == "__main__":
    print(f"\nDashboard SNIC Departamental iniciado en http://localhost:{PORT}")
    print(f"Accesible desde la red en http://0.0.0.0:{PORT}")
    print(f"Dashboard provincial en http://localhost:8050")
    print("Presione Ctrl+C para detener.\n")

    # IMPORTANTE: se DESACTIVA el reloader (use_reloader=False). El dataset
    # departamental es grande (~544k filas); con el reloader de debug el script
    # corre DOS veces y carga los datos dos veces, agotando la memoria
    # (OpenBLAS: "Memory allocation failed"). Sin reloader carga una sola vez.
    # Contra: no recarga solo al editar código — hay que reiniciar a mano.
    # Como el proceso es único, abrimos el navegador directamente.
    Timer(1.5, _abrir_navegador).start()

    app.run(host=HOST, port=PORT, debug=DEBUG, use_reloader=False)
