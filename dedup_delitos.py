"""Deduplicacion padre/hijo de delitos SNIC — FUENTE UNICA DE VERDAD.

Ambos dashboards (provincial en `callbacks/` y departamental en `callbacks_deptos/`)
importan estas funciones para aplicar EXACTAMENTE la misma regla de agregacion
padre/hijo. Antes vivian duplicadas en cada `utils.py` y se desincronizaron
(el provincial se refactorizo, el departamental quedo con la version vieja),
lo que provocaba subconteo en unas vistas y doble conteo en otras. Este modulo
existe para que eso NO vuelva a pasar: una sola definicion, los dos la heredan.

Las tasas se toman tal cual del Excel oficial; aca solo se decide QUE filas
entran en cada agregacion, para no contar doble ni hacer desaparecer categorias
armadas con sub-codigos.

Importa `config` directo (funciona porque las apps se ejecutan desde el root del
proyecto), siguiendo la convencion del resto de los procesadores de datos.
"""

from config import CATEGORIAS_DELITOS, PADRES_DESAGREGADOS


def excluir_hijos_redundantes(df):
    """Excluye una fila HIJA (código con '_') SOLO si su PADRE está presente
    en el mismo DataFrame.

    Esta es la regla que permite comparar "lo que se pueda según el año" sin
    duplicar nunca el dato:

    - 'Todos' o una categoría que contiene al padre → el padre tapa a sus hijos
      y queda el TOTAL CONSOLIDADO (disponible en todos los años, incluso antes
      de que el SNIC desagregara ese código).
    - Una categoría armada con sub-códigos cuyo padre NO está en la selección
      (ej: Estafas y delitos informáticos = 21_3/21_4/21_6, sin el padre 21) → se conservan los
      hijos y se suman (se muestran sólo en los años donde existen).

    Usa el CÓDIGO, no el nombre, para resolver padres e hijos que se llaman
    igual (ej: cod 21 y 21_7, ambos "Otros delitos contra la propiedad").
    """
    if "cod_delito" not in df.columns:
        return df
    cods_presentes = set(df["cod_delito"].astype(str))

    def es_hijo_redundante(cod):
        cod = str(cod)
        if "_" not in cod:
            return False
        return cod.split("_")[0] in cods_presentes

    return df[~df["cod_delito"].astype(str).map(es_hijo_redundante)]


# Alias retrocompatible: para "Todos" (todos los padres presentes) se comporta
# igual que la versión vieja (borra todos los hijos), pero ahora es consciente
# de qué padres están presentes.
def excluir_subcodigos(df):
    """Alias de excluir_hijos_redundantes (ver su docstring)."""
    return excluir_hijos_redundantes(df)


def excluir_padres_split(df):
    """Quita los códigos PADRE 'desagregados' (config.PADRES_DESAGREGADOS) cuando
    se agrega POR CATEGORÍA.

    Esos padres (ej: 21, 14) tienen sus hijos repartidos en varias categorías
    (Estafas y delitos informáticos / Trata por un lado, Otros por otro). Si dejáramos
    el padre consolidado, la categoría 'Otros' se solaparía con esas. Al
    quitarlo, sobreviven sus hijos residuales (que se muestran en los años donde
    existen). En la vista 'Todos' NO se llama a esta función: ahí el padre SÍ se
    usa para el total país consolidado de todos los años.
    """
    if "cod_delito" not in df.columns:
        return df
    return df[~df["cod_delito"].astype(str).isin(PADRES_DESAGREGADOS)]


def filtrar_df(df, categoria, delito):
    """Filtra el DataFrame por categoría y delito.

    Primero acota (por delito o por categoría) y RECIÉN DESPUÉS deduplica
    padre/hijo, para que cada categoría se agregue al nivel que corresponde
    (padre consolidado o suma de hijos) sin contar doble.
    """
    if delito and delito != "Todos":
        delito_limpio = delito.replace(" (sin víctimas)", "")
        return excluir_hijos_redundantes(df[df["delito"] == delito_limpio])
    if categoria and categoria != "Todas":
        delitos_cat = CATEGORIAS_DELITOS.get(categoria, [])
        sel = excluir_padres_split(df[df["delito"].isin(delitos_cat)])
        return excluir_hijos_redundantes(sel)
    return excluir_hijos_redundantes(df)
