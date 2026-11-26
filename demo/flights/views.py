from datetime import timedelta

from django.db.models import Avg, Count, Max, Min
from django.shortcuts import redirect, render
from django.utils import timezone

from .models import FlightRecord, PageVisit

NEON_CYAN = "#66fcf1"
NEON_BLUE = "#45a29e"
NEON_PINK = "#ff007f"
NEON_PURPLE = "#9d4edd"
NEON_GREEN = "#39ff14"
NEON_YELLOW = "#f5c518"

# Moduly dashboardu (převzato z main_page.py). slug = cesta Dash stránky pod /dash/
MODULES = [
    {"slug": "offers",   "title": "BOOKING CURVE ANALYZER", "subtitle": "Price trends over the scraping period",
     "accent": NEON_CYAN, "icon": "📈"},
    {"slug": "january",  "title": "JANUARY 2026 FLIGHT TRACKER", "subtitle": "Multi-origin price comparison — Jan 2026",
     "accent": NEON_PINK, "icon": "✈️"},
    {"slug": "emission", "title": "EMISSION INTELLIGENCE", "subtitle": "CO₂ and per-seat emission analysis",
     "accent": NEON_GREEN, "icon": "🌍"},
    {"slug": "sankey",   "title": "ROUTE SANKEY", "subtitle": "Flow diagram of prices between cities",
     "accent": NEON_YELLOW, "icon": "🗺️"},
    {"slug": "gini",     "title": "GINI ANALYZER", "subtitle": "Inequality analysis of price distributions",
     "accent": NEON_PURPLE, "icon": "📊"},
    {"slug": "info",     "title": "MANUAL", "subtitle": "How to use the platform and interpret the data",
     "accent": NEON_PURPLE, "icon": "📖"},
]
MODULE_SLUGS = {m["slug"] for m in MODULES}


def compute_kpis():
    qs = FlightRecord.objects.all()
    agg = qs.aggregate(total=Count("id"), avg=Avg("price"), min=Min("price"), max=Max("price"))
    return {
        "origins": qs.values("origin").distinct().count(),
        "total_records": agg["total"],
        "total_routes": qs.values("origin", "destination").distinct().count(),
        "avg_price": round(agg["avg"] or 0, 2),
        "min_price": round(agg["min"] or 0, 2),
        "max_price": round(agg["max"] or 0, 2),
        "canceled": qs.filter(flown_status=FlightRecord.STATUS_CANCELED).count(),
    }


def traffic_stats():
    now = timezone.now()
    visits = PageVisit.objects.all()
    by_page = dict(visits.values_list("page").annotate(n=Count("id")).values_list("page", "n"))
    titles = {m["slug"]: m["title"] for m in MODULES} | {"home": "MAIN DASHBOARD"}
    return {
        "total": visits.count(),
        "today": visits.filter(timestamp__date=timezone.localdate()).count(),
        "last_7_days": visits.filter(timestamp__gte=now - timedelta(days=7)).count(),
        "by_page": sorted(
            ({"title": titles.get(page, page), "count": n} for page, n in by_page.items()),
            key=lambda row: -row["count"],
        ),
    }


def home(request):
    PageVisit.objects.create(page="home")
    kpi = compute_kpis()
    context = {
        "kpi": kpi,
        "kpi_cards": [
            ("ORIGIN AIRPORTS", kpi["origins"], "origins", NEON_CYAN),
            ("TOTAL RECORDS", f"{kpi['total_records']:,}", "rows", NEON_BLUE),
            ("ROUTES TRACKED", kpi["total_routes"], "routes", NEON_PURPLE),
            ("AVG TICKET PRICE", f"${kpi['avg_price']}", "USD", NEON_YELLOW),
            ("PRICE RANGE", f"${kpi['min_price']}–${kpi['max_price']}", "USD", NEON_GREEN),
        ],
        "modules": MODULES,
        "traffic": traffic_stats(),
    }
    return render(request, "flights/home.html", context)


def open_module(request, slug):
    """Zaznamená návštěvu a přesměruje na Dash modul (/offers -> /dash/offers)."""
    if slug in MODULE_SLUGS:
        PageVisit.objects.create(page=slug)
    return redirect(f"/dash/{slug}")
