from django.urls import path, re_path

from . import views

app_name = "flights"

urlpatterns = [
    path("", views.home, name="home"),
    # Odkazy z Dash modulů (např. manuál) míří na /offers, /gini, ... bez prefixu /dash/
    re_path(r"^(?P<slug>offers|january|emission|sankey|gini|info)/?$", views.open_module, name="module"),
]
