# Dashboard SNIC
## Observatorio Provincial de Seguridad Ciudadana
### Ministerio de Seguridad y Justicia - Provincia de Mendoza

---

## Que es el Dashboard SNIC

Es una herramienta visual e interactiva que permite analizar las estadisticas criminales de Argentina publicadas por el **Sistema Nacional de Informacion Criminal (SNIC)** del Ministerio de Seguridad de la Nacion.

Con este dashboard podemos:

- **Comparar** la situacion de Mendoza contra el promedio nacional y el resto de las provincias
- **Analizar** la evolucion de los delitos a lo largo del tiempo (2000-2024)
- **Identificar** en que categorias de delitos estamos por encima o por debajo del promedio del pais
- **Desglosar** los datos hasta el nivel de departamento dentro de cada provincia
- **Exportar** los datos y graficos en formato Excel y HTML para compartir con otras areas

---

## Como acceder

El dashboard se abre en el navegador web (Chrome, Edge, Firefox). No necesita instalacion ni internet — corre de forma local en la PC.

| Dashboard | Direccion | Que muestra |
|-----------|-----------|-------------|
| **Provincial** | http://localhost:8050 | Comparacion entre las 24 provincias argentinas |
| **Departamental** | http://localhost:8051 | Detalle por departamento dentro de cada provincia |

Para iniciarlo, hacer doble click en `start.bat` (provincial) o `start_departamentos.bat` (departamental).

---

## Vista general del dashboard provincial

> ![alt text](image-1.png)

---

## Los filtros

Los filtros estan en la parte superior. Al cambiar cualquier filtro, **todo el dashboard se actualiza automaticamente**: los numeros, los graficos y la tabla.

> [Captura: barra de filtros completa]

### Que se puede filtrar

| Filtro | Para que sirve |
|--------|---------------|
| **Metrica** | Elegir entre ver **hechos** (cantidad de delitos) o **victimas** (personas afectadas) |
| **Valor** | Elegir entre **tasa cada 100.000 habitantes** (para comparar provincias de forma justa) o **cantidad absoluta** |
| **Categoria** | Agrupar por tipo de delito: Muertes Violentas, Robos, Hurtos, Delitos Sexuales, etc. |
| **Delito** | Seleccionar un delito especifico (ej: Homicidios dolosos) |
| **Provincia** | Elegir la provincia que se quiere analizar (por defecto Mendoza) |
| **Comparar con** | Agregar otras provincias para comparar en el grafico de evolucion |
| **Desde / Hasta** | Definir el rango de anos a analizar |

---

## Las tarjetas KPI

Son las 4 tarjetas con numeros grandes que aparecen debajo de los filtros. Resumen de un vistazo la situacion actual.

> [Captura: las 4 tarjetas KPI]

| Tarjeta | Que muestra | El color del borde indica |
|---------|-------------|---------------------------|
| **Mendoza** (o la provincia elegida) | El valor de la metrica seleccionada | Verde=mejor que el pais, Amarillo=similar, Rojo=peor |
| **Total Pais** | El mismo indicador pero a nivel nacional | Gris (referencia) |
| **Ranking** | En que puesto esta la provincia entre las 24 | Verde=puesto bajo (bien), Rojo=puesto alto (mal) |
| **Variacion** | Si subio o bajo respecto al ano anterior | Verde=bajo, Amarillo=estable, Rojo=subio |

---

## Los graficos

### Mapa por provincia

Muestra el mapa de Argentina con cada provincia coloreada segun el valor: cuanto mas oscuro el azul, mayor es el valor. Al pasar el mouse se ve el dato exacto.

> ![alt text](image.png)

**Haciendo click en una provincia del mapa se abre automaticamente el dashboard departamental** con el detalle de esa provincia.

---

### Evolucion temporal

Muestra como cambia el indicador a lo largo de los anos.

- **Linea punteada azul**: promedio nacional (referencia)
- **Linea gruesa**: la provincia seleccionada
- **Lineas adicionales**: otras provincias elegidas en "Comparar con"

> ![alt text](image-2.png)

Si la linea de Mendoza esta **por encima** de la punteada azul, significa que estamos por encima del promedio del pais en ese indicador.

---

### Comparativa provincial

Barras horizontales con las 24 provincias ordenadas de menor a mayor. La provincia seleccionada se resalta en color distinto. La linea vertical punteada marca el promedio.

> ![alt text](image-3.png)

Util para ver rapidamente **en que posicion estamos** respecto a las demas provincias.

---

### Top delitos

Muestra los delitos ordenados por frecuencia. Se puede alternar entre ver el **Top 10** o **todos los delitos**.

> ![alt text](image-4.png)

Cada barra muestra el codigo SNIC y el nombre del delito. Permite identificar rapidamente cuales son los delitos mas frecuentes en la provincia o en el pais.

---

### Victimas por genero

Grafico circular que muestra la distribucion de victimas entre masculino, femenino y sin dato de genero.

> ![alt text](image-5.png)

Solo aparece para los delitos que reportan datos de victimas (homicidios, lesiones, delitos sexuales, suicidios).

---

### Variacion interanual

Barras que muestran el porcentaje de cambio de un ano al siguiente.

- **Barras verdes (hacia abajo)**: el delito bajo ese ano (mejora)
- **Barras rojas (hacia arriba)**: el delito subio ese ano (empeora)

> ![alt text](image-6.png)

---

### Perfil delictivo

Compara el "perfil" de la provincia contra el promedio nacional usando las 11 categorias de delitos como ejes.

> ![alt text](image-7.png)

Permite ver de un vistazo **en que categorias la provincia esta por encima o por debajo** del promedio del pais.

---

## La tabla detallada

Debajo de los graficos hay una tabla con todos los datos numericos. Se puede:

- **Ordenar** haciendo click en cualquier columna
- **Filtrar** escribiendo en el campo debajo de cada encabezado
- **Paginar** con los controles de abajo

> ![alt text](image-8.png)

---

## Exportacion de datos

### Exportar HTML

Genera un archivo que se abre en cualquier navegador con todos los graficos y KPIs tal como se ven en pantalla. **Los graficos siguen siendo interactivos** (se puede hacer zoom, pasar el mouse, etc.). Ideal para compartir por mail.

### Exportar Excel

Genera un archivo `.xlsx` con los datos crudos filtrados. Incluye provincia, ano, delito, categoria, hechos, tasas, victimas y desglose por genero. Para que cada area pueda hacer sus propios analisis.

> ![alt text](image-10.png)

---

## Dashboard departamental

Al hacer click en una provincia del mapa (o en el boton "Ver Departamentos"), se abre un segundo dashboard con el detalle **por departamento**.

> ![alt text](image-9.png)

Tiene la misma logica de filtros, KPIs y graficos, pero a nivel de departamentos dentro de la provincia. Incluye:

- Mapa de departamentos de la provincia
- Comparativa entre departamentos
- Evolucion temporal por departamento
- Top delitos por departamento
- Tabla detallada con exportacion

---

## Datos utilizados

| Fuente | Contenido | Periodo |
|--------|-----------|---------|
| Excel SNIC provincial | Hechos, victimas y tasas por provincia, ano y tipo de delito | 2000-2024 |
| Excel SNIC departamental | Hechos, victimas y tasas por departamento, ano y tipo de delito | 2000-2024 |
| Excel tasas nacionales | Tasas y cantidades totales del pais por delito y ano | 2000-2024 |

Los datos cubren **24 provincias**, **69 tipos de delitos** agrupados en **11 categorias** y un rango de **25 anos**.

Todos los datos son los publicados oficialmente por el **Ministerio de Seguridad de la Nacion** a traves del SNIC.

---

## Conceptos clave

### Tasa vs cantidad

- **Cantidad**: el numero total de hechos o victimas. Buenos Aires siempre va a tener mas delitos que Tierra del Fuego simplemente porque tiene mas gente.
- **Tasa cada 100.000 habitantes**: permite comparar provincias de distinto tamano. Si Mendoza y CABA tienen ambas una tasa de 5, significa que **proporcionalmente** tienen la misma incidencia, sin importar que una tenga 2 millones y la otra 3 millones de habitantes.

> **Recomendacion**: para comparar entre provincias, usar siempre **tasa**. Para ver el volumen real de un delito en una provincia, usar **cantidad**.

### Promedio en rangos de anos

Cuando se selecciona un rango de anos (ej: 2015-2024):
- Las **cantidades se suman** (total de hechos en todo el periodo)
- Las **tasas se promedian** (promedio anual de la tasa). Esto es porque sumar tasas de distintos anos no tiene sentido estadistico

### El semaforo de colores

En todo el dashboard, los colores siguen la misma logica:
- **Verde**: situacion favorable (por debajo del promedio, baja del delito)
- **Amarillo**: situacion intermedia (cercano al promedio, estable)
- **Rojo**: situacion desfavorable (por encima del promedio, suba del delito)

---

*Dashboard desarrollado para el Observatorio Provincial de Seguridad Ciudadana — Ministerio de Seguridad y Justicia — Provincia de Mendoza*
