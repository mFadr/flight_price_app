import contextlib
import io
import os
import runpy
from pathlib import Path

import pandas as pd
from django.core.management.base import BaseCommand
from django.db import transaction

from config import GINI_RESULTS_PATH
from flights.models import GiniResult


class Command(BaseCommand):
    help = "Spustí gini.py nad _form.csv, uloží data/gini_results.csv a nahraje výsledky do DB."

    def add_arguments(self, parser):
        parser.add_argument("--verbose-output", action="store_true", help="Vypsat celý výstup gini.py.")

    def handle(self, *args, verbose_output, **opts):
        gini_script = Path(__file__).resolve().parents[3] / "dash_apps" / "gini.py"
        out_dir = Path(GINI_RESULTS_PATH).parent
        buffer = io.StringIO()

        # gini.py ukládá gini_results.csv do aktuálního adresáře
        cwd = os.getcwd()
        os.chdir(out_dir)
        try:
            with contextlib.redirect_stdout(buffer):
                runpy.run_path(str(gini_script), run_name="gini")
        finally:
            os.chdir(cwd)

        if verbose_output:
            self.stdout.write(buffer.getvalue())

        results = pd.read_csv(GINI_RESULTS_PATH, sep=";")
        with transaction.atomic():
            GiniResult.objects.all().delete()
            GiniResult.objects.bulk_create(GiniResult(**row) for row in results.to_dict("records"))

        self.stdout.write(self.style.SUCCESS(f"Gini: {len(results)} výsledků -> {GINI_RESULTS_PATH} + DB"))
