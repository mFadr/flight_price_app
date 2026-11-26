"""
WSGI config for demo project.

Kromě Django aplikace připojuje pod /dash Dash vizualizace (Flask server z
dash_apps/router.py). `manage.py runserver` používá tuto aplikaci přes
nastavení WSGI_APPLICATION, takže Dash běží na stejném portu jako Django.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os
import traceback

from django.core.wsgi import get_wsgi_application
from werkzeug.middleware.dispatcher import DispatcherMiddleware

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'demo.settings')

django_application = get_wsgi_application()  # nastaví i sys.path pro dash_apps


def _dash_unavailable(error_text):
    def app(environ, start_response):
        body = ("Dash moduly se nepodařilo načíst. Spusťte `python manage.py setup_data` "
                "a restartujte server.\n\n" + error_text).encode('utf-8')
        start_response('503 Service Unavailable', [('Content-Type', 'text/plain; charset=utf-8')])
        return [body]
    return app


try:
    from router import server as dash_server
except Exception:  # Django musí naběhnout i bez Dash (např. před přípravou dat)
    dash_server = _dash_unavailable(traceback.format_exc())

application = DispatcherMiddleware(django_application, {'/dash': dash_server})
