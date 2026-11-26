"""
Sdílená Dash instance pro všechny vizualizační moduly.

Dash běží uvnitř Django WSGI aplikace pod prefixem /dash/
(viz demo/wsgi.py). Moduly importují `app` odsud, stejně jako v původním projektu.
"""
from dash import Dash

DASH_PREFIX = "/dash/"

app = Dash(
    __name__,
    requests_pathname_prefix=DASH_PREFIX,
    routes_pathname_prefix="/",
    suppress_callback_exceptions=True,
    title="Flight Analytics Platform",
)
server = app.server
