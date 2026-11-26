from django.contrib import admin

from .models import EmissionFactor, FlightRecord, GiniResult, PageVisit


@admin.register(EmissionFactor)
class EmissionFactorAdmin(admin.ModelAdmin):
    list_display = ("airline", "aircraft", "engine", "fuel_per_hour", "co2_per_hour", "seats")
    list_filter = ("airline",)
    list_editable = ("fuel_per_hour", "co2_per_hour", "seats")
    search_fields = ("airline", "aircraft", "engine")


@admin.register(FlightRecord)
class FlightRecordAdmin(admin.ModelAdmin):
    list_display = ("origin", "destination", "flight_date", "search_date", "airline",
                    "aircraft", "price", "flown_status", "est_co2_kg")
    list_filter = ("origin", "destination", "flown_status", "airline")
    search_fields = ("airline", "aircraft", "flight_number")
    date_hierarchy = "flight_date"
    list_per_page = 100
    show_full_result_count = False


@admin.register(GiniResult)
class GiniResultAdmin(admin.ModelAdmin):
    list_display = ("origin", "column", "n", "mean", "median", "true_gini", "standard_gini", "interpretation")
    list_filter = ("column", "origin")


@admin.register(PageVisit)
class PageVisitAdmin(admin.ModelAdmin):
    list_display = ("page", "timestamp")
    list_filter = ("page",)
    date_hierarchy = "timestamp"
