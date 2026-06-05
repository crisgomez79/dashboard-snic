"""Header institucional del dashboard."""

import dash_bootstrap_components as dbc
from dash import html, dcc
from config import DASHBOARD_DEPTOS_URL


def crear_header(fecha_actualizacion=""):
    """Crea el header institucional del dashboard."""
    return html.Div([
        dbc.Navbar(
            dbc.Container(
                [
                    dbc.Row(
                        [
                            dbc.Col(
                                html.Div(
                                    [
                                        html.H1(
                                            "Dashboard SNIC",
                                            className="header-titulo mb-0",
                                        ),
                                        html.P(
                                            "Observatorio Provincial de Seguridad Ciudadana - Ministerio de Seguridad y Justicia - Provincia de Mendoza",
                                            className="header-subtitulo mb-0",
                                        ),
                                    ],
                                ),
                                width="auto",
                            ),
                            dbc.Col(
                                html.Div(
                                    [
                                        html.Div(
                                            [
                                                dbc.Button(
                                                    "Exportar HTML",
                                                    id="btn-export-html",
                                                    color="light",
                                                    size="sm",
                                                    className="me-2",
                                                ),
                                                dcc.Download(id="download-html"),
                                                dbc.Button(
                                                    "Exportar Excel",
                                                    id="btn-export-excel",
                                                    color="light",
                                                    size="sm",
                                                    className="me-2",
                                                ),
                                                dcc.Download(id="download-excel"),
                                                html.A(
                                                    dbc.Button(
                                                        "Ver Departamentos",
                                                        color="warning",
                                                        size="sm",
                                                    ),
                                                    id="link-departamentos",
                                                    href=DASHBOARD_DEPTOS_URL,
                                                    target="_blank",
                                                ),
                                            ],
                                            className="mb-1",
                                        ),
                                        html.Div(
                                            [
                                                html.Span(
                                                    "Análisis Provincial | Mendoza vs Argentina",
                                                    className="header-descripcion",
                                                ),
                                                html.Span(" | ", className="header-fecha"),
                                                html.Small(
                                                    f"Última actualización: {fecha_actualizacion}",
                                                    id="fecha-actualizacion",
                                                    className="header-fecha",
                                                ),
                                            ],
                                        ),
                                    ],
                                    className="text-end",
                                ),
                                width="auto",
                                className="ms-auto",
                            ),
                        ],
                        align="center",
                        className="w-100",
                    ),
                ],
                fluid=True,
            ),
            color="primary",
            dark=True,
            className="mb-3 header-navbar",
        ),
    ])
