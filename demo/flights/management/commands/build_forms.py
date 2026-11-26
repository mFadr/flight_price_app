from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from config import COM_PATHS, OUTPUT_PATHS, ORIGINS
from flights.models import EmissionFactor, FlightRecord
from flights.services.processing import process_origin, write_form_csv


class Command(BaseCommand):
    help = "Zpracuje data/COM/<ORIGIN>_com.csv -> data/FORM/<ORIGIN>_form.csv a nahraje záznamy do DB."

    def add_arguments(self, parser):
        parser.add_argument("origins", nargs="*", help=f"Výchozí letiště (default: {' '.join(ORIGINS)})")
        parser.add_argument("--no-db", action="store_true", help="Jen vygenerovat CSV, nenahrávat do DB.")

    def handle(self, *args, origins, no_db, **opts):
        origins = [o.upper() for o in origins] or ORIGINS
        unknown = set(origins) - set(ORIGINS)
        if unknown:
            raise CommandError(f"Neznámé letiště: {', '.join(sorted(unknown))}")

        factors = [
            {"airline": f.airline, "aircraft": f.aircraft, "fuel": f.fuel_per_hour,
             "co2": f.co2_per_hour, "seats": f.seats}
            for f in EmissionFactor.objects.all()
        ]
        if not factors:
            self.stderr.write(self.style.WARNING("Tabulka EmissionFactor je prázdná — emise nebudou spočítány."))

        for origin in origins:
            com_path = Path(COM_PATHS[origin])
            if not com_path.exists():
                self.stderr.write(self.style.WARNING(f"{origin}: chybí {com_path}, přeskakuji."))
                continue

            df, report = process_origin(origin, com_path, factors)
            out_path = OUTPUT_PATHS[f"{origin}_form"]
            write_form_csv(df, out_path)
            self.stdout.write(self.style.SUCCESS(report.summary()))
            self.stdout.write(f"   -> {out_path}")

            if not no_db:
                self._load_db(origin, df)

    @staticmethod
    def _nan_to_none(value):
        return None if value != value else float(value)  # NaN != NaN

    @transaction.atomic
    def _load_db(self, origin, df):
        FlightRecord.objects.filter(origin=origin).delete()
        f = self._nan_to_none
        records = [
            FlightRecord(
                search_date=r["search_date"],
                flight_date=r["flight_date"],
                origin=r["origin"],
                destination=r["destination"],
                departure_time=r["departure_time"],
                duration=r["duration"],
                price=f(r["price"]),
                airline=r["airline_details"],
                flight_number=r["flight_number"],
                aircraft=r["aircraft"],
                flown_status=r["flown_status"],
                est_fuel_kg=f(r["Est. Fuel (kg)"]),
                est_co2_kg=f(r["Est. CO2 (kg)"]),
                avg_co2_kg_hr=f(r["AVG CO2 (kg/hr)"]),
                emissions_per_seat=f(r["emissions_per_seat (AVG)"]),
            )
            for r in df.to_dict("records")
        ]
        FlightRecord.objects.bulk_create(records, batch_size=2000)
        self.stdout.write(f"   -> DB: {len(records)} záznamů")
