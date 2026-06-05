"""Contenedores de graficos del dashboard departamental."""

import dash_bootstrap_components as dbc
from dash import html, dcc


def crear_graficos_deptos():
    """Crea todos los contenedores de graficos departamentales."""
    return html.Div([
        # Fila 1: Mapa de departamentos + Evolucion temporal
        _fila_mapa_evolucion(),
        # Fila 2: Comparativa departamental (ancho completo)
        _fila_comparativa(),
        # Fila 3: Top delitos + Genero
        _fila_top_genero(),
        # Fila 4: Variacion interanual + Perfil delictivo
        _fila_variacion_perfil(),
    ])


def _fila_mapa_evolucion():
    """Fila 1: Mapa de departamentos + Evolucion temporal."""
    return dbc.Row(
        [
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        html.H5("Mapa por Departamento", className="grafico-titulo"),
                        html.Div(id="dep-aviso-mapa"),
                        dcc.Graph(
                            id="dep-grafico-mapa",
                            config={"displayModeBar": True, "toImageButtonOptions": {
                                "format": "png", "width": 800, "height": 600,
                            }},
                            style={"height": "500px"},
                        ),
                    ]),
                    className="grafico-card",
                ),
                xs=12, lg=6,
                className="mb-3",
            ),
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        html.H5("Evolucion Temporal: Departamento vs Provincia",
                                id="dep-titulo-evolucion",
                                className="grafico-titulo"),
                        dcc.Graph(
                            id="dep-grafico-evolucion",
                            config={"displayModeBar": True, "toImageButtonOptions": {
                                "format": "png", "width": 800, "height": 600,
                            }},
                            style={"height": "500px"},
                        ),
                    ]),
                    className="grafico-card",
                ),
                xs=12, lg=6,
                className="mb-3",
            ),
        ],
    )


def _fila_comparativa():
    """Fila 2: Comparativa departamental (ancho completo)."""
    return dbc.Row(
        dbc.Col(
            dbc.Card(
                dbc.CardBody([
                    html.H5("Comparativa Departamental",
                            id="dep-titulo-comparativa",
                            className="grafico-titulo"),
                    dcc.Graph(
                        id="dep-grafico-comparativa",
                        config={"displayModeBar": True, "toImageButtonOptions": {
                            "format": "png", "width": 1200, "height": 600,
                        }},
                        style={"height": "600px"},
                    ),
                ]),
                className="grafico-card",
            ),
            xs=12,
            className="mb-3",
        ),
    )


def _fila_top_genero():
    """Fila 3: Top 10 delitos + Victimas por genero."""
    return dbc.Row(
        [
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col(
                                html.H5(id="dep-titulo-top-delitos", className="grafico-titulo"),
                                width="auto",
                            ),
                            dbc.Col(
                                dbc.RadioItems(
                                    id="dep-selector-top-delitos",
                                    options=[
                                        {"label": "Top 10", "value": 10},
                                        {"label": "Todos", "value": 0},
                                    ],
                                    value=10,
                                    inline=True,
                                    className="filtro-radio ms-3",
                                ),
                                width="auto",
                                className="d-flex align-items-center",
                            ),
                        ], align="center", className="mb-2"),
                        dcc.Graph(
                            id="dep-grafico-top-delitos",
                            config={"displayModeBar": True},
                            style={"height": "450px"},
                        ),
                    ]),
                    className="grafico-card",
                ),
                xs=12, lg=7,
                className="mb-3",
            ),
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        html.H5("Victimas por Genero", className="grafico-titulo"),
                        dcc.Graph(
                            id="dep-grafico-genero",
                            config={"displayModeBar": True},
                            style={"height": "450px"},
                        ),
                    ]),
                    className="grafico-card",
                ),
                xs=12, lg=5,
                className="mb-3",
            ),
        ],
    )


def _fila_variacion_perfil():
    """Fila 4: Variacion interanual + Perfil delictivo (depto vs provincia)."""
    return dbc.Row(
        [
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        html.H5("Variacion Interanual", className="grafico-titulo"),
                        dcc.Graph(
                            id="dep-grafico-variacion",
                            config={"displayModeBar": True},
                            style={"height": "450px"},
                        ),
                    ]),
                    className="grafico-card",
                ),
                xs=12, lg=6,
                className="mb-3",
            ),
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        html.H5("Perfil Delictivo: Departamento vs Provincia",
                                id="dep-titulo-perfil-delictivo",
                                className="grafico-titulo"),
                        dcc.Graph(
                            id="dep-grafico-perfil",
                            config={"displayModeBar": True},
                            style={"height": "450px"},
                        ),
                    ]),
                    className="grafico-card",
                ),
                xs=12, lg=6,
                className="mb-3",
            ),
        ],
    )
