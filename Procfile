# Procfile genérico (Railway / Heroku-style). Define UN proceso web.
# Acá apunta al dashboard PROVINCIAL. El departamental se despliega como un
# SEGUNDO servicio/app con su propio start command:
#   gunicorn app_departamentos:server --workers 1 --threads 4 --bind 0.0.0.0:$PORT
#
# --workers 1 --threads 4: un solo proceso (memoria compartida) por el dataset
# grande. Ver render.yaml para el despliegue de los dos servicios juntos.
web: gunicorn app:server --workers 1 --threads 4 --bind 0.0.0.0:$PORT
