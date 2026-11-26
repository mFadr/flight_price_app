"""
Router Dash části aplikace (náhrada routingu z původního main_page.py).

Hlavní dashboard obsluhuje Django (`/`). Tady se jen přepínají vizualizační moduly
podle URL `/dash/<modul>`. Všechny moduly se importují hned při startu, aby byly
jejich callbacky zaregistrované dřív, než prohlížeč načte /_dash-dependencies.
"""
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

# Moduly logují znaky ✓/✗/emoji — konzole Windows (cp1250) by na nich spadla.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

from dash import dcc, html, Input, Output  # noqa: E402

from app_instance import app, server, DASH_PREFIX  # noqa: E402

import vizualizationFlightOffers  # noqa: E402
import vizualizationJanuary  # noqa: E402
import vizualizationEmision  # noqa: E402
import vizualizationSankey  # noqa: E402
import vizualizationGini  # noqa: E402
import vizualizationManual  # noqa: E402

def _warm_up_plotly():
    """Plotly načítá šablony a validátory líně a není to thread-safe — dva souběžné
    callbacky s px.bar při prvním načtení stránky padaly na 'ValueError: Invalid value'.
    Jedno sestavení figury při startu to vyřeší."""
    import plotly.express as px
    for template in ("plotly", "plotly_dark"):
        px.bar(x=[1.0], y=["a"], orientation="h", text=[1.0], template=template).to_plotly_json()


_warm_up_plotly()

PAGES = {
    "offers":   vizualizationFlightOffers.layout,
    "january":  vizualizationJanuary.layout,
    "emission": vizualizationEmision.layout,
    "sankey":   vizualizationSankey.layout,
    "gini":     vizualizationGini.layout,
    "info":     vizualizationManual.layout,
}

app.layout = html.Div([
    dcc.Location(id="url", refresh=False),
    html.Div(id="page-content"),
])


@app.callback(Output("page-content", "children"), Input("url", "pathname"))
def route(pathname):
    slug = (pathname or "").removeprefix(DASH_PREFIX).strip("/")
    if slug in PAGES:
        return PAGES[slug]
    return html.Div([
        html.A("← BACK TO MAIN", href="/", style={"color": "#66fcf1"}),
        html.P(f"Neznámý modul: {slug!r}", style={"color": "#c5c6c7"}),
    ], style={"backgroundColor": "#0b0c10", "minHeight": "100vh", "padding": "32px",
              "fontFamily": "Courier New, monospace"})


__all__ = ["app", "server"]
