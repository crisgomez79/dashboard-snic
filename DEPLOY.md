# Guía de Despliegue — Dashboard SNIC

Cómo poner los dashboards a correr en un servidor para que otras personas los
vean en el navegador **sin instalar nada**.

> Hay **dos dashboards** independientes: el provincial (puerto 8050) y el
> departamental (puerto 8051). Cada uno es un proceso/servicio aparte.

---

## Conceptos clave (leer antes de deployar)

1. **El `venv/` NO se sube.** Está atado a tu máquina. En el servidor las
   dependencias se reinstalan desde `requirements.txt`. (Ya está en `.gitignore`.)
2. **No se usa `app.run()` (server de desarrollo).** Para producción se usa
   `waitress` (Windows/interno) o `gunicorn` (Linux/nube), que sirven el objeto
   `server = app.server` que las apps ya exponen.
3. **`DASH_DEBUG=false` en producción.** Apaga el modo debug (sin reloader, sin
   exponer errores al usuario). Las configs ya leen esta variable de entorno.
4. **Memoria:** el dataset departamental son ~544k filas y se carga en RAM. Por eso
   en la nube se usa **1 worker** (`--workers 1 --threads 4`): los hilos comparten
   memoria. Más workers = más RAM = se cae el free tier.
5. **El botón "Ver Departamentos":** la URL al departamental se setea por la
   variable de entorno `DASHBOARD_DEPTOS_URL`. Si no la seteás, apunta a
   `localhost` y se rompe para los visitantes.

---

## Archivos de deploy ya preparados

| Archivo | Para qué |
|---------|----------|
| `requirements.txt` | Dependencias + `waitress` y `gunicorn` |
| `start_produccion.bat` | Lanzar en **Windows / servidor interno** con waitress |
| `render.yaml` | Desplegar **los dos servicios** en Render (nube) |
| `Procfile` | Entry genérico (Railway/Heroku-style) |
| `runtime.txt` | Fija Python 3.13.7 |
| `.gitignore` | Excluye `venv/`, cache; **mantiene `data/`** |

---

## Camino A — Servidor interno del Ministerio (recomendado)

Para que lo vean SOLO dentro de la red del organismo. Los datos no salen a internet.

### A.1 — En una PC/servidor Windows de la red

1. Copiar el proyecto **sin** el `venv/` a la máquina servidor.
2. Doble clic en `start_produccion.bat`. La primera vez crea el venv e instala todo.
3. Los demás acceden con la IP de ese servidor (averiguala con `ipconfig`):
   - Provincial: `http://IP-DEL-SERVIDOR:8050`
   - Departamental: `http://IP-DEL-SERVIDOR:8051`
4. Si los usuarios van a usar "Ver Departamentos", antes de lanzar seteá:
   ```
   set DASHBOARD_DEPTOS_URL=http://IP-DEL-SERVIDOR:8051
   ```
   (o agregalo dentro del `.bat`).

> Para que quede prendido 24/7 sin una ventana abierta, pedile a IT que lo
> registre como **servicio de Windows** (con NSSM, por ejemplo) o que use un
> servidor Linux (ver A.2).

### A.2 — En un servidor Linux interno (lo más robusto)

1. Clonar el repo, crear venv, `pip install -r requirements.txt`.
2. Levantar cada app con gunicorn (idealmente cada una como servicio `systemd`):
   ```bash
   DASH_DEBUG=false gunicorn app:server --workers 1 --threads 4 --bind 0.0.0.0:8050
   DASH_DEBUG=false gunicorn app_departamentos:server --workers 1 --threads 4 --bind 0.0.0.0:8051
   ```
3. Poner **nginx** adelante como reverse proxy (HTTPS + dominios internos).
   Ejemplo de ruteo: `dashboard.intra.gob.ar` → 8050,
   `dashboard.intra.gob.ar/departamentos` → 8051.

---

## Camino B — Nube pública (rápido, ideal para demostrar)

⚠️ Antes: confirmá la **autorización institucional**. Los datos del SNIC ya son
públicos, pero publicar un dashboard con la marca del Ministerio es una decisión
del organismo.

### Con Render (free tier)

1. Subir el proyecto a un repo de **GitHub** (ver "Preparar Git" abajo).
2. En Render: **New + → Blueprint** → apuntar al repo. Render lee `render.yaml`
   y crea los **dos servicios** (`snic-provincial` y `snic-departamental`).
3. Cuando el departamental tenga su URL (ej:
   `https://snic-departamental.onrender.com`), poné esa URL en la variable
   `DASHBOARD_DEPTOS_URL` del servicio provincial (en `render.yaml` o en el panel).
4. Listo: cada servicio queda con una URL pública.

> El free tier de Render **se duerme** tras inactividad → el primer acceso tarda
> ~30s en despertar. Para uso real, plan pago o servidor interno.

### Con Railway / otros

Usan `Procfile` (provincial) o un start command por servicio. Desplegá el
departamental como un **segundo** servicio con:
`gunicorn app_departamentos:server --workers 1 --threads 4 --bind 0.0.0.0:$PORT`

---

## Preparar Git (necesario para la nube)

Este proyecto todavía NO es un repositorio Git. Para subirlo:

```bash
git init
git add .
git commit -m "chore: preparar proyecto para deploy"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/dashboard-snic.git
git push -u origin main
```

> **Ojo con el tamaño del Excel departamental.** Si `data/snic_departamentos_*.xlsx`
> pesa más de ~100 MB, GitHub lo rechaza. En ese caso usá **Git LFS**
> (`git lfs track "*.xlsx"`) o subí el Excel al servidor por otra vía.

---

## Variables de entorno (resumen)

| Variable | Valor en producción | Para qué |
|----------|--------------------|----------|
| `DASH_DEBUG` | `false` | Apaga el modo debug |
| `DASHBOARD_DEPTOS_URL` | URL real del departamental | Arregla el botón "Ver Departamentos" |
| `PORT` (solo nube) | la asigna la plataforma | gunicorn la lee con `$PORT` |

---

## Verificación post-deploy

1. Abrí cada URL en el navegador: cargan los dashboards.
2. Probá filtros, mapa y tabla: responden.
3. Desde el provincial, clic en **"Ver Departamentos"** → debe abrir el
   departamental en su URL real (NO `localhost`).
4. Revisá los logs del servidor: sin warning de "development server".
