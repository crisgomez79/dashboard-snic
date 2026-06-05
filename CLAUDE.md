# Dashboard SNIC - Contexto del Proyecto

## Descripcion General
Dashboard interactivo de estadisticas criminales provinciales basado en datos del **SNIC** (Sistema Nacional de Informacion Criminal). Desarrollado para el **Observatorio Provincial de Seguridad Ciudadana** del Ministerio de Seguridad y Justicia de la Provincia de **Mendoza**, Argentina.

Permite analizar y comparar tasas delictivas entre provincias argentinas, con foco en Mendoza vs promedio nacional.

## Stack Tecnologico
- **Python** (venv local en `venv/`)
- **Dash 4.0** + **Dash Bootstrap Components 2.0** (tema FLATLY)
- **Plotly 6.5** para graficos interactivos
- **Pandas 3.0** + **NumPy 2.4** para procesamiento de datos
- **openpyxl** para lectura de Excel, **xlsxwriter** para exportacion
- Servidor local en `http://localhost:8050`

## Estructura del Proyecto
```
dashboard_snic/
├── app.py                  # Punto de entrada principal (Dash app)
├── config.py               # Configuracion central: colores, provincias, categorias, constantes
├── start.bat               # Script de inicio Windows (activa venv + lanza app)
├── requirements.txt        # Dependencias Python
├── data/
│   ├── data_processor.py   # Carga y procesamiento de datos (Excel -> DataFrame)
│   ├── snic_pcias_ años_2000_2024.xlsx  # Datos provinciales (fuente principal)
│   └── tasa_total_pais.xlsx             # Datos nacionales (3 hojas: tasas generales, cantidades, tasas por delito)
├── layouts/
│   ├── header.py           # Navbar institucional
│   ├── filtros.py          # Panel de filtros (metrica, valor, categoria, delito, provincia, años)
│   ├── kpis.py             # 4 tarjetas KPI (Mendoza, Total Pais, Ranking, Variacion interanual)
│   ├── graficos.py         # Contenedores de graficos (mapa, evolucion, comparativa, top delitos, genero, variacion, radar)
│   ├── tabla.py            # Tabla detallada con exportacion HTML/Excel
│   └── mapa.py             # Helpers GeoJSON para mapa coropletico
├── callbacks/
│   ├── filtros_cb.py       # Callbacks de filtros (cascada categoria->delito)
│   ├── kpis_cb.py          # Callbacks de KPIs
│   ├── graficos_cb.py      # Callbacks de graficos
│   ├── tabla_cb.py         # Callbacks de tabla y exportacion Excel
│   ├── export_html_cb.py   # Callback de exportacion HTML
│   └── utils.py            # Utilidades compartidas de callbacks
├── assets/
│   └── custom.css          # Estilos CSS personalizados
└── venv/                   # Entorno virtual Python (no editar)
```

## Arquitectura de la App
- **Carga de datos**: Se ejecuta una sola vez al inicio en `app.py`. Carga `DF` (provincial) y `DF_NACIONAL` (nacional).
- **Layout**: Compuesto modularmente desde `layouts/`. Cada seccion es una funcion `crear_*()`.
- **Callbacks**: Registrados en `app.py` via funciones `registrar_callbacks_*()`. Patron: filtros globales alimentan KPIs, graficos y tabla.
- **Configuracion**: Centralizada en `config.py` (colores, provincias con poblacion, categorias de delitos, defaults de filtros, URLs de dashboards).
- **Helpers compartidos**: `callbacks/utils.py` contiene funciones reutilizables (`filtrar_df`, `excluir_subcodigos`, `agregar_por_provincia`, `obtener_serie_nacional`, `obtener_delitos_nacional`, etc.).

## Datos
- **DataFrame principal (`DF`)**: columnas `provincia`, `anio`, `delito`, `categoria`, `hechos`, `victimas`, `poblacion`, `tasa_hechos`, `tasa_victimas`, `tiene_victimas`, `victimas_masc`, `victimas_fem`, `victimas_sd`, `cod_delito`.
- **DataFrame nacional (`DF_NACIONAL`)**: columnas `delito`, `anio`, `hechos`, `victimas`, `tasa_hechos`, `tasa_victimas`, `categoria`. Fila especial `delito="__TOTAL__"` para tasas generales.
- Si el Excel no existe, se generan **datos de demostracion** sinteticos.
- Tasas expresadas cada **100.000 habitantes** (`FACTOR_TASA`).
- **Principio de datos**: las tasas se toman TAL CUAL vienen del Excel del Ministerio de la Nacion. Si el Excel no trae una tasa, queda `NaN` y no se muestra — **NUNCA se fabrican tasas** con poblacion estimada. El dashboard es un espejo fiel de los datos oficiales publicados.

## Filtros Disponibles (IDs Dash)
- `filtro-metrica`: hechos / victimas
- `filtro-valor`: tasa (c/100k) / cantidad
- `filtro-categoria`: categorias de delitos o "Todas"
- `filtro-delito`: delito especifico o "Todos"
- `filtro-provincia`: provincia principal (default: Mendoza) o "Total Pais"
- `filtro-comparar`: multi-select de provincias para comparacion
- `filtro-anio-inicio` / `filtro-anio-fin`: rango de años

## Graficos (IDs Dash)
- `grafico-mapa`: Mapa coropletico de Argentina
- `grafico-evolucion`: Serie temporal
- `grafico-comparativa`: Barras comparativas entre provincias
- `grafico-top-delitos`: Top 10 delitos (con selector Top10/Todos)
- `grafico-genero`: Victimas por genero
- `grafico-variacion`: Variacion interanual
- `grafico-radar`: Perfil delictivo Mendoza vs Nacional

## Convenciones
- **Provincia destacada**: Configurable via `PROVINCIA_PRINCIPAL` en `config.py` (default: "Mendoza")
- **Formato numerico argentino**: punto=miles, coma=decimales (funcion `formato_ar()` + `separators=SEP_AR` en graficos Plotly)
- **Colores institucionales**: definidos en `config.py` (`COLORES`) y `assets/custom.css` (variables CSS)
- **Idioma**: interfaz y codigo en español
- **URLs centralizadas**: `DASHBOARD_DEPTOS_URL` y `PORT_DEPTOS` en `config.py` — no hardcodear URLs de dashboards en otros archivos
- **Imports limpios**: todos los imports de `dash` (incluyendo `no_update`) van al top-level del archivo, nunca dentro de funciones
- **Sin sys.path hacks**: los data processors importan `config` directamente (funciona porque `app.py` se ejecuta desde el root del proyecto)
- **No fabricar datos**: si el Excel no trae un dato (tasa, cantidad, etc.), no se calcula con valores estimados. Se deja `NaN` o no se muestra. Solo los datos demo sinteticos calculan tasas propias

## Comandos Utiles
```bash
# Iniciar (Windows)
start.bat

# Iniciar manual
python app.py

# Instalar dependencias
pip install -r requirements.txt

# Crear entorno virtual
python -m venv venv
venv\Scripts\activate
```
