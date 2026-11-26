from django.db import models


class EmissionFactor(models.Model):
    """Spotřeba a emise pro kombinaci aerolinka + typ letadla (39 kombinací z *_1_0.py)."""

    airline = models.CharField(max_length=64)
    aircraft = models.CharField(max_length=8, help_text="ICAO typ, např. A20N, B738")
    engine = models.CharField(max_length=32, blank=True)
    fuel_per_hour = models.FloatField(help_text="kg paliva / hod")
    co2_per_hour = models.FloatField(help_text="kg CO2 / hod")
    seats = models.PositiveIntegerField(help_text="konfigurovaný počet sedadel")

    class Meta:
        ordering = ["airline", "aircraft"]
        constraints = [
            models.UniqueConstraint(fields=["airline", "aircraft"], name="uniq_airline_aircraft"),
        ]

    def __str__(self):
        return f"{self.airline} / {self.aircraft}"


class FlightRecord(models.Model):
    """Jeden řádek finálního `_form.csv` (cena letu sledovaná v daný den)."""

    STATUS_OPERATED = "Operated"
    STATUS_CANCELED = "Flight Canceled"
    STATUS_CHOICES = [(STATUS_OPERATED, STATUS_OPERATED), (STATUS_CANCELED, STATUS_CANCELED)]

    search_date = models.DateField(db_index=True)
    flight_date = models.DateField(db_index=True)
    origin = models.CharField(max_length=3, db_index=True)
    destination = models.CharField(max_length=3, db_index=True)
    departure_time = models.CharField(max_length=16, blank=True)
    duration = models.CharField(max_length=16, blank=True)
    price = models.FloatField(null=True)
    airline = models.CharField(max_length=64, db_index=True)
    flight_number = models.CharField(max_length=16, blank=True)
    aircraft = models.CharField(max_length=8, blank=True)
    flown_status = models.CharField(max_length=16, choices=STATUS_CHOICES, db_index=True)
    est_fuel_kg = models.FloatField(null=True, blank=True)
    est_co2_kg = models.FloatField(null=True, blank=True)
    avg_co2_kg_hr = models.FloatField(null=True, blank=True)
    emissions_per_seat = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ["origin", "destination", "flight_date", "search_date"]

    def __str__(self):
        return f"{self.origin}-{self.destination} {self.flight_date} ({self.search_date}) {self.price}"


class GiniResult(models.Model):
    """Výstup gini.py (True Gini dle Santos & Dias, 2024)."""

    origin = models.CharField(max_length=3)
    column = models.CharField(max_length=64)
    n = models.PositiveIntegerField()
    mean = models.FloatField()
    median = models.FloatField()
    std = models.FloatField()
    true_gini = models.FloatField()
    standard_gini = models.FloatField()
    interpretation = models.CharField(max_length=64)

    class Meta:
        ordering = ["column", "origin"]

    def __str__(self):
        return f"{self.origin} {self.column}: {self.true_gini:.4f}"


class PageVisit(models.Model):
    """Traffic Analytics — návštěvnost dashboardu a modulů."""

    page = models.CharField(max_length=32, db_index=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.page} @ {self.timestamp:%Y-%m-%d %H:%M}"
