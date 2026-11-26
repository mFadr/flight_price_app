"""
URL configuration for demo project.

/            hlavní dashboard (Django, app flights)
/admin/      Django admin
/dash/...    Dash vizualizační moduly — nejsou v Django URLconf, obsluhuje je
             Dash/Flask aplikace připojená ve WSGI vrstvě (demo/wsgi.py).
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('flights.urls')),
]
