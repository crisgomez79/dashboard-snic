# Dashboard SNIC - Observatorio Provincial de Seguridad Ciudadana

Analisis Provincial | Mendoza vs Argentina

Ministerio de Seguridad y Justicia - Provincia de Mendoza

---

## Descripcion General

Dashboard interactivo que visualiza datos del Sistema Nacional de Informacion Criminal (SNIC).
Permite analizar estadisticas delictivas de las 24 provincias argentinas con foco en la comparacion
de Mendoza contra el promedio nacional.

**Datos**: Excel SNIC provincial y departamental (2000-2024), 24 provincias, 69 tipos de delitos.

**Acceso**: http://localhost:8050 (provincial) | http://localhost:8051 (departamental)

---

## Filtros

Los filtros controlan todos los graficos, KPIs y la tabla del dashboard de forma simultanea.
Al cambiar cualquier filtro, todo el dashboard se actualiza automaticamente.

### 1. Metrica (Hechos / Victimas)

Cambia **que se mide** en todo el dashboard:

- **Hechos**: cantidad de delitos registrados. Un robo cuenta como 1 hecho,
  sin importar cuantas personas fueron afectadas.
- **Victimas**: cantidad de personas afectadas por los delitos.
  No todos los delitos reportan victimas; los que no tienen datos aparecen con "--" en la tabla.

**Ejemplo**: un robo a 3 personas = 1 hecho, 3 victimas.

**Nota**: al seleccionar "Victimas", los delitos que no reportan este dato se excluyen
automaticamente de los calculos y graficos.

### 2. Valor (Tasa c/100k / Cantidad)

Cambia **como se expresan los numeros**:

- **Tasa (c/100k)**: calcula la tasa cada 100.000 habitantes. Permite comparar provincias
  de forma justa, ya que normaliza la diferencia de poblacion entre ellas.
- **Cantidad**: muestra los numeros absolutos (total de hechos o victimas).

**Ejemplo**: Buenos Aires puede tener 10 veces mas homicidios que Mendoza en cantidad absoluta,
pero al calcular la tasa cada 100.000 habitantes ambas pueden tener un valor similar,
porque Buenos Aires tiene 17 millones de habitantes vs 2 millones de Mendoza.

**Recomendacion de uso**: Tasa es mejor para comparar entre provincias.
Cantidad es util para ver el volumen real de un delito en una provincia especifica.

### 3. Categoria

Agrupa los 69 delitos en 11 categorias tematicas para facilitar el analisis.
Al seleccionar una categoria, el dropdown de **Delito** se actualiza automaticamente
mostrando solo los delitos de ese grupo (filtro en cascada).

- **Todas**: sin filtro, muestra todos los delitos.
- **Muertes Violentas**: homicidios dolosos, tentativa, culposos en transito, culposos por otros hechos, suicidios consu
mados.
- **Violencias**: lesiones dolosas, lesiones culposas (transito y otros), otros delitos contra las personas, amenazas.
- **Delitos Sexuales**: violaciones, tentativa, abuso sexual simple/agravado, ciberdelitos sexuales contra menores, otros contra la integridad sexual.
- **Robos**: robos, tentativas de robo, robos agravados por lesiones/muertes, tentativas agravadas.
- **Hurtos**: hurtos, tentativas de hurto.
- **Estafas y delitos informáticos**: estafas y defraudaciones (no virtuales), estafas virtuales, acceso ilegal a sistemas informaticos.
- **Estupefacientes**: los 10 delitos previstos en la ley 23.737 (produccion, comercializacion, tenencia, contrabando, etc.).
- **Armas y Seguridad Publica**: tenencia ilegal, portacion ilegal, acopio/fabricacion, comercializacion ilegal de armas, explosivos.
- **Explotacion y Trata**: trata de personas simple y agravado.
- **Delitos contra la Administracion y Orden Publico**: delitos contra la administracion publica, poderes publicos, orden publico, seguridad de la nacion, fe publica.
- **Otros**: delitos restantes (contra el honor, estado civil, libertad, extorsiones, secuestros extorsivos, danos, contrabando, fauna, migratorios, etc.).

### 4. Delito

Permite seleccionar un delito especifico para analizar en detalle.
Por defecto esta en "Todos", que muestra la suma de todos los delitos.

- Si hay una **Categoria** seleccionada, el dropdown solo muestra los delitos de esa categoria
  (filtro en cascada).
- Si la Categoria es "Todas", muestra los 69 delitos disponibles.
- Los delitos que no reportan victimas se marcan con "(sin victimas)" para identificar
  cuales no tendran datos al usar la metrica "Victimas".

Cada delito se muestra con su codigo SNIC para facilitar la identificacion
(ej: "1 - Homicidios dolosos", "31 - Suicidios (consumados)").

**Ejemplo de uso**: Categoria "Muertes Violentas" → Delito muestra: Todos, 1 - Homicidios dolosos,
2 - Homicidios dolosos en grado de tentativa, etc. Al elegir uno, todo el dashboard se enfoca
exclusivamente en ese delito.

### 5. Provincia

Selecciona la provincia principal que se analiza en todo el dashboard.
Por defecto es **Mendoza**.

Al cambiar la provincia, se actualizan:

- **KPIs**: muestran los valores de la provincia seleccionada.
- **Top 10 delitos**: muestra los delitos mas frecuentes de esa provincia.
- **Tabla detallada**: filtra los datos por esa provincia.
- **Evolucion temporal**: muestra la linea de esa provincia vs el promedio nacional.
- **Perfil delictivo (radar)**: compara esa provincia contra el promedio nacional.
- **Comparativa provincial**: resalta la provincia seleccionada en rojo.

**Interaccion con el mapa**: tambien se puede seleccionar una provincia haciendo
click directamente sobre ella en el mapa coropletico.

### 6. Comparar con

Permite seleccionar una o mas provincias adicionales para comparar contra la provincia
principal en el grafico de **Evolucion temporal**.

- Dropdown de seleccion multiple (se pueden agregar varias provincias).
- Por defecto esta vacio: solo se muestra la provincia principal y el promedio nacional.
- Al agregar provincias, aparecen como lineas adicionales en el grafico de evolucion.

**Ejemplo de uso**: Provincia "Mendoza" + Comparar con "Cordoba, Santa Fe" → el grafico
de evolucion muestra 4 lineas: Mendoza (roja gruesa), Cordoba, Santa Fe,
y el Promedio Nacional (linea punteada azul).

**Nota**: este filtro solo afecta al grafico de Evolucion temporal, no a los demas componentes.

### 7. Desde / Hasta (Rango de anos)

Controla el **periodo temporal** de todo el dashboard. Se compone de dos dropdowns:

- **Desde**: ano de inicio del periodo (por defecto 2015).
- **Hasta**: ano de fin del periodo (por defecto 2024).

Se puede usar de dos formas:

1. **Ano unico**: Desde 2020, Hasta 2020 → muestra datos solo de ese ano.
2. **Rango de anos**: Desde 2018, Hasta 2022 → muestra datos agregados del periodo 2018-2022.

**Como se agregan los datos en un rango**:

- **Cantidades** (hechos, victimas): se **suman** todos los anos del rango.
  Ejemplo: Desde 2020 Hasta 2022 → suma hechos de 2020 + 2021 + 2022.
- **Tasas** (c/100k): se calcula el **promedio anual** de la tasa en el periodo.
  Ejemplo: Desde 2020 Hasta 2022 → promedio de las tasas de 2020, 2021 y 2022.
  Esto evita que un rango mas largo tenga tasas artificialmente mas altas.

**Componentes afectados**:

- **KPIs**: muestran valores del periodo seleccionado. La variacion compara contra
  un periodo anterior de igual duracion (ej: 2018-2022 se compara con 2013-2017).
  Para un ano unico muestra "vs [ano-1]", para rangos muestra "vs periodo anterior".
- **Mapa coropletico**: muestra el mapa con datos agregados del periodo.
- **Comparativa provincial**: barras con datos agregados del periodo.
- **Top 10 delitos**: los delitos mas frecuentes en el periodo seleccionado.
- **Distribucion por genero**: victimas acumuladas del periodo.
- **Perfil delictivo (radar)**: promedios del periodo por categoria.
- **Tabla detallada**: datos de la provincia seleccionada en el periodo.
- **Evolucion temporal**: muestra lineas desde el ano de inicio hasta el de fin.
- **Variacion interanual**: barras de variacion entre anos del rango seleccionado.

**Ejemplo de uso**: Desde 2015, Hasta 2024 → todo el dashboard muestra 10 anos de datos.
Si se cambia a Desde 2023, Hasta 2023 → solo muestra datos del ano 2023,
y los KPIs comparan contra 2022.

---

## Componentes

### 1. Tarjetas KPI

Cuatro tarjetas en la parte superior que resumen los indicadores principales.
Cada tarjeta tiene un semaforo de color (verde/amarillo/rojo) que indica la situacion.

**Tarjeta 1 - [Provincia seleccionada]** (titulo dinamico):
- Muestra el valor de la metrica seleccionada para la provincia elegida en el filtro.
- Si se elige "Total Pais", muestra el valor a nivel nacional.
- Debajo muestra la variacion porcentual respecto al periodo anterior.
- Semaforo: compara el valor de la provincia contra el Total Pais.
  - Verde: provincia por debajo del 90% del valor nacional (mejor que el promedio).
  - Amarillo: entre 90% y 110% (similar al promedio).
  - Rojo: por encima del 110% (peor que el promedio).

**Tarjeta 2 - TOTAL PAIS**:
- Muestra el valor de referencia a nivel nacional.
- En modo **Tasa**: calcula la tasa nacional real ponderada por poblacion.
  Es decir, suma todos los hechos (o victimas) del pais y divide por la poblacion
  total (46 millones aprox.) multiplicado por 100.000.
  Esto es diferente a promediar las tasas de cada provincia, ya que las provincias
  grandes pesan mas que las chicas.
- En modo **Cantidad**: muestra el promedio de hechos/victimas por provincia.
- Semaforo: neutro (sin color).

**Tarjeta 3 - RANKING [Provincia]**:
- Muestra la posicion de la provincia seleccionada en el ranking nacional
  (de mayor a menor valor de la metrica).
- Si se elige "Total Pais", muestra "--" ya que no aplica ranking.
- Semaforo: posicion 1-8 rojo, 9-16 amarillo, 17-24 verde.

**Tarjeta 4 - VARIACION**:
- Muestra la variacion porcentual de la provincia seleccionada respecto al periodo anterior.
- Para ano unico: compara con el ano anterior (ej: 2023 vs 2022).
- Para rango: compara con un rango de igual duracion inmediatamente anterior
  (ej: 2020-2024 se compara con 2015-2019).
- Semaforo: baja mayor a 2% verde, entre -2% y +2% amarillo, suba mayor a 2% rojo.

### 2. Mapa Coropletico

Mapa de Argentina que muestra las 24 provincias coloreadas segun el valor de la metrica.

- Escala de color: azul claro (valor bajo) a azul oscuro (valor alto).
- Al pasar el cursor sobre una provincia, muestra el nombre y el valor exacto.
- **Click en una provincia**: selecciona esa provincia en el filtro (actualiza todo el dashboard).
- Responde a todos los filtros: metrica, valor, categoria, delito y rango de anos.
- Utiliza GeoJSON de provincias argentinas para el dibujo del mapa.

### 3. Evolucion Temporal

Grafico de lineas que muestra como cambia la metrica a lo largo de los anos.

- **Linea punteada azul**: "Total Pais" (referencia nacional).
  En modo tasa: usa la tasa nacional real ponderada por poblacion (misma formula que la tarjeta KPI 2).
  En modo cantidad: muestra el promedio por provincia.
- **Linea roja gruesa**: provincia seleccionada (o solo Total Pais si se elige "Total Pais").
- **Lineas adicionales**: provincias agregadas en el filtro "Comparar con".
- Eje X: anos del rango seleccionado (formato entero, sin separador de miles).
- Eje Y: valor de la metrica (tasa o cantidad).
- Hover unificado: al pasar el cursor, muestra los valores de todas las lineas en ese ano.

**Ejemplo**: Provincia Mendoza + Comparar con Cordoba → se ven 3 lineas: Mendoza (roja),
Cordoba (azul), y Total Pais (punteada).

### 4. Comparativa Provincial

Grafico de barras horizontales con las 24 provincias ordenadas de menor a mayor valor.

- Cada barra representa una provincia.
- La provincia seleccionada se resalta en rojo; las demas aparecen en gris.
- **Linea vertical punteada**: marca el promedio de todas las provincias.
- Formato de texto: muestra el valor numerico al lado de cada barra.
- El alto del grafico se ajusta automaticamente a la cantidad de provincias.
- Responde a todos los filtros: metrica, valor, categoria, delito y rango de anos.

### 5. Top Delitos

Grafico de barras horizontales que muestra los delitos ordenados por frecuencia.

- **Selector Top 10 / Todos**: permite elegir entre ver solo los 10 delitos mas frecuentes
  o todos los 69 delitos del SNIC.
- **Titulo dinamico**: cambia segun la seleccion. Ejemplo: "Top 10 Delitos — Mendoza"
  o "Todos los Delitos — Total Pais".
- Cada barra muestra el nombre del delito con su **codigo SNIC** al inicio
  (ej: "15 - Robos (excluye los agravados...)", "19 - Hurtos").
- Barras en gris claro: delitos que no reportan victimas (solo se ve si la metrica es victimas).
- Altura del grafico: se ajusta automaticamente. En modo "Todos" es mas alto para
  acomodar las 69 barras sin superposicion.
- Si se selecciona "Total Pais" como provincia, muestra los delitos a nivel nacional.

### 6. Distribucion por Genero

Grafico de dona (pie con agujero central) que muestra la distribucion de victimas
por genero en la provincia y periodo seleccionados.

- **Tres segmentos**: Masculino (azul), Femenino (rojo), Sin dato (gris).
- Centro de la dona: muestra el total de victimas en formato numerico.
- Solo muestra datos de delitos que reportan victimas con desglose de genero.
- Si no hay datos de genero disponibles, muestra "Sin datos de genero" en gris.
- El calculo de "Sin dato" se obtiene como: total victimas - masculino - femenino.
- Responde a los filtros de categoria, delito, provincia y rango de anos.
- Si se selecciona "Total Pais", muestra la distribucion nacional.

### 7. Variacion Interanual

Grafico de barras verticales que muestra el porcentaje de cambio de un ano al siguiente.

- Cada barra representa un ano del rango seleccionado.
- **Barras verdes**: anos con baja (variacion negativa = menor criminalidad).
- **Barras rojas**: anos con suba (variacion positiva = mayor criminalidad).
- Linea horizontal en 0% como referencia.
- Texto sobre cada barra: porcentaje con signo (ej: "+12,3%", "-5,1%").
- El primer ano del rango no tiene barra (no hay ano anterior para comparar).
- Si se selecciona "Total Pais", calcula la variacion a nivel nacional.
- En modo tasa con "Total Pais": usa la tasa nacional real ponderada.
- Eje X con formato entero (sin separador de miles en los anos).

### 8. Perfil Delictivo (Radar)

Grafico radar que compara el perfil delictivo de la provincia seleccionada contra
el promedio nacional, usando las 11 categorias como ejes.

- Cada eje del radar representa una categoria de delitos (nombres abreviados a 15 caracteres).
- **Area roja semitransparente**: provincia seleccionada.
- **Area azul semitransparente**: Total Pais (referencia nacional).
- Los valores estan normalizados al 100% (el maximo entre ambos siempre llega a 100),
  para que se pueda comparar la forma del perfil, no los valores absolutos.
- Al pasar el cursor: muestra la tasa real (sin normalizar) de cada categoria.
- Si se elige "Total Pais" como provincia, solo muestra la linea nacional (no hay comparacion).
- Siempre usa tasa de hechos (no responde al filtro de metrica/valor).
- Responde a los filtros de provincia y rango de anos.

**Uso tipico**: identificar en que categorias la provincia esta por encima o por debajo
del promedio nacional. Si el area roja sobresale del area azul en alguna categoria,
significa que esa provincia tiene una tasa mayor que el promedio del pais en esa categoria.

### 9. Tabla Detallada

Tabla interactiva con los datos numericos detallados por delito.

- Columnas: Delito, Hechos, Tasa Hechos, Victimas, Tasa Victimas, Vict. Masc., Vict. Fem.
- Ordenada por cantidad de hechos de mayor a menor.
- Delitos que no reportan victimas muestran "--" en las columnas de victimas.
- Todos los numeros en formato argentino (punto=miles, coma=decimales).
- Para un ano unico: los valores son la suma directa.
- Para un rango de anos: cantidades se suman, tasas se promedian por ano.
- Si se elige "Total Pais": muestra la suma nacional (no filtra por provincia).

### 10. Exportacion a Excel

Boton "Exportar Excel" que descarga los datos filtrados en formato .xlsx.

- Archivo con nombre automatico: "SNIC_[Provincia]_[Desde]-[Hasta].xlsx".
- Hoja "Datos SNIC" con encabezados azules y formato profesional.
- Columnas: Provincia, Ano, Delito, Categoria, Hechos, Tasa Hechos, Victimas,
  Tasa Victimas, Vict. Masculino, Vict. Femenino, Vict. Sin Dato.
- Exporta los datos crudos (no agregados), para que el usuario pueda hacer
  sus propios analisis en Excel.
- Respeta todos los filtros aplicados al momento de la descarga.

---

## Formato Numerico

El dashboard utiliza la **convencion argentina** para formato de numeros:

- **Punto** como separador de miles: 1.234.567
- **Coma** como separador decimal: 4.312,50
- Porcentajes con signo: +12,3% / -5,1%

Esto aplica a todos los componentes: KPIs, graficos, tabla y exportacion.

---

## Ejecucion

```bash
# Instalar dependencias
pip install -r requirements.txt

# Dashboard provincial (puerto 8050)
python app.py
# o doble click en start.bat

# Dashboard departamental (puerto 8051)
python app_departamentos.py
# o doble click en start_departamentos.bat
```

- Dashboard provincial: http://localhost:8050
- Dashboard departamental: http://localhost:8051

Ambos dashboards pueden correr simultaneamente. Desde el provincial se puede navegar al departamental haciendo click en una provincia del mapa o con el boton "Ver Departamentos".

---

## Estructura de Archivos

### Archivos principales (raiz)

| Archivo | Descripcion |
|---------|-------------|
| `app.py` | Punto de entrada del dashboard provincial. Carga datos, crea la app Dash, arma el layout y registra callbacks. Puerto 8050 |
| `app_departamentos.py` | Punto de entrada del dashboard departamental. Misma estructura que `app.py` pero a nivel departamento. Puerto 8051 |
| `config.py` | Configuracion central del dashboard provincial: colores institucionales, provincias con poblacion, categorias de delitos, defaults de filtros, formato numerico argentino, URLs de dashboards |
| `config_deptos.py` | Configuracion del dashboard departamental. Reutiliza `config.py` y agrega rutas de Excel departamental, mapeo provincia→GeoJSON, y carga de GeoJSON por provincia |
| `requirements.txt` | Dependencias Python (Dash 4.0, Pandas 3.0, Plotly 6.5, NumPy 2.4, openpyxl, xlsxwriter) |
| `start.bat` | Script Windows para iniciar el dashboard provincial (activa venv + abre navegador + ejecuta `app.py`) |
| `start_departamentos.bat` | Script Windows para iniciar el dashboard departamental (activa venv + abre navegador + ejecuta `app_departamentos.py`) |

### Carpeta `data/`

| Archivo | Descripcion |
|---------|-------------|
| `data_processor.py` | Carga el Excel provincial, normaliza columnas, usa tasas del Excel tal cual vienen del Ministerio (no fabrica tasas). Genera datos demo sinteticos si no existe el Excel |
| `data_processor_deptos.py` | Carga el Excel departamental, normaliza columnas, quita acentos para coincidir con GeoJSON, excluye "Departamento sin determinar" |
| `__init__.py` | Hace que la carpeta sea un paquete Python importable |
| `snic_pcias_ años_2000_2024.xlsx` | Datos fuente principal: hechos, victimas y tasas por provincia, ano y delito (2000-2024) |
| `snic_departamentos_2000_2024.xlsx` | Datos departamentales: hechos, victimas y tasas por departamento, ano y delito (2000-2024) |
| `tasa_total_pais.xlsx` | Datos nacionales: Hoja1=tasas generales por ano, Hoja2=cantidades por delito, Hoja3=tasas por delito |
| `argentina-provincias.geojson` | Mapa GeoJSON de provincias argentinas para el mapa coropletico provincial |
| `Estimacion_año_2025.xlsx` | Archivo de estimaciones para 2025 (no lo usa el dashboard actualmente) |
| `departamentos_argentina-master/` | Carpeta con archivos GeoJSON de departamentos por provincia (ej: `departamentos-mendoza.json`) |

### Carpeta `layouts/` (dashboard provincial)

| Archivo | Descripcion |
|---------|-------------|
| `header.py` | Navbar institucional con titulo, botones de exportacion (HTML, Excel) y enlace al dashboard departamental |
| `filtros.py` | Panel de filtros: metrica, valor, categoria, delito, provincia, comparar con, rango de anos |
| `kpis.py` | 4 tarjetas KPI con semaforo (provincia, Total Pais, ranking, variacion interanual) |
| `graficos.py` | Contenedores de los 7 graficos: mapa, evolucion, comparativa, top delitos, genero, variacion, perfil delictivo |
| `tabla.py` | Tabla detallada interactiva con paginacion, ordenamiento y filtrado por columna |
| `mapa.py` | Helper para cargar GeoJSON de provincias argentinas con fallback simplificado |
| `__init__.py` | Paquete Python importable |

### Carpeta `callbacks/` (dashboard provincial)

| Archivo | Descripcion |
|---------|-------------|
| `filtros_cb.py` | Callback de cascada: al cambiar categoria se actualiza el dropdown de delitos |
| `kpis_cb.py` | Calcula los 4 KPIs, ranking entre provincias, semaforos de color y variaciones porcentuales |
| `graficos_cb.py` | Callbacks de los 7 graficos (mapa coropletico, evolucion temporal, comparativa provincial, top delitos, genero, variacion interanual, perfil delictivo). Incluye callback de click en mapa→redireccion al dashboard departamental |
| `tabla_cb.py` | Callback de la tabla detallada (agrega datos por delito) y exportacion a Excel (.xlsx) |
| `export_html_cb.py` | Genera un reporte HTML estatico descargable con todos los graficos y KPIs embebidos |
| `utils.py` | Funciones compartidas: `filtrar_df`, `excluir_subcodigos`, `agregar_por_provincia`, `obtener_serie_nacional`, `obtener_delitos_nacional`, `label_valor`, `filtrar_anios`, `filtrar_periodo` |
| `__init__.py` | Paquete Python importable |

### Carpeta `layouts_deptos/` (dashboard departamental)

| Archivo | Descripcion |
|---------|-------------|
| `header.py` | Navbar del dashboard departamental con enlace de retorno al provincial |
| `filtros.py` | Filtros departamentales: provincia, departamentos (multi-select), metrica, valor, categoria, delito, rango de anos |
| `kpis.py` | Tarjetas KPI a nivel departamental |
| `graficos.py` | Contenedores de graficos departamentales (mapa de departamentos, evolucion, comparativa, top delitos) |
| `tabla.py` | Tabla detallada por departamento |
| `__init__.py` | Paquete Python importable |

### Carpeta `callbacks_deptos/` (dashboard departamental)

| Archivo | Descripcion |
|---------|-------------|
| `filtros_cb.py` | Callbacks de filtros departamentales (cascada provincia→departamentos, categoria→delito) |
| `kpis_cb.py` | Calcula KPIs a nivel departamental |
| `graficos_cb.py` | Callbacks de graficos departamentales (mapa de departamentos con GeoJSON por provincia, evolucion, comparativa, top delitos) |
| `tabla_cb.py` | Callback de tabla departamental y exportacion Excel |
| `export_html_cb.py` | Genera reporte HTML departamental descargable |
| `utils.py` | Funciones compartidas del dashboard departamental |
| `__init__.py` | Paquete Python importable |

### Carpeta `assets/`

| Archivo | Descripcion |
|---------|-------------|
| `custom.css` | Estilos CSS personalizados: variables de color, header con gradiente, tarjetas KPI con semaforo, cards de graficos, responsive, scrollbar custom |

### Documentacion

| Archivo | Descripcion |
|---------|-------------|
| `README.md` | Este archivo: documentacion completa del proyecto y descripcion de cada archivo |
| `INSTRUCTIVO.md` | Manual de usuario del dashboard (explica cada filtro, grafico, KPI y concepto clave) |
| `CLAUDE.md` | Contexto tecnico del proyecto para Claude Code (convenciones, arquitectura, principios de datos) |

---

## Compartir en red local

Cuando se ejecuta `python app.py`, el dashboard se levanta como un servidor web local. Si las PCs estan conectadas a la misma red, otros usuarios pueden acceder al dashboard.

1. Abrir una terminal y ejecutar: `ipconfig`
2. Buscar la linea **Direccion IPv4** (ej: `192.168.1.50`)
3. Ejecutar el dashboard: `python app.py`
4. Compartir la direccion: [`http://[TU-IP]:8050` ](http://10.100.3.70:8050) departamentos [`http://[TU-IP]:8051` ](http://10.100.3.70:8051)

**Limitaciones:**
- La PC debe estar encendida y `python app.py` corriendo
- Todos deben estar en la misma red (no funciona desde fuera salvo VPN)
- Si el firewall de Windows pide permiso, aceptar

---

## Servidor de produccion

La variable `DEBUG` se controla con la variable de entorno `DASH_DEBUG`:
- En desarrollo (PC local): no se configura, toma el valor por defecto `true`
- En produccion: se configura `DASH_DEBUG=false` en el servidor