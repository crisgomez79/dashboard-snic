"""Callbacks de filtros departamentales: cascading provincia -> departamento y categoria -> delito."""

from dash import callback, Input, Output
from config import CATEGORIAS_DELITOS, DELITOS_CON_VICTIMAS


def registrar_callbacks_filtros_deptos(app, df, codigos_delitos=None):
    """Registra los callbacks de filtros departamentales."""
    codigos = codigos_delitos or {}

    @app.callback(
        [Output("dep-filtro-departamento", "options"),
         Output("dep-filtro-departamento", "value")],
        [Input("dep-filtro-provincia", "value")],
    )
    def actualizar_dropdown_departamentos(provincia):
        """Filtra el dropdown de departamentos segun la provincia seleccionada."""
        if not provincia:
            return [], []

        deptos = sorted(
            df.loc[df["provincia"] == provincia, "departamento"]
            .unique()
            .tolist()
        )
        opciones = [{"label": d, "value": d} for d in deptos]

        return opciones, []

    @app.callback(
        [Output("dep-filtro-delito", "options"),
         Output("dep-filtro-delito", "value")],
        [Input("dep-filtro-categoria", "value")],
    )
    def actualizar_dropdown_delitos(categoria):
        """Filtra el dropdown de delitos segun la categoria seleccionada."""
        if not categoria or categoria == "Todas":
            delitos = sorted(df["delito"].unique().tolist())
        else:
            delitos_cat = CATEGORIAS_DELITOS.get(categoria, [])
            delitos = [d for d in delitos_cat if d in df["delito"].unique()]

        opciones = [{"label": "Todos", "value": "Todos"}]
        for d in delitos:
            cod = codigos.get(d, "")
            prefijo = f"{cod} - " if cod else ""
            if d in DELITOS_CON_VICTIMAS:
                label = f"{prefijo}{d}"
            else:
                label = f"{prefijo}{d} (sin victimas)"
            opciones.append({"label": label, "value": d})

        return opciones, "Todos"
