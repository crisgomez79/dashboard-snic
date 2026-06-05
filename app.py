"""Dashboard SNIC - Aplicación principal Dash.

Observatorio Provincial de Seguridad Ciudadana
Análisis Provincial

Ejecutar:
    python app.py

Acceder en:
    http://localhost:8050
"""

import os
import webbrowser
from threading import Timer

import dash
import dash_bootstrap_components as dbc
from dash import html, dcc

from config import HOST, PORT, DEBUG, PROVINCIA_PRINCIPAL, DASHBOARD_DEPTOS_URL
from data.data_processor import load_dataframe, load_datos_nacionales, get_anios_disponibles, get_ultima_actualizacion, get_codigos_delitos
from layouts.header import crear_header
from layouts.filtros import crear_filtros
from layouts.kpis import crear_kpis
from layouts.graficos import crear_graficos
from layouts.tabla import crear_tabla
from callbacks.filtros_cb import registrar_callbacks_filtros
from callbacks.kpis_cb import registrar_callbacks_kpis
from callbacks.graficos_cb import registrar_callbacks_graficos
from callbacks.tabla_cb import registrar_callbacks_tabla
from callbacks.export_html_cb import registrar_callback_export_html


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
print("Cargando datos SNIC...")
DF = load_dataframe()
print(f"  Datos cargados: {len(DF):,} registros, "
      f"{DF['provincia'].nunique()} provincias, "
      f"{DF['anio'].nunique()} años, "
      f"{DF['delito'].nunique()} delitos")

print("Cargando datos nacionales...")
DF_NACIONAL = load_datos_nacionales()

ANIOS = get_anios_disponibles(DF)
DELITOS_DISPONIBLES = sorted(DF["delito"].unique().tolist())
CODIGOS_DELITOS = get_codigos_delitos(DF)
FECHA_ACTUALIZACION = get_ultima_actualizacion()

# =============================================================================
# INICIALIZAR APP
# =============================================================================
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.FLATLY],
    title="Dashboard SNIC - Observatorio Criminal",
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
        # Store para redireccion al dashboard departamental
        dcc.Store(id="redirect-deptos"),

        # Header
        crear_header(FECHA_ACTUALIZACION),

        # Filtros
        crear_filtros(ANIOS, DELITOS_DISPONIBLES, CODIGOS_DELITOS),

        # KPIs
        crear_kpis(),

        # Gráficos
        crear_graficos(),

        # Tabla
        crear_tabla(),

        # Footer
        html.Footer(
            html.Div(
                [
                    html.Hr(),
                    html.P(
                        "Dashboard SNIC - Observatorio Provincial de Seguridad Ciudadana | "
                        f"Ministerio de Seguridad y Justicia - Provincia de {PROVINCIA_PRINCIPAL}",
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
registrar_callbacks_filtros(app, DF, CODIGOS_DELITOS)
registrar_callbacks_kpis(app, DF, DF_NACIONAL)
registrar_callbacks_graficos(app, DF, CODIGOS_DELITOS, DF_NACIONAL)
registrar_callbacks_tabla(app, DF, DF_NACIONAL, CODIGOS_DELITOS)
registrar_callback_export_html(app)

# Actualizar href del boton "Ver Departamentos" segun provincia seleccionada
from dash import clientside_callback, Input, Output, callback

@app.callback(
    Output("link-departamentos", "href"),
    Input("filtro-provincia", "value"),
)
def actualizar_link_departamentos(provincia):
    prov = provincia if provincia and provincia != "Total País" else "Mendoza"
    return f"{DASHBOARD_DEPTOS_URL}/?provincia={prov}"

# Callback clientside: abre dashboard departamental en nueva pestana
clientside_callback(
    """
    function(url) {
        if (url) {
            window.open(url, '_blank');
        }
        return window.dash_clientside.no_update;
    }
    """,
    Output("redirect-deptos", "clear_data"),
    Input("redirect-deptos", "data"),
    prevent_initial_call=True,
)

# =============================================================================
# EJECUTAR
# =============================================================================
def _abrir_navegador():
    """Abre el dashboard en el navegador del sistema (Chrome/Edge), no en el
    navegador interno de VS Code."""
    webbrowser.open(f"http://localhost:{PORT}")


if __name__ == "__main__":
    print(f"\nDashboard SNIC iniciado en http://localhost:{PORT}")
    print(f"Accesible desde la red en http://0.0.0.0:{PORT}")
    print("Presione Ctrl+C para detener.\n")

    # Abrir el navegador una sola vez. Con debug=True el reloader corre el script
    # dos veces; abrimos sólo en el proceso worker (WERKZEUG_RUN_MAIN == "true")
    # para no duplicar la pestaña. El delay deja que el servidor levante primero.
    if not DEBUG or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        Timer(1.5, _abrir_navegador).start()

    app.run(host=HOST, port=PORT, debug=DEBUG)
