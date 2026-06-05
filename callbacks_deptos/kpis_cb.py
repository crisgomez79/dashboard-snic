"""Callbacks de KPIs departamentales: calculo de indicadores, ranking, semaforo."""

import numpy as np
import pandas as pd
from dash import callback, Input, Output
from config_deptos import COLORES, DEFAULTS, formato_ar
from callbacks_deptos.utils import (
    filtrar_df, excluir_subcodigos, agregar_por_departamento,
    normalizar_deptos, filtrar_por_deptos,
)


def registrar_callbacks_kpis_deptos(app, df):
    """Registra los callbacks de KPIs departamentales."""

    @app.callback(
        [
            Output("dep-kpi-depto-valor", "children"),
            Output("dep-kpi-depto-variacion", "children"),
            Output("dep-kpi-depto-semaforo", "className"),
            Output("dep-kpi-provincia-valor", "children"),
            Output("dep-kpi-provincia-variacion", "children"),
            Output("dep-kpi-provincia-semaforo", "className"),
            Output("dep-kpi-ranking-valor", "children"),
            Output("dep-kpi-ranking-variacion", "children"),
            Output("dep-kpi-ranking-semaforo", "className"),
            Output("dep-kpi-variacion-valor", "children"),
            Output("dep-kpi-variacion-detalle", "children"),
            Output("dep-kpi-variacion-semaforo", "className"),
            Output("dep-kpi-depto-titulo", "children"),
            Output("dep-kpi-provincia-titulo", "children"),
            Output("dep-kpi-ranking-titulo", "children"),
        ],
        [
            Input("dep-filtro-metrica", "value"),
            Input("dep-filtro-valor", "value"),
            Input("dep-filtro-categoria", "value"),
            Input("dep-filtro-delito", "value"),
            Input("dep-filtro-provincia", "value"),
            Input("dep-filtro-departamento", "value"),
            Input("dep-filtro-anio-inicio", "value"),
            Input("dep-filtro-anio-fin", "value"),
        ],
    )
    def actualizar_kpis(metrica, valor, categoria, delito, provincia,
                        departamento, anio_inicio, anio_fin):
        """Calcula y actualiza los 4 KPIs departamentales."""
        # Determinar columna de datos
        if valor == "tasa":
            col = f"tasa_{metrica}"
        else:
            col = metrica

        provincia = provincia if provincia else DEFAULTS["provincia"]
        deptos_list, es_todos = normalizar_deptos(departamento)

        # Filtrar por provincia
        df_prov = df[df["provincia"] == provincia]

        # Filtrar por delito/categoria
        df_filtrado = filtrar_df(df_prov, categoria, delito)

        anio_fin = anio_fin if anio_fin else df["anio"].max()
        anio_inicio = anio_inicio if anio_inicio else anio_fin

        # Primer anio disponible en los datos
        anio_min_datos = df["anio"].min()

        # Filtrar por rango de anios
        df_periodo = df_filtrado[
            (df_filtrado["anio"] >= anio_inicio) & (df_filtrado["anio"] <= anio_fin)
        ]

        # Periodo anterior (mismo rango de duracion, inmediatamente antes)
        duracion = anio_fin - anio_inicio + 1
        hay_periodo_anterior = (anio_inicio - duracion) >= anio_min_datos
        df_periodo_ant = df_filtrado[
            (df_filtrado["anio"] >= anio_inicio - duracion)
            & (df_filtrado["anio"] < anio_inicio)
        ]

        # Si la metrica es victimas y la columna tiene NaN, manejar
        if metrica == "victimas":
            df_periodo = df_periodo.dropna(subset=[col]) if col in df_periodo.columns else df_periodo
            df_periodo_ant = df_periodo_ant.dropna(subset=[col]) if col in df_periodo_ant.columns else df_periodo_ant

        # Agregar por departamento
        agg = agregar_por_departamento(df_periodo, col, valor)
        agg_ant = agregar_por_departamento(df_periodo_ant, col, valor)

        # --- KPI 1: Departamento(s) seleccionado(s) (o todos) ---
        if es_todos:
            val_depto = _valor_provincia(df_periodo, col, valor)
            val_depto_ant = _valor_provincia(df_periodo_ant, col, valor)
        else:
            # Filtrar por los departamentos seleccionados y calcular valor combinado
            df_sel = filtrar_por_deptos(df_periodo, deptos_list, False)
            df_sel_ant = filtrar_por_deptos(df_periodo_ant, deptos_list, False)
            val_depto = _valor_provincia(df_sel, col, valor)
            val_depto_ant = _valor_provincia(df_sel_ant, col, valor)

        if val_depto_ant > 0 and hay_periodo_anterior:
            var_depto = ((val_depto - val_depto_ant) / val_depto_ant) * 100
        else:
            var_depto = None

        es_rango = anio_inicio != anio_fin
        prefijo_tasa = "Tasa prom. " if es_rango and valor == "tasa" else ""
        depto_texto = _formatear_valor(val_depto, valor, es_rango)
        if not es_rango:
            depto_var_texto = (
                f"{formato_ar(var_depto, 1, signo=True)}% vs {anio_fin - 1}"
                if var_depto is not None else ""
            )
        elif hay_periodo_anterior and var_depto is not None:
            depto_var_texto = f"{prefijo_tasa}{formato_ar(var_depto, 1, signo=True)}% vs periodo anterior"
        else:
            depto_var_texto = "Sin datos para comparar"

        # --- KPI 2: Total Provincia (referencia) ---
        val_prov = _valor_provincia(df_periodo, col, valor)
        val_prov_ant = _valor_provincia(df_periodo_ant, col, valor)

        if val_prov_ant > 0 and hay_periodo_anterior:
            var_prov = ((val_prov - val_prov_ant) / val_prov_ant) * 100
        else:
            var_prov = None

        prov_texto = _formatear_valor(val_prov, valor, es_rango)
        if not es_rango:
            prov_var_texto = (
                f"{formato_ar(var_prov, 1, signo=True)}% vs {anio_fin - 1}"
                if var_prov is not None else ""
            )
        elif hay_periodo_anterior and var_prov is not None:
            prov_var_texto = f"{prefijo_tasa}{formato_ar(var_prov, 1, signo=True)}% vs periodo anterior"
        else:
            prov_var_texto = "Sin datos para comparar"

        # --- KPI 3: Ranking del departamento dentro de la provincia ---
        if es_todos or len(deptos_list) > 1:
            ranking = "—"
            total_deptos = len(agg)
        elif len(deptos_list) == 1 and len(agg) > 0:
            depto_unico = deptos_list[0]
            agg_sorted = agg.sort_values(col, ascending=False).reset_index(drop=True)
            ranking_idx = agg_sorted.index[
                agg_sorted["departamento_upper"].isin(
                    agg_sorted.loc[agg_sorted["departamento"] == depto_unico, "departamento_upper"]
                )
            ] if "departamento" in agg_sorted.columns else pd.Index([])
            if len(ranking_idx) > 0:
                ranking = ranking_idx[0] + 1
            else:
                ranking = "—"
            total_deptos = len(agg_sorted)
        else:
            ranking = "—"
            total_deptos = 0

        ranking_texto = f"{ranking}°" if isinstance(ranking, int) else "—"
        ranking_var_texto = f"de {total_deptos} departamentos" if total_deptos > 0 else ""

        # --- KPI 4: Variacion interanual (ultimo anio vs anio anterior) ---
        if es_todos:
            label_depto = "Todos los deptos."
        elif len(deptos_list) == 1:
            label_depto = deptos_list[0]
        else:
            label_depto = f"{len(deptos_list)} deptos."

        df_ultimo = df_filtrado[df_filtrado["anio"] == anio_fin]
        df_anio_prev = df_filtrado[df_filtrado["anio"] == anio_fin - 1]

        if metrica == "victimas":
            df_ultimo = df_ultimo.dropna(subset=[col]) if col in df_ultimo.columns else df_ultimo
            df_anio_prev = df_anio_prev.dropna(subset=[col]) if col in df_anio_prev.columns else df_anio_prev

        df_ult_sel = filtrar_por_deptos(df_ultimo, deptos_list, es_todos)
        df_prev_sel = filtrar_por_deptos(df_anio_prev, deptos_list, es_todos)
        val_ult = _valor_provincia(df_ult_sel, col, valor)
        val_prev = _valor_provincia(df_prev_sel, col, valor)

        if val_prev > 0 and (anio_fin - 1) >= anio_min_datos:
            var_interanual = ((val_ult - val_prev) / val_prev) * 100
            variacion_texto = f"{formato_ar(var_interanual, 1, signo=True)}%"
        else:
            var_interanual = None
            variacion_texto = "—"

        variacion_detalle = f"{label_depto} {anio_fin} vs {anio_fin - 1}"

        # --- Semaforos ---
        # Comparar departamento(s) vs promedio provincial
        if es_todos or len(deptos_list) > 1:
            ratio = 1.0
        elif valor == "tasa":
            prom_prov = agg[col].mean() if len(agg) > 0 else 0
            ratio = val_depto / prom_prov if prom_prov > 0 else 1.0
        else:
            agg_tasas = agregar_por_departamento(df_periodo, f"tasa_{metrica}", "tasa")
            prom_tasa_prov = agg_tasas[f"tasa_{metrica}"].mean() if len(agg_tasas) > 0 else 0
            if prom_tasa_prov > 0:
                df_sel_tasas = filtrar_por_deptos(df_periodo, deptos_list, False)
                tasa_depto = _valor_provincia(df_sel_tasas, f"tasa_{metrica}", "tasa")
                ratio = tasa_depto / prom_tasa_prov
            else:
                ratio = 1.0

        if ratio < 0.9:
            sem_depto = "kpi-semaforo semaforo-verde"
        elif ratio <= 1.1:
            sem_depto = "kpi-semaforo semaforo-amarillo"
        else:
            sem_depto = "kpi-semaforo semaforo-rojo"

        sem_prov = "kpi-semaforo"  # neutro

        # Semaforo ranking
        if isinstance(ranking, int) and total_deptos > 0:
            tercio = total_deptos / 3
            if ranking <= tercio:
                sem_ranking = "kpi-semaforo semaforo-rojo"
            elif ranking <= 2 * tercio:
                sem_ranking = "kpi-semaforo semaforo-amarillo"
            else:
                sem_ranking = "kpi-semaforo semaforo-verde"
        else:
            sem_ranking = "kpi-semaforo"

        # Semaforo variacion (usa la variacion interanual del KPI 4)
        if var_interanual is None:
            sem_variacion = "kpi-semaforo"
        elif var_interanual < -2:
            sem_variacion = "kpi-semaforo semaforo-verde"
        elif var_interanual <= 2:
            sem_variacion = "kpi-semaforo semaforo-amarillo"
        else:
            sem_variacion = "kpi-semaforo semaforo-rojo"

        # Titulos dinamicos
        if es_todos:
            titulo_depto = "TODOS LOS DEPTOS."
        elif len(deptos_list) == 1:
            titulo_depto = deptos_list[0].upper()
        else:
            titulo_depto = f"{len(deptos_list)} DEPARTAMENTOS"
        titulo_prov = provincia.upper()
        if es_todos or len(deptos_list) != 1:
            titulo_ranking = "RANKING"
        else:
            titulo_ranking = f"RANKING {deptos_list[0].upper()}"

        return (
            depto_texto, depto_var_texto, sem_depto,
            prov_texto, prov_var_texto, sem_prov,
            ranking_texto, ranking_var_texto, sem_ranking,
            variacion_texto, variacion_detalle, sem_variacion,
            titulo_depto, titulo_prov, titulo_ranking,
        )


def _valor_provincia(df_periodo, col, valor):
    """Calcula el valor agregado de toda la provincia (todos los departamentos)."""
    if len(df_periodo) == 0:
        return 0
    if valor == "tasa":
        # Sumar por anio (todos los deptos), luego promediar entre anios
        por_anio = df_periodo.groupby("anio")[col].sum().reset_index()
        return por_anio[col].mean() if len(por_anio) > 0 else 0
    else:
        return df_periodo[col].sum()


def _formatear_valor(valor, tipo_valor, es_rango=False):
    """Formatea un valor numerico segun el tipo (formato argentino)."""
    if valor is None or (isinstance(valor, float) and np.isnan(valor)):
        return "—"
    if tipo_valor == "tasa":
        num = formato_ar(valor, 2)
        if es_rango:
            return f"Prom. {num}"
        return num
    return formato_ar(valor, 0)
