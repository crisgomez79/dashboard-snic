"""Tarjetas KPI del dashboard departamental."""

import dash_bootstrap_components as dbc
from dash import html


def crear_kpis_deptos():
    """Crea las 4 tarjetas KPI para el dashboard departamental."""
    return dbc.Row(
        [
            dbc.Col(_tarjeta_kpi(
                id_valor="dep-kpi-depto-valor",
                id_variacion="dep-kpi-depto-variacion",
                id_semaforo="dep-kpi-depto-semaforo",
                titulo="DEPARTAMENTO",
                id_titulo="dep-kpi-depto-titulo",
            ), xs=12, sm=6, lg=3, className="mb-3"),

            dbc.Col(_tarjeta_kpi(
                id_valor="dep-kpi-provincia-valor",
                id_variacion="dep-kpi-provincia-variacion",
                id_semaforo="dep-kpi-provincia-semaforo",
                titulo="PROVINCIA",
                id_titulo="dep-kpi-provincia-titulo",
            ), xs=12, sm=6, lg=3, className="mb-3"),

            dbc.Col(_tarjeta_kpi(
                id_valor="dep-kpi-ranking-valor",
                id_variacion="dep-kpi-ranking-variacion",
                id_semaforo="dep-kpi-ranking-semaforo",
                titulo="RANKING EN PROVINCIA",
                id_titulo="dep-kpi-ranking-titulo",
            ), xs=12, sm=6, lg=3, className="mb-3"),

            dbc.Col(_tarjeta_kpi(
                id_valor="dep-kpi-variacion-valor",
                id_variacion="dep-kpi-variacion-detalle",
                id_semaforo="dep-kpi-variacion-semaforo",
                titulo="VARIACION INTERANUAL",
            ), xs=12, sm=6, lg=3, className="mb-3"),
        ],
        className="mb-3",
    )


def _tarjeta_kpi(id_valor, id_variacion, id_semaforo, titulo, id_titulo=None):
    """Crea una tarjeta KPI individual."""
    return dbc.Card(
        dbc.CardBody(
            [
                html.Div(
                    id=id_semaforo,
                    className="kpi-semaforo",
                ),
                html.H6(titulo, id=id_titulo, className="kpi-titulo") if id_titulo
                else html.H6(titulo, className="kpi-titulo"),
                html.H3(
                    "—",
                    id=id_valor,
                    className="kpi-valor",
                ),
                html.P(
                    "",
                    id=id_variacion,
                    className="kpi-variacion",
                ),
            ],
            className="text-center kpi-body",
        ),
        className="kpi-card h-100",
    )
