import os

from django.core.wsgi import get_wsgi_application


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "clasificador.settings")
application = get_wsgi_application()

# Compila la métrica antes de atender solicitudes en los hilos de Waitress.
from .views import affinity

affinity("")

