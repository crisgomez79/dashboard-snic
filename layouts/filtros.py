"""Sección de filtros del dashboard."""

import dash_bootstrap_components as dbc
from dash import html, dcc

from config import CATEGORIAS_DELITOS, PROVINCIAS, DEFAULTS


def crear_filtros(anios_disponibles, delitos_disponibles, codigos_delitos=None):
    """Crea la sección de filtros del dashboard."""
    anio_min = min(anios_disponibles) if anios_disponibles else 2000
    anio_max = max(anios_disponibles) if anios_disponibles else 2024
    provincias_list = sorted(PROVINCIAS.keys())
    categorias = ["Todas"] + list(CATEGORIAS_DELITOS.keys())

    return dbc.Card(
        dbc.CardBody(
            [
                html.H5("Filtros", className="filtros-titulo mb-3"),
                dbc.Row(
                    [
                        # Métrica
                        dbc.Col(
                            [
                                html.Label("Métrica", className="filtro-label"),
                                dbc.RadioItems(
                                    id="filtro-metrica",
                                    options=[
                                        {"label": "Hechos", "value": "hechos"},
                                        {"label": "Víctimas", "value": "victimas"},
                                    ],
                                    value=DEFAULTS["metrica"],
                                    inline=True,
                                    className="filtro-radio",
                                ),
                            ],
                            xs=12, sm=6, md=3, lg=2,
                            className="mb-2",
                        ),
                        # Valor
                        dbc.Col(
                            [
                                html.Label("Valor", className="filtro-label"),
                                dbc.RadioItems(
                                    id="filtro-valor",
                                    options=[
                                        {"label": "Tasa (c/100k)", "value": "tasa"},
                                        {"label": "Cantidad", "value": "cantidad"},
                                    ],
                                    value=DEFAULTS["valor"],
                                    inline=True,
                                    className="filtro-radio",
                                ),
                            ],
                            xs=12, sm=6, md=3, lg=2,
                            className="mb-2",
                        ),
                        # Categoría
                        dbc.Col(
                            [
                                html.Label("Categoría", className="filtro-label"),
                                dcc.Dropdown(
                                    id="filtro-categoria",
                                    options=[{"label": c, "value": c} for c in categorias],
                                    value=DEFAULTS["categoria"],
                                    clearable=False,
                                    className="filtro-dropdown",
                                ),
                            ],
                            xs=12, sm=6, md=3, lg=2,
                            className="mb-2",
                        ),
                        # Delito
                        dbc.Col(
                            [
                                html.Label("Delito", className="filtro-label"),
                                dcc.Dropdown(
                                    id="filtro-delito",
                                    options=_opciones_delitos(delitos_disponibles, codigos_delitos),
                                    value=DEFAULTS["delito"],
                                    clearable=False,
                                    className="filtro-dropdown",
                                ),
                            ],
                            xs=12, sm=6, md=3, lg=2,
                            className="mb-2",
                        ),
                    ],
                    className="mb-2",
                ),
                dbc.Row(
                    [
                        # Provincia principal
                        dbc.Col(
                            [
                                html.Label("Provincia", className="filtro-label"),
                                dcc.Dropdown(
                                    id="filtro-provincia",
                                    options=[{"label": "Total País", "value": "Total País"}]
                                            + [{"label": p, "value": p} for p in provincias_list],
                                    value=DEFAULTS["provincia"],
                                    clearable=False,
                                    className="filtro-dropdown",
                                ),
                            ],
                            xs=12, sm=6, md=3, lg=2,
                            className="mb-2",
                        ),
                        # Comparar con
                        dbc.Col(
                            [
                                html.Label("Comparar con", className="filtro-label"),
                                dcc.Dropdown(
                                    id="filtro-comparar",
                                    options=[{"label": p, "value": p} for p in provincias_list],
                                    value=[],
                                    multi=True,
                                    placeholder="Seleccionar provincias...",
                                    className="filtro-dropdown",
                                ),
                            ],
                            xs=12, sm=6, md=3, lg=4,
                            className="mb-2",
                        ),
                        # Año desde
                        dbc.Col(
                            [
                                html.Label("Desde", className="filtro-label"),
                                dcc.Dropdown(
                                    id="filtro-anio-inicio",
                                    options=[{"label": str(a), "value": a}
                                             for a in anios_disponibles],
                                    value=DEFAULTS["anio_inicio"],
                                    clearable=False,
                                    className="filtro-dropdown",
                                ),
                            ],
                            xs=6, sm=3, md=2, lg=1,
                            className="mb-2",
                        ),
                        # Año hasta
                        dbc.Col(
                            [
                                html.Label("Hasta", className="filtro-label"),
                                dcc.Dropdown(
                                    id="filtro-anio-fin",
                                    options=[{"label": str(a), "value": a}
                                             for a in anios_disponibles],
                                    value=anio_max,
                                    clearable=False,
                                    className="filtro-dropdown",
                                ),
                            ],
                            xs=6, sm=3, md=2, lg=1,
                            className="mb-2",
                        ),
                    ],
                ),
            ],
        ),
        className="filtros-card mb-3",
    )


def _opciones_delitos(delitos, codigos=None):
    """Genera opciones de dropdown para delitos, con código y marcando los sin víctimas."""
    from config import tiene_victimas
    if codigos is None:
        codigos = {}
    opciones = [{"label": "Todos", "value": "Todos"}]
    for d in delitos:
        cod = codigos.get(d, "")
        prefijo = f"{cod} - " if cod else ""
        sufijo = "" if tiene_victimas(d) else " (sin víctimas)"
        label = f"{prefijo}{d}{sufijo}"
        opciones.append({"label": label, "value": d})
    return opciones
