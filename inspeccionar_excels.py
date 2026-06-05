"""Test: el 'Detalle por delito' departamental respeta el filtro de categoria.

Los imports van DENTRO del try para capturar cualquier error en el archivo.
"""

import os

SALIDA = "inspeccion_resultado.txt"
_buffer = []


def out(linea=""):
    _buffer.append(str(linea))


def main():
    import importlib
    import data.data_processor_deptos as DP
    importlib.reload(DP)
    import callbacks_deptos.utils as U
    importlib.reload(U)
    from config import CATEGORIAS_DELITOS

    out("Imports OK")
    df = DP.load_dataframe_deptos()
    df_mza = df[df["provincia"] == "Mendoza"]
    out(f"Mendoza: {len(df_mza)} filas, {df_mza['delito'].nunique()} delitos en total")
    out("")

    for cat in ["Violencias", "Robos", "Muertes Violentas", "Todas"]:
        sel = U.filtrar_df(df_mza, cat, "Todos")
        delitos = sorted(sel["delito"].unique().tolist())
        if cat != "Todas":
            esperados = set(CATEGORIAS_DELITOS.get(cat, []))
            fuera = [d for d in delitos if d not in esperados]
            out(f"[{cat}] -> {len(delitos)} delitos")
            out(f"   {delitos}")
            out(f"   fuera de la categoria: {fuera if fuera else 'ninguno'}")
        else:
            out(f"[Todas] -> {len(delitos)} delitos (deberia ser muchos)")
        out("")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        out(f"[ERROR] {e}")
        out(traceback.format_exc())

    texto = "\n".join(_buffer)
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write(texto)
    print(texto)
    print(f"\n[OK] Guardado en: {os.path.abspath(SALIDA)}")
